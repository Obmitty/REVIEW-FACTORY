#!/usr/bin/env python3
"""Everybody's hands (needs numpy, scikit-image, bpy).  python3 tools/hands.py [preview.png]
One smooth skin per hand: palm, thumb pad, knuckles, four tapered fingers with joints, thumb. Poses: relax, open, grip, point.
Left hand: wrist at +y, fingers down -y, thumb to +z (forward), palm facing -x. Right = mirrored in the game.
Writes tools/hands.json, which is pasted into index.html as HNDD (see --put)."""
import sys,os,json,base64,math,numpy as np
from skimage.measure import marching_cubes
R=os.path.dirname(os.path.abspath(__file__));K=1.10          # K = size of the whole hand
Z=[.0265,.0090,-.0085,-.0245];MY=[-.052,-.056,-.052,-.044];LEN=[.066,.074,.067,.053];RB=[.0108,.0111,.0106,.0094];RT=[.0084,.0086,.0083,.0074]
ROD=(-.0305,-.047)
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def cone(P,a,b,ra,rb):
    a=np.array(a);b=np.array(b);d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def ell(P,c,r):
    q=(P-np.array(c));r=np.array(r);k0=np.linalg.norm(q/r,axis=-1);k1=np.linalg.norm(q/r**2,axis=-1);return k0*(k0-1)/np.maximum(k1,1e-9)
def bent(f,ang,spread):
    p=np.array([0.,MY[f],Z[f]]);o=[p];a=0
    for n,l in enumerate((.46,.30,.24)):
        a+=math.radians(ang[n]);s=math.radians(spread);p=p+np.array([-math.sin(a),-math.cos(a)*math.cos(s),math.cos(a)*math.sin(s)])*LEN[f]*l;o.append(p)
    return o
def arc(f,c,r,ends):
    o=[np.array([0.,MY[f],Z[f]])]
    for a in ends:o.append(np.array([c[0]+r*math.cos(math.radians(a)),c[1]+r*math.sin(math.radians(a)),Z[f]*(.98 if a>-100 else .94)]))
    return o
POSE={
 'relax':([bent(0,(15,22,12),2),bent(1,(21,28,14),0),bent(2,(27,31,16),-2),bent(3,(31,33,18),-5)],[(-.006,.000,.020),(-.015,-.024,.041),(-.022,-.046,.047),(-.028,-.063,.045)]),
 'open':([bent(0,(3,6,4),6),bent(1,(3,6,4),1),bent(2,(4,7,4),-4),bent(3,(6,8,5),-10)],[(-.005,.000,.021),(-.011,-.021,.046),(-.014,-.041,.059),(-.016,-.058,.066)]),
 'grip':([arc(f,ROD,.0315 if f<3 else .030,(-52,-118,-176)) for f in range(4)],[(-.007,.004,.022),(-.026,-.007,.038),(-.050,-.021,.034),(-.0655,-.036,.022)]),
 'point':([bent(0,(2,5,3),2)]+[arc(f,(-.0215,-.047),.0235,(-60,-140,-212)) for f in (1,2,3)],[(-.007,.002,.022),(-.024,-.014,.036),(-.042,-.029,.024),(-.050,-.040,.008)])}
def field(P,name):
    F,T=POSE[name];palm=None
    for f in range(4):
        d=cone(P,(0,.010,Z[f]*.46),(0,MY[f]+.004,Z[f]*.97),.0135,.0120);palm=d if palm is None else smin(palm,d,.012)
    palm=smin(palm,ell(P,(0,.024,0),(.0185,.036,.0205)),.012)                     # wrist
    palm=smin(palm,ell(P,(-.0085,-.016,.0195),(.0135,.026,.0145)),.010)           # thumb pad
    palm=smin(palm,ell(P,(-.0060,-.022,-.0175),(.0120,.024,.0110)),.010)          # the other edge
    for f in range(4):palm=smin(palm,ell(P,(.0036,MY[f]+.001,Z[f]*.97),(.0102,.0112,.0092)),.007)   # knuckles
    fin=None
    for f in range(4):
        o=F[f];r=[RB[f],RB[f]*.985,(RB[f]+RT[f])/2*1.02,RT[f]];d=None
        for i in range(3):
            c=cone(P,o[i],o[i+1],r[i],r[i+1]*(.955 if i<2 else 1));d=c if d is None else smin(d,c,.0025)
            if i:d=smin(d,np.linalg.norm(P-o[i],axis=-1)-r[i]*1.03,.003)
        d=smin(d,palm+.0,.006) if False else d
        fin=d if fin is None else smin(fin,d,.0012)
    a=smin(palm,fin,.0065);t=None;r=[.0145,.0122,.0112,.0092]
    for i in range(3):
        c=cone(P,T[i],T[i+1],r[i],r[i+1]);t=c if t is None else smin(t,c,.004)
    return smin(a,t,.0085) if name in('relax','open') else smin(smin(palm,t,.0085),fin,.0022)
def build(name,tris):
    import bpy
    h=.00125;lo=np.array([-.085,-.135,-.050]);n=((np.array([.035,.050,.085])-lo)/h).astype(int)+1
    G=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1);D=field(G,name)
    cut=G[...,1]-.030;D=np.maximum(D,cut)                                          # flat end inside the cuff
    v,f,_,_=marching_cubes(D,0,spacing=(h,)*3);v=(v+lo)*K
    me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],f.tolist());o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    s=o.modifiers.new('s','SMOOTH');s.iterations=3;s.factor=.5;d=o.modifiers.new('d','DECIMATE');d.ratio=tris/len(f)
    m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();V=np.array([q.co[:] for q in m.vertices]);F=np.array([list(p.vertices) for p in m.polygons if len(p.vertices)==3])
    a=V[F];vol=np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()
    if vol<0:F=F[:,::-1]
    nm=bpy.data.meshes.new(name+'2');nm.from_pydata(V.tolist(),[],F.tolist());nm.polygons.foreach_set('use_smooth',[True]*len(nm.polygons));o.modifiers.clear();o.data=nm
    e=1e-6;q=V/K;g=np.stack([field(q+np.eye(3)[i]*2e-4,name)-field(q-np.eye(3)[i]*2e-4,name) for i in range(3)],-1);g/=np.linalg.norm(g,axis=1)[:,None]
    print(name,len(V),'points',len(F),'triangles, length %.3f'%(V[:,1].max()-V[:,1].min()));return o,V,F,g
if __name__=='__main__':
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;out={};obs=[]
    for k in POSE:
        o,V,F,N=build(k,1500);obs.append(o);assert len(V)<65535
        out[k]={'p':base64.b64encode(np.round(V*2e5).astype('<i2').tobytes()).decode(),'n':base64.b64encode(np.round(N*127).astype('i1').tobytes()).decode(),'i':base64.b64encode(F.astype('<u2').tobytes()).decode()}
    json.dump(out,open(R+'/hands.json','w'),separators=(',',':'));print(os.path.getsize(R+'/hands.json')//1024,'KB')
    p=R+'/../index.html';s=open(p,encoding='utf8').read();a=s.find('/*HNDD*/')
    if a>=0:
        b=s.index('/*END*/',a);s=s[:a]+'/*HNDD*/'+json.dumps(out,separators=(',',':'))+s[b:];open(p,'w',encoding='utf8').write(s);print('put into index.html')
    if len(sys.argv)>1:
        mt=bpy.data.materials.new('m');mt.diffuse_color=(.8,.5,.35,1);mt.use_nodes=True;mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.75,.42,.28,1)
        rd=bpy.data.meshes.new('rod')
        for i,o in enumerate(obs):
            o.data.materials.append(mt)
            for j,(rz) in enumerate((0,math.pi,)):
                c=o.copy();sc.collection.objects.link(c);c.rotation_mode='XYZ';c.matrix_world=__import__('mathutils').Matrix.Translation((i*.17,0,-j*.19))@__import__('mathutils').Matrix.Rotation(rz+math.radians(90)+math.radians(20),4,'Z')@__import__('mathutils').Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
            o.hide_render=True
        cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=.72;cam.location=(.255,-2,-.12);cam.rotation_euler=(math.pi/2,0,0)
        l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));sc.collection.objects.link(l);l.data.energy=4;l.rotation_euler=(.9,.5,.2)
        w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.7,1)
        sc.render.engine='CYCLES';sc.cycles.samples=12;sc.render.resolution_x=1000;sc.render.resolution_y=560;sc.render.filepath=os.path.abspath(sys.argv[1]);bpy.ops.render.render(write_still=True)
