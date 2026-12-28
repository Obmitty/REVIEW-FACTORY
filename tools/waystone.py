#!/usr/bin/env python3
"""Blender (bpy). The waystones (Tim, 28 Dec 2026): two hands of weathered rock round a flame, on a stepped ring. Light in the corners baked in Cycles.
Writes glb/waystone.bin in the format of glb/moth.bin: {lod:{part:[first byte, points, first byte of the triangles, indices]}}; parts st (stone), gl (inlay that lights up), gm (the flame), size in metres.   python3 tools/waystone.py"""
import bpy,os,json,struct,math,numpy as np
from mathutils import Vector,noise
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));R=np.random.default_rng(7)
nz=lambda v,s,k=3:noise.fractal(Vector(v)*s,1.,2.,k,noise_basis='PERLIN_ORIGINAL')
ST=np.array([.60,.58,.54]);DK=np.array([.40,.39,.38]);MO=np.array([.17,.21,.09]);LI=np.array([.74,.71,.62])
class M:
    def __init__(s):s.V=[];s.C=[];s.F=[]
    def add(s,V,C,F):k=len(s.V);s.V+=[list(v) for v in V];s.C+=[list(c) for c in C];s.F+=[[i+k for i in f] for f in F]
def rock(p):
    a=.5+.5*nz(p,1.7);b=nz(p,9);c=ST*(.86+.22*a)+(LI-ST)*max(0,b)*.5;return c*(1-.30*max(0,-nz(p,4.5)))
def surf(m,f,nu,nv,wrap,seed,rough=.03,caps=True):
    V=[];C=[]
    for j in range(nv+1):
        for i in range(nu):
            p=np.array(f(i/nu,j/nv));e=1e-2;du=np.array(f((i/nu+e)%1,j/nv))-p;dv=np.array(f(i/nu,min(1,j/nv+e)))-np.array(f(i/nu,max(0,j/nv-e)));n=np.cross(du,dv);n/=np.linalg.norm(n)+1e-9
            q=p+seed;d=rough*nz(q,2.2)+rough*.55*nz(q,6.5);cr=abs(nz(q+3,2.7,2));d-=.022*max(0,1-cr*16)           # worn faces, a few cracks
            p=p+n*d;V.append(p);c=rock(q)*(1-.35*max(0,1-cr*16));up=max(0,n[1]) if n[1]>0 else 0;k=min(1,max(0,up*1.4+nz(q,3.1)*.9-.55))+min(1,max(0,.22-p[1])*2.2)*max(0,.5+nz(q,4));k=min(.62,k);C.append(c*(1-k)+MO*k*(.85+.3*(.5+.5*nz(q,14))))
    F=[]
    for j in range(nv):
        for i in range(nu):a=j*nu+i;b=j*nu+(i+1)%nu;F+=[[a,b,a+nu],[b,b+nu,a+nu]]
    if caps:
        for j,s in((0,1),(nv,-1)):
            c0=np.mean(V[j*nu:(j+1)*nu],0);V.append(c0);C.append(rock(c0+seed));k=len(V)-1
            for i in range(nu):F.append([k,j*nu+i,j*nu+(i+1)%nu])
    m.add(V,C,F)
def hand(s,H):
    """one of the two halves: out from the foot, round the flame, in again at the tip"""
    def f(u,v):
        t=v;x=.36+.36*math.sin(math.pi*min(1,t*1.06))-.30*t**3;y=.24+H*t;w=(.26*(1-t)**.55+.055)*(1+.10*math.sin(t*9+s));d=.46*(1-t)**.62+.07;a=u*2*math.pi;ca,sa=math.cos(a),math.sin(a);e=.72
        ex=math.copysign(abs(ca)**e,ca)*w;ez=math.copysign(abs(sa)**e,sa)*d;tw=.30*t*s;X=x+ex;return (s*(X*math.cos(tw)-ez*math.sin(tw)*.4),y+.10*ex,X*math.sin(tw)*.55+ez)
    return f
def disc(r0,r1,y0,y1,n):
    def f(u,v):
        a=u*2*math.pi;k=1/max(abs(math.cos((a*n/(2*math.pi)%1-.5)*2*math.pi/n)),.01)*math.cos(math.pi/n);P=[(r0,y0),(r0*1.0,y0+(y1-y0)*.8),(r0*.975,y1),(r1,y1)];q=v*3;i=min(2,int(q));g=q-i;r=P[i][0]*(1-g)+P[i+1][0]*g;y=P[i][1]*(1-g)+P[i+1][1]*g;return (math.sin(a)*r*k,y,math.cos(a)*r*k)
    return f
def tube(m,pts,rad,col,seg=5):
    S=np.array(pts,float);n=len(S)-1;V=[];C=[]
    for i in range(n+1):
        d=S[min(n,i+1)]-S[max(0,i-1)];d/=np.linalg.norm(d);a=np.cross(d,[.13,.95,.21]);a/=np.linalg.norm(a);b=np.cross(d,a);r=rad*(1 if 0<i<n else .3)
        for j in range(seg):q=j/seg*2*math.pi;V.append(S[i]+(a*math.cos(q)+b*math.sin(q))*r);C.append(col)
    m.add(V,C,[f for i in range(n) for j in range(seg) for f in([i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+j],[i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j])])
def build(q):
    O={k:M() for k in('st','gl','gm')};m=O['st'];big=q>0
    surf(m,disc(1.72,1.1,-.9,.13,8),48 if big else 16,10 if big else 3,1,1.,.018);surf(m,disc(1.22,.1,-.2,.30,8),40 if big else 16,10 if big else 3,1,5.,.016)
    for s,H in((1,2.62),(-1,2.38)):surf(m,hand(s,H),30 if big else 9,44 if big else 9,1,11.*s,.045)
    for i in range(8):                                                                                       # eight small stones round it, no two alike
        a=(i+.5)/8*2*math.pi;h=.26+.20*R.random();r=.13+.05*R.random();c=(math.sin(a)*1.95,0,math.cos(a)*1.95);l=R.normal(size=2)*.10
        def f(u,v,c=c,h=h,r=r,l=l):b=u*2*math.pi;k=r*(1-.45*v**3)*(1 if v<.97 else .75);y=-.5+(h+.5)*v;return (c[0]+math.sin(b)*k+l[0]*y,y,c[2]+math.cos(b)*k*.8+l[1]*y)
        surf(m,f,12 if big else 5,9 if big else 2,1,20.+i,.03)
    g=O['gl'];W=(1,1,1)                                                                                      # the inlay: a line up the inside of each hand, five stars on it, a ring in the step
    for s,H in((1,2.62),(-1,2.38)):
        f=hand(s,H)
        for u0 in(.5,):tube(g,[np.array(f(u0,v))-np.array([s*.012,0,0]) for v in np.linspace(.06,.94,22 if big else 7)],.017,W,5 if big else 3)
        for side in((.25,.75) if big else ()):
            for k,v in enumerate((.16,.30,.44,.58,.72)):
                p=np.array(f(side,v));n=np.array([0,0,1. if side<.5 else -1.]);p=p+n*.022;V=[p+n*.012];e=.052-.005*k
                for j in range(8):b=j/8*2*math.pi;rr=e if j%2==0 else e*.36;V.append(p+np.array([math.sin(b)*rr,math.cos(b)*rr,0]))
                g.add(V,[W]*9,[[0,1+j,1+(j+1)%8] for j in range(8)])
            tube(g,[np.array(f(side,v))+np.array([0,0,.016 if side<.5 else -.016]) for v in np.linspace(.12,.76,18)],.0075,W,4)
    tube(g,[(math.sin(a)*1.40,.148,math.cos(a)*1.40) for a in np.linspace(0,2*math.pi,57 if big else 17)],.020,W,5 if big else 3)
    if big:
        for i in range(8):a=i/8*2*math.pi;tube(g,[(math.sin(a)*r,.148,math.cos(a)*r) for r in(1.44,1.52,1.60)],.013,W,4)
    c=O['gm'];n=6                                                                                            # the flame: a long cut stone, point up
    P=[(0,-.34),(.13,-.12),(.17,.03),(.10,.26),(0,.52)];V=[];F=[]
    for i,(r,y) in enumerate(P):
        for j in range(n):a=(j+.5*(i%2))/n*2*math.pi;V.append((math.sin(a)*r,y,math.cos(a)*r))
    for i in range(4):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;F+=[[a,b,a+n],[b,b+n,a+n]]
    VV=[];FF=[]                                                                                              # flat faces: every triangle its own points
    for f in F:
        if len({tuple(np.round(V[i],4)) for i in f})<3:continue
        k=len(VV);VV+=[V[i] for i in f];FF.append([k,k+1,k+2])
    c.add(VV,[W]*len(VV),FF);return O
def bake(m):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.device='CPU';w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.9
    me=bpy.data.meshes.new('s');me.from_pydata([(v[0],-v[2],v[1]) for v in m.V],[],m.F);me.update()
    import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();me.shade_smooth()
    o=bpy.data.objects.new('s',me);sc.collection.objects.link(o);me.color_attributes.new('ao','FLOAT_COLOR','POINT');me.color_attributes.active_color=me.color_attributes['ao'];o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type='AO',target='VERTEX_COLORS');a=np.empty(len(m.V)*4,np.float32);me.color_attributes['ao'].data.foreach_get('color',a)
    N=np.empty(len(m.V)*3,np.float32);me.vertices.foreach_get('normal',N);N=N.reshape(-1,3);return np.clip(a.reshape(-1,4)[:,0],0,1),np.stack([N[:,0],N[:,2],-N[:,1]],1),[list(p.vertices) for p in me.polygons]
def norms(V,F):
    N=np.zeros_like(V);t=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    for i in range(3):np.add.at(N,F[:,i],t)
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-9)
if __name__=='__main__':
    H={};B=b''
    for lod,q in(('a',1),('b',0)):
        O=build(q);H[lod]={};tot=0
        for n,m in O.items():
            V=np.array(m.V);C=np.array(m.C,float);F=np.array(m.F)
            if n=='st':ao,N,F=bake(m);F=np.array(F);C=C*(.34+.72*ao[:,None]**.9)
            else:
                c=V.mean(0);N=norms(V,F)
                if n=='gm':fl=((V[F].mean(1)-c)*np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])).sum(1)<0;F[fl]=F[fl][:,[0,2,1]];N=norms(V,F)
            k=len(V);r=np.zeros(k,dtype=[('p','<i2',3),('n','i1',3),('c','u1',3)]);r['p']=np.round(V*8192);r['n']=np.clip(np.round(N*127),-127,127);r['c']=np.clip(C*255,0,255)
            F=F.astype(np.uint16).ravel();a=len(B);B+=r.tobytes();b=len(B);B+=F.tobytes()+(b'\0'*((-len(F)*2)%4));H[lod][n]=[a,k,b,len(F)];tot+=len(F)//3
        print(lod,tot,'triangles')
    j=json.dumps(H,separators=(',',':')).encode();j+=b' '*((-len(j))%4);open(ROOT+'/glb/waystone.bin','wb').write(struct.pack('<I',len(j))+j+B);print(os.path.getsize(ROOT+'/glb/waystone.bin'))
