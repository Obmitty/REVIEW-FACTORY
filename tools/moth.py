#!/usr/bin/env python3
"""Blender (bpy). Sculpts the moths of the Dreaming Wood and the Moth Mother: furred body, ringed abdomen, head with faceted eyes, feathered feelers, jointed legs; light in the gaps baked in Cycles.
Writes glb/moth.bin: uint32 length, JSON {lod:{part:[first byte, points, first byte of the triangles, triangles]}}, then per point int16 x3 position (/8192), int8 x3 normal, uint8 x3 colour (12 bytes with padding), triangles uint16.
Parts sit on the bones of mothBody (b, ab, hd, aR, aL); size 1 = k 1; x right, y up, z forward.   python3 tools/moth.py"""
import bpy,os,json,struct,math,numpy as np
from mathutils import Vector,noise
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));R=np.random.default_rng(4)
CR=np.array([.93,.89,.81]);LOW=0;LI=np.array([.70,.63,.70]);DK=np.array([.27,.22,.33]);WH=np.array([1,.98,.93]);BL=np.array([.075,.055,.11])
def nz(v,s):return noise.fractal(Vector(v)*s,1.,2.,3,noise_basis='PERLIN_ORIGINAL')
class M:
    def __init__(s):s.V=[];s.N=[];s.C=[];s.F=[]
    def add(s,V,N,C,F):
        k=len(s.V);s.V+=[list(v) for v in V];s.N+=[list(n) for n in N];s.C+=[list(c) for c in C];s.F+=[[i+k for i in f] for f in F]
def ball(m,c,r,col,seg=(18,12),bump=.05,sc=6,seed=0,shape=None,col2=None):
    """a sculpted lump; returns a sampler for fur"""
    a,b=seg;V=[];N=[];C=[]
    def P(u,v):
        d=np.array([math.cos(u)*math.sin(v),math.cos(v),math.sin(u)*math.sin(v)]);q=1+bump*nz(d+seed,sc/3);p=d*np.array(r)*q
        if shape is not None:p=shape(p,d)
        return p+np.array(c)
    for j in range(b+1):
        for i in range(a):
            u=i/a*2*math.pi;v=max(1e-3,min(math.pi-1e-3,j/b*math.pi));p=P(u,v);du=P(u+.02,v)-p;dv=P(u,v+.02 if v<3 else v-.02)-p
            n=np.cross(du,dv)*(1 if v<3 else -1);n=n/(np.linalg.norm(n)+1e-9);d=p-np.array(c);n=n if n@d>0 else -n;V.append(p);N.append(n);k=.5+.5*n[1];C.append((np.array(col)*(k)+np.array(col2 if col2 is not None else col)*(1-k))*(.94+.12*R.random()))
    F=[]
    for j in range(b):
        for i in range(a):
            p,q=j*a+i,j*a+(i+1)%a;F+=[[p,q,p+a],[q,q+a,p+a]] if 0<j else [[q,q+a,p+a]]
    m.add(V,N,C,F);return P
def tuft(m,p,n,d,L,w,root,tip,bend=.35):
    """one lock of fur: three sides, bent once, soft normals so it takes the light like fur, not like spikes"""
    if LOW:                                            # the small ones: three triangles a lock
        d=d/np.linalg.norm(d)-np.array([0,.12,0]);s=np.cross(d,n);s/=np.linalg.norm(s)+1e-9;V=[p-n*w*.4+s*w*1.15,p-n*w*.4-s*w*1.15,p+n*w*.9,p+d*L];nn=n*.85+d*.3;m.add(V,[n,n,n,nn/np.linalg.norm(nn)],[root,root,root*.6+tip*.4,tip],[[0,2,3],[2,1,3],[1,0,3]]);return
    d=d/np.linalg.norm(d);s=np.cross(d,n+[.01,.02,.03]);s/=np.linalg.norm(s)+1e-9;t=np.cross(s,d);g=np.array([0,-1,0]);mid=p+d*L*.55+g*L*bend*.12;end=p+d*L+g*L*bend*.45
    V=[];N=[];C=[]
    for q,wd,co in((p-n*w*.4,w,root),(mid,w*.72,root*.45+tip*.55)):
        for a in(0,2.094,4.189):o=s*math.cos(a)+t*math.sin(a);V.append(q+o*wd);nn=n*.75+o*.45;N.append(nn/np.linalg.norm(nn));C.append(co)
    V.append(end);nn=n*.8+d*.4;N.append(nn/np.linalg.norm(nn));C.append(tip)
    F=[]
    for i in range(3):j=(i+1)%3;F+=[[i,j,3+i],[j,3+j,3+i],[3+i,3+j,6]]
    m.add(V,N,C,F)
def fur(m,P,c,num,L,w,flow,root,tip,vr=(.1,3.04),lift=.55,skip=None):
    g=(1+5**.5)/2
    for i in range(num):
        y=1-2*(i+.5)/num;v=math.acos(y);u=i*2*math.pi/g+R.normal()*.08
        if not vr[0]<v<vr[1]:continue
        p=P(u,v);n=p-np.array(c);n/=np.linalg.norm(n)
        if skip and skip(p,n):continue
        f=np.array(flow)-n*np.dot(flow,n);d=n*lift+f*(1-lift*.4)+R.normal(size=3)*.13;q=.75+.5*R.random();k=.86+.22*R.random();tuft(m,p,n,d,L*q,w*(.8+.4*R.random()),root*k,np.clip(tip*k,0,1))
def tube(m,pts,rad,col,seg=6,n=8,col2=None):
    from mathutils.geometry import interpolate_bezier
    P=[Vector(p) for p in pts];S=[]
    t=np.linspace(0,1,n+1);A=np.array(pts,float)
    for u in t:
        k=u*(len(A)-1);i=min(int(k),len(A)-2);f=k-i;p0=A[max(0,i-1)];p1=A[i];p2=A[i+1];p3=A[min(len(A)-1,i+2)];S.append(.5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3))
    S=np.array(S);V=[];N=[];C=[]
    for i,u in enumerate(t):
        d=S[min(n,i+1)]-S[max(0,i-1)];d/=np.linalg.norm(d);a=np.cross(d,[.13,.95,.21]);a/=np.linalg.norm(a);b=np.cross(d,a);r=np.interp(u,np.linspace(0,1,len(rad)),rad)
        for j in range(seg):q=j/seg*2*math.pi;o=a*math.cos(q)+b*math.sin(q);V.append(S[i]+o*r);N.append(o);C.append(np.array(col)*(1-u)+np.array(col2 if col2 is not None else col)*u)
    F=[]
    for i in range(n):
        for j in range(seg):p=i*seg+j;q=i*seg+(j+1)%seg;F+=[[p,p+seg,q],[q,p+seg,q+seg]]
    m.add(V,N,C,F);return S
def build(D):
    """D = how dense: 1 small moth, 2.4 the Mother"""
    big=D>1.5;sg=(26,16) if big else (14,9);q=D;fw=.86/D**.42;O={}
    m=O['b']=M();c=(0,.02,.05);P=ball(m,c,(.175,.170,.235),LI*.72,sg,.10,5,1,col2=DK)
    fur(m,P,c,int(400*q),.120,.021*fw,(0,-.25,-1),LI*.62,CR,lift=.62)
    c2=(0,.055,.205);P2=ball(m,c2,(.135,.125,.085),LI*.8,(12,7),.05,5,2,col2=DK);fur(m,P2,c2,int(260*q),.135,.020*fw,(0,.15,.55),LI*.75,WH,lift=.95)      # the ruff round the neck
    for s in(1,-1):                                                                                                     # epaulettes where the wings begin
        c3=(s*.135,.085,.06);P3=ball(m,c3,(.055,.045,.10),CR*.8,(8,6),.04,5,3);fur(m,P3,c3,int(60*q),.12,.019*fw,(s*.35,.2,-1),LI*.7,WH,lift=.5)
        for i in range(3):
            z=.15-.105*i;tube(m,[(s*.09,-.09,z),(s*.175,-.135,z+.02),(s*.205,-.205,z+.035)],(.026,.021,.014),DK*1.5,6 if big else 4,5 if big else 3,DK)
            K=tube(m,[(s*.205,-.205,z+.035),(s*.215,-.275,z-.01),(s*.175,-.345,z-.02),(s*.195,-.385,z+.015)],(.014,.011,.007,.003),DK,6 if big else 4,7 if big else 4,BL)
            for k in range(int(9*D)):
                u=R.random();a=np.array([s*.09,-.09,z])*(1-u)+np.array([s*.205,-.205,z+.035])*u;n=np.array([s*.6,R.normal()*.5,R.normal()*.7]);n/=np.linalg.norm(n);tuft(m,a+n*.012,n,n+[0,-1.1,0],.062,.011*fw,LI*.6,CR)
    m=O['ab']=M()
    for i in range(7):
        r=(.158-.0175*i);c=(0,-.013*i,-.088*i);w=CR if i%2==0 else LI*.86
        P=ball(m,c,(r,r*.93,.074),w*.7,(sg[0],8 if big else 6),.05,5,10+i,col2=DK)
        fur(m,P,c,int((78-6*i)*q),.082,.0165*fw,(0,-.12,-1),w*.52,w,lift=.30,skip=lambda p,n:n[2]>.55)
    c=(0,-.088,-.60);P=ball(m,c,(.045,.04,.06),CR*.7,(8,6),.03,5,30);fur(m,P,c,int(70*q),.13,.015*fw,(0,-.1,-1.3),LI*.6,WH,lift=.45)       # the tail tuft
    m=O['hd']=M();c=(0,0,0);P=ball(m,c,(.098,.094,.090),LI*.7,(16,10) if big else (10,7),.05,5,40,col2=DK)
    fur(m,P,c,int(170*q),.078,.0145*fw,(0,.55,-.55),LI*.7,WH,lift=.62,skip=lambda p,n:abs(n[0])>.60 and n[2]>-.1);fur(m,P,c,int(210*q),.040,.0105*fw,(0,.5,.5),LI*.85,WH,lift=.45,skip=lambda p,n:n[2]<.25 or abs(n[0])>.55)      # crown, and short fur on the face
    for s in(1,-1):
        ce=np.array([s*.071,.008,.046]);a,b=(18,12) if big else (10,7);V=[];N=[];C=[]
        ball(m,ce,(.050,.058,.046),BL,(a,b),.012,40 if big else 20,50+s,col2=BL*.6)
        c4=(s*.034,-.060,.070);P4=ball(m,c4,(.022,.030,.034),CR*.7,(7,5),.03,5,60+s);fur(m,P4,c4,int(26*q),.052,.0115*fw,(0,-.5,.7),LI*.6,CR,lift=.5)    # palps
    tube(m,[(0,-.055,.088),(0,-.085,.112),(0,-.112,.100),(0,-.108,.080),(0,-.092,.086)],(.008,.007,.006,.005,.003),DK,5,9 if big else 6,BL)                    # the rolled tongue
    for nme,s in(('aR',1),('aL',-1)):                                                                                   # feelers like ferns
        m=O[nme]=M();S=tube(m,[(0,0,0),(s*.055,.115,.075),(s*.145,.175,.20),(s*.255,.165,.35)],(.0125,.010,.007,.0025),DK*1.3,6 if big else 4,18 if big else 9,LI*.7);n=len(S)-1;K=26 if big else 13
        for i in range(1,K+1):
            u=i/(K+1);k=u*n;j=min(int(k),n-1);p=S[j]+(S[j+1]-S[j])*(k-j);d=S[j+1]-S[j];d/=np.linalg.norm(d);sd=np.cross(d,[0,1,0]);sd/=np.linalg.norm(sd);L=.088*math.sin(math.pi*min(1,u*.86+.13))**.8
            for e in(1,-1):
                o=sd*e*.86+d*.48-np.array([0,.20,0]);o/=np.linalg.norm(o);up=np.cross(o,d);up/=np.linalg.norm(up);w=.0062*(1.2 if not big else 1);V=[p-d*w,p+d*w,p+o*L*.6+d*w*.8-[0,L*.05,0],p+o*L*.6-d*w*.8-[0,L*.05,0],p+o*L-[0,L*.22,0]]
                m.add(V,[up]*5,[LI*.75]*2+[CR*.95]*2+[WH],[[0,1,2],[0,2,3],[3,2,4]])
    return O
OFF=dict(b=(0,0,0),ab=(0,-.01,-.14),hd=(0,.05,.31),aR=(.05,.135,.36),aL=(-.05,.135,.36))
def bake(O):
    """how much sky each point sees, from Cycles, with all parts in place"""
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.device='CPU';w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.16;obs=[]
    for n,m in O.items():
        me=bpy.data.meshes.new(n);o_=OFF[n];me.from_pydata([(v[0]+o_[0],-(v[2]+o_[2]),v[1]+o_[1]) for v in m.V],[],m.F);me.update();o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);me.color_attributes.new('ao','FLOAT_COLOR','POINT');me.color_attributes.active_color_index=0;ma=bpy.data.materials.new(n);ma.use_nodes=True;me.materials.append(ma);obs.append((o,m))
    for o,m in obs:
        for q,_ in obs:q.select_set(q is o)
        bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='AO',target='VERTEX_COLORS');a=np.empty(len(m.V)*4,np.float32);o.data.color_attributes['ao'].data.foreach_get('color',a);m.ao=np.clip(a.reshape(-1,4)[:,0],0,1)
H={};B=b''
for lod,D in(('s',.62),('m',2.2)):
    LOW=lod=='s'
    O=build(D);bake(O);H[lod]={};tot=0
    for n,m in O.items():
        V=np.array(m.V);N=np.array(m.N);C=np.array(m.C)*(.52+.62*m.ao[:,None]**.8);k=len(V);assert k<65536;r=np.zeros(k,dtype=[('p','<i2',3),('n','i1',3),('c','u1',3)]);r['p']=np.round(V*8192);r['n']=np.clip(np.round(N*127),-127,127);r['c']=np.clip(C*255,0,255)
        F=np.array(m.F);a_,b_,c_=V[F[:,0]],V[F[:,1]],V[F[:,2]];w=(np.cross(b_-a_,c_-a_)*(N[F[:,0]]+N[F[:,1]]+N[F[:,2]])).sum(1)<0;F[w]=F[w][:,[0,2,1]]          # every face looks outwards
        F=F.astype(np.uint16).ravel();a=len(B);B+=r.tobytes();b=len(B);B+=F.tobytes()+(b'\0'*((-len(F)*2)%4));H[lod][n]=[a,k,b,len(F)];tot+=len(F)//3
    print(lod,tot,'triangles')
j=json.dumps(H,separators=(',',':')).encode();j+=b' '*((-len(j))%4);open(ROOT+'/glb/moth.bin','wb').write(struct.pack('<I',len(j))+j+B);print(os.path.getsize(ROOT+'/glb/moth.bin'))
