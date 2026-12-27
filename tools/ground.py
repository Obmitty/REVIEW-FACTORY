#!/usr/bin/env python3
"""Blender (bpy). Makes tex/ground.webp: the ground close to the camera, three seamless sheets in one picture (1024 px).
R = turf (some 14,000 real blades and little leaves on bumpy soil), G = trodden earth with pebbles, B = gravel and cinders.
Real pieces scattered on a sheet, seen from straight above in Cycles under an open sky, a little sun: gaps are dark because light does not get there.
Each sheet is grey with a mean of .5; the game multiplies the colour of the ground by it (gTex in terrMat).   python3 tools/ground.py [turf earth gravel]"""
import bpy,sys,os,math,numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));N=1024;TMP='/tmp/ground_';R=np.random.default_rng(5)
def vn(x,y,f,s):
    X=np.floor(x*f);Y=np.floor(y*f);a=x*f-X;b=y*f-Y;a=a*a*(3-2*a);b=b*b*(3-2*b)
    def h(i,j):q=np.sin(((X+i)%f)*127.1+((Y+j)%f)*311.7+s*74.7)*43758.5453;return q-np.floor(q)
    return (h(0,0)*(1-a)+h(1,0)*a)*(1-b)+(h(0,1)*(1-a)+h(1,1)*a)*b
def fb(x,y,f,s,n=4):return sum(vn(x,y,f*2**i,s+i)*.5**i for i in range(n))/sum(.5**i for i in range(n))
def mesh(name,V,F,mat):
    m=bpy.data.meshes.new(name);m.from_pydata(V.tolist() if hasattr(V,'tolist') else V,[],F.tolist() if hasattr(F,'tolist') else F);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);m.materials.append(mat);return o
def mat(name,v,vary=.0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.9;b.inputs['Base Color'].default_value=(v,v,v,1)
    if vary:
        a=m.node_tree.nodes.new('ShaderNodeAttribute');a.attribute_name='g';m.node_tree.links.new(a.outputs['Color'],b.inputs['Base Color'])
    return m
def grey(o,vals):
    c=o.data.color_attributes.new('g','FLOAT_COLOR','POINT');a=np.ones((len(vals),4),np.float32);a[:,:3]=vals[:,None];c.data.foreach_set('color',a.ravel())
def soil(H,v,n=300,lo=-.08,hi=1.08):
    t=np.linspace(lo,hi,n);X,Y=np.meshgrid(t,t);Z=H(X%1,Y%1);V=np.stack([X,Y,Z],-1).reshape(-1,3);i=np.arange(n*n).reshape(n,n);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    o=mesh('soil',V,F,mat('soil',v));o.data.shade_smooth();return o
def wrap(P,m):# copies past the edges so the sheet is seamless
    O=[(0,0)]+[(i,j) for i in(-1,0,1) for j in(-1,0,1) if i or j];L=[]
    for i,j in O:
        q=(P[:,0]+i>-m)&(P[:,0]+i<1+m)&(P[:,1]+j>-m)&(P[:,1]+j<1+m);L.append((np.where(q)[0],i,j))
    return L
def blades(n,H,ln,wd,mt,clump):
    P=R.random((n*3,2));k=fb(P[:,0],P[:,1],5,31,3);P=P[k>np.quantile(k,1-1/3*1.0)] if clump else P[:n];n=len(P)
    A=R.uniform(0,6.283,n);L=ln*R.uniform(.5,1.3,n);W=wd*R.uniform(.7,1.3,n);U=R.uniform(.25,.95,n);G=R.uniform(.35,.95,n);VV=[];FF=[];GG=[];c=0
    for idx,i,j in wrap(P,.1):
        for q in idx:
            x,y=P[q];z=H(np.array([x]),np.array([y]))[0];ca,sa=math.cos(A[q]),math.sin(A[q]);S=4
            for s in range(S+1):
                t=s/S;r=L[q]*t*(1-.35*(1-t));h=z+L[q]*U[q]*(t*1.25-.95*t*t);w=W[q]*(1-t**2.2)*.5+1e-4
                VV+= [(x+i+ca*r-sa*w,y+j+sa*r+ca*w,h),(x+i+ca*r+sa*w,y+j+sa*r-ca*w,h+w*.4)];GG+=[G[q]*(.45+.55*t)]*2
                if s<S:FF.append((c,c+1,c+3,c+2));
                c+=2
    o=mesh('blades',VV,FF,mt);grey(o,np.array(GG,np.float32));return o
def stones(n,H,r0,r1,mt,flat=.6,ang=0,pw=2.5,g0=.35,g1=.8):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2 if ang else 3,radius=1);b=bpy.context.object;V0=np.array([v.co[:] for v in b.data.vertices]);F0=np.array([p.vertices[:] for p in b.data.polygons]);bpy.data.objects.remove(b)
    P=R.random((n,2));S=r0+(r1-r0)*R.random(n)**pw;VV=[];FF=[];GG=[];c=0
    for idx,i,j in wrap(P,r1*1.4):
        for q in idx:
            g=np.random.default_rng(int(q)+77);V=V0.copy();
            for _ in range(5 if not ang else 9):
                d=g.normal(size=3);d/=np.linalg.norm(d);h=g.uniform(.55,.9) if ang else g.uniform(.72,1.0);k=V@d;V-=np.outer(np.maximum(0,k-h),d)
            V*=g.uniform(.75,1.25,3)*[1,1,flat];a=g.uniform(0,6.283);V=V@np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
            z=H(np.array([P[q,0]]),np.array([P[q,1]]))[0];V=V*S[q]+[P[q,0]+i,P[q,1]+j,z+S[q]*flat*g.uniform(-.1,.45)];VV.append(V);FF.append(F0+c);GG.append(np.full(len(V),g.uniform(g0,g1)));c+=len(V)
    o=mesh('stones',np.concatenate(VV),np.concatenate(FF),mt);grey(o,np.concatenate(GG).astype(np.float32));
    if not ang:o.data.shade_smooth()
    return o
def shoot(name):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=False;s.render.resolution_x=s.render.resolution_y=N;s.view_settings.view_transform='Raw';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='BW';s.render.image_settings.color_depth='16'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
    l=bpy.data.lights.new('l','SUN');l.energy=1.5;l.angle=.3;o=bpy.data.objects.new('l',l);o.rotation_euler=(.75,.2,.6);bpy.context.collection.objects.link(o)
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=1;o=bpy.data.objects.new('c',c);o.location=(.5,.5,2);bpy.context.collection.objects.link(o);s.camera=o;s.render.filepath=TMP+name+'.png';bpy.ops.render.render(write_still=True)
def clean():bpy.ops.wm.read_factory_settings(use_empty=True)
def turf():
    H=lambda x,y:.035*fb(x,y,6,3)+.008*fb(x,y,40,9,2);soil(H,.20);m=mat('b',.5,1);blades(9000,H,.055,.0075,m,1);blades(3500,H,.030,.013,m,0);stones(40,H,.004,.012,mat('s',.5,1))
def earth():
    H=lambda x,y:.030*fb(x,y,4,13)+.012*fb(x,y,22,19,3)+.004*fb(x,y,90,29,2);soil(H,.42,520);m=mat('s',.5,1);stones(420,H,.004,.028,m,.55,0,4.5,.36,.56);blades(420,H,.05,.004,m,0)
def gravel():
    H=lambda x,y:.025*fb(x,y,5,23)+.010*fb(x,y,50,39,3);soil(H,.30,420);m=mat('s',.5,1);stones(2600,H,.005,.040,m,.7,1,3.2)
for n in sys.argv[1:] or ['turf','earth','gravel']:clean();globals()[n]();shoot(n);print(n,'done',flush=True)
L=[]
from scipy.ndimage import gaussian_filter
for n in ['turf','earth','gravel']:
    a=np.asarray(Image.open(TMP+n+'.png')).astype(float);a/=a.max();a=a/(gaussian_filter(a,120,mode='wrap')+1e-6)   # even: no patch that shows the repeat
    a=(a-a.mean())/a.std()*.155+.5;L.append(np.clip(a,0,1));print(n,np.percentile(L[-1],[1,50,99]).round(2))
Image.fromarray((np.stack(L,-1)*255).astype(np.uint8)).save(ROOT+'/tex/ground.webp',quality=86,method=6);print(os.path.getsize(ROOT+'/tex/ground.webp'))
Image.fromarray((np.concatenate(L,1)*255).astype(np.uint8)).resize((1500,500)).save('/tmp/ground_prev.jpg')
