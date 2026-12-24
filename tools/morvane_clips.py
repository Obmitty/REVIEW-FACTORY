import bpy,math
from mathutils import Matrix,Vector,Quaternion,Euler
from dk import load,setact
arm=load();sc=bpy.context.scene;sc.render.fps=24
D=math.radians
# ---- cloak chain: three new bones down the back, weighted by height ----
cloth=[o for o in bpy.data.objects if o.name=='DK_dk_cloth'][0]
bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT');eb=arm.data.edit_bones
zs=[1.72,1.28,0.84,0.30];par=eb['chest']
for i in range(3):
    b=eb.new('cloak%d'%(i+1));b.head=(0,0.26+0.05*i,zs[i]);b.tail=(0,0.31+0.05*i,zs[i+1]);b.parent=par;par=b
bpy.ops.object.mode_set(mode='OBJECT')
mw=arm.matrix_world.inverted()@cloth.matrix_world;vg={g.index:g.name for g in cloth.vertex_groups}
cg=[cloth.vertex_groups.new(name='cloak%d'%(i+1)) for i in range(3)];n=0
for v in cloth.data.vertices:
    p=mw@v.co
    if p.y<0.12 or p.z>1.78: continue
    n+=1;t=max(0,min(2.999,(1.80-p.z)/0.5));k=int(t);f=t-k;f=f*f*(3-2*f)
    w=[0,0,0]
    if t<1: base=1-f;w[0]=f
    else: base=0;w[k-1]=1-f;w[min(2,k)]+=f
    for g in list(v.groups):
        if vg.get(g.group):cloth.vertex_groups[g.group].add([v.index],g.weight*base,'REPLACE')
    for i in range(3):
        if w[i]>0:cg[i].add([v.index],w[i],'REPLACE')
print('cloak verts',n,'of',len(cloth.data.vertices))
PB=arm.pose.bones;ORDER=['root','hips','spine','chest','head','upper_arm.L','forearm.L','hand.L','upper_arm.R','forearm.R','hand.R','thigh.L','shin.L','foot.L','thigh.R','shin.R','foot.R','sword','cloak1','cloak2','cloak3']
def ss(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def keys(x,ks):  # smooth keyed scalar/tuple curve
    for (t0,v0),(t1,v1) in zip(ks,ks[1:]):
        if x<=t1:
            k=ss(t0,t1,x);return [a+(b-a)*k for a,b in zip(v0,v1)]
    return list(ks[-1][1])
def sample(a,f):
    setact(arm,a);sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();return {n:PB[n].matrix.copy() for n in ORDER}
# mods return hips offset (x,y,z), hips rot (pitch,yaw,roll), chest rot, footL offset, footR offset; character faces -Y
Z=(0,0,0)
def m_idle(t):
    s=math.sin(t*2*math.pi);c=math.cos(t*2*math.pi);return (0.028*s,0,-0.012-0.012*c),(0,D(2)*s,D(1.2)*s),(D(1.4)*c,-D(2.5)*s,-D(1)*s),Z,Z,(D(1)*c,D(5)*math.sin(t*2*math.pi+1),0)
def m_slam(t):
    h=keys(t,[(0,Z),(.2,(0,.16,-.07)),(.38,(0,.20,.03)),(.5,(0,-.40,-.15)),(.56,(0,-.42,-.18)),(.7,(0,-.38,-.14)),(1,Z)])
    r=keys(t,[(0,Z),(.38,(D(-7),D(-10),0)),(.5,(D(14),D(8),0)),(.7,(D(11),D(6),0)),(1,Z)])
    c=keys(t,[(0,Z),(.38,(D(-12),D(-8),0)),(.5,(D(8),D(5),0)),(.54,(D(12),D(5),0)),(.7,(D(8),D(4),0)),(1,Z)])
    lift=lambda a,b,hh:hh*math.sin(math.pi*max(0,min(1,(t-a)/(b-a))))
    fl=keys(t,[(0,Z),(.36,Z),(.5,(.05,-.62,0)),(.76,(.05,-.62,0)),(.95,Z),(1,Z)]);fl[2]=lift(.36,.5,.22)+lift(.78,.95,.1)
    fr=keys(t,[(0,Z),(.05,Z),(.2,(-.05,.30,0)),(.82,(-.05,.30,0)),(.98,Z),(1,Z)]);fr[2]=lift(.05,.2,.10)+lift(.82,.98,.09)
    return h,r,c,fl,fr,keys(t,[(0,Z),(.38,(D(-10),0,0)),(.52,(D(14),0,0)),(.72,(D(-6),0,0)),(1,Z)])
def m_sweep(t):
    lift=lambda a,b,hh:hh*math.sin(math.pi*max(0,min(1,(t-a)/(b-a))))
    h=keys(t,[(0,Z),(.3,(-.06,.14,-.12)),(.5,(.08,-.24,-.16)),(.68,(.09,-.26,-.17)),(1,Z)])
    r=keys(t,[(0,Z),(.32,(D(3),D(-24),0)),(.52,(D(6),D(26),0)),(.62,(D(6),D(32),0)),(1,Z)])
    c=keys(t,[(0,Z),(.34,(D(-3),D(-16),D(-4))),(.55,(D(5),D(20),D(5))),(.66,(D(5),D(26),D(5))),(1,Z)])
    fl=keys(t,[(0,Z),(.30,Z),(.48,(.12,-.46,0)),(.74,(.12,-.46,0)),(.95,Z),(1,Z)]);fl[2]=lift(.3,.48,.14)+lift(.76,.95,.09)
    fr=keys(t,[(0,Z),(.06,Z),(.24,(-.10,.26,0)),(.8,(-.10,.26,0)),(.98,Z),(1,Z)]);fr[2]=lift(.06,.24,.09)+lift(.8,.98,.08)
    return h,r,c,fl,fr,keys(t,[(0,Z),(.3,(0,D(26),0)),(.5,(0,D(-20),0)),(.7,(0,D(-26),0)),(1,Z)])
def m_stagger(t):
    lift=lambda a,b,hh:hh*math.sin(math.pi*max(0,min(1,(t-a)/(b-a))))
    h=keys(t,[(0,Z),(.16,(-.06,.26,-.10)),(.42,(-.10,.46,-.24)),(.6,(-.05,.40,-.20)),(1,Z)])
    r=keys(t,[(0,Z),(.16,(D(-14),D(9),D(-5))),(.45,(D(8),D(12),D(-8))),(1,Z)])
    c=keys(t,[(0,Z),(.14,(D(-18),D(10),D(-8))),(.45,(D(16),D(8),D(-6))),(1,Z)])
    fr=keys(t,[(0,Z),(.22,(-.10,.52,0)),(.78,(-.10,.52,0)),(1,Z)]);fr[2]=lift(0,.22,.14)+lift(.78,1,.08)
    fl=keys(t,[(0,Z),(.2,Z),(.42,(.06,.30,0)),(.62,(.06,.30,0)),(.84,Z),(1,Z)]);fl[2]=lift(.2,.42,.10)+lift(.62,.84,.07)
    return h,r,c,fl,fr,keys(t,[(0,Z),(.12,(D(-22),0,D(8))),(.45,(D(18),0,D(-6))),(1,Z)])
def m_keep(t): return Z,Z,Z,Z,Z,Z
STEP=.92
def foot(p):
    p%=1
    if p<.62: q=p/.62;return -STEP/2+STEP*q,0.0,(D(-14)*(1-ss(0,.18,q))+D(34)*ss(.72,1,q)),.10*ss(.72,1,q)
    q=(p-.62)/.38;return STEP/2-STEP*ss(0,1,q),.15*math.sin(math.pi*q),D(34)*(1-ss(0,.4,q))-D(14)*ss(.6,1,q),.10*(1-ss(0,.35,q))
def m_walk(t):
    a=2*math.pi*t;y1,z1,p1,e1=foot(t);y2,z2,p2,e2=foot(t+.5)
    return (0.045*math.sin(a),0,-.085+.035*math.cos(2*a+2.2)),(D(5),D(9)*math.cos(a),D(2.5)*math.sin(a)),(D(3)+D(2)*math.cos(2*a),-D(15)*math.cos(a),-D(3)*math.sin(a)),(0,y1,z1+e1,p1),(0,y2,z2+e2,p2),(D(-4),D(5)*math.cos(a),0)
def rotv(r): return Euler((r[0],r[2],r[1]),'XYZ').to_matrix().to_4x4()
def about(p,R): return Matrix.Translation(p)@R@Matrix.Translation(-p)
rest={b.name:b.matrix_local.copy() for b in arm.data.bones};Ld=[(arm.data.bones[a].length) for a in('thigh.L','shin.L')]
def aim(name,head,tail,ref):
    # orient a leg bone from its rest frame with the least twist
    rd=(arm.data.bones[name].tail_local-arm.data.bones[name].head_local).normalized();q=rd.rotation_difference((tail-head).normalized());return Matrix.Translation(head)@(q.to_matrix().to_4x4())@rest[name].to_3x3().to_4x4()
def build(name,src,fr,mod,srcf=None,loop=False,loops=1):
    N=fr;src_s=[sample(bpy.data.actions[src],(1+i) if srcf is None else srcf) for i in range(N+1)];out=[]
    for i in range(N+1):
        t=i/N;S=src_s[i];h,r,c,fl,fr_,hd=mod(t);M={k:S[k].copy() for k in S}
        hp=S['hips'].translation.copy();H=Matrix.Translation(Vector(h))@about(hp,rotv(r));M['hips']=H@S['hips'];sp=H@S['spine'];M['spine']=about(sp.translation,rotv([x*.4 for x in c]))@sp
        K=M['spine']@S['spine'].inverted();ch=K@S['chest'];C=about(ch.translation,rotv([x*.6 for x in c]))@K;M['chest']=C@S['chest'];hd0=C@S['head'];M['head']=about(hd0.translation,rotv(hd))@hd0
        for b in('upper_arm.L','forearm.L','hand.L','upper_arm.R','forearm.R','hand.R','sword'):M[b]=C@S[b]
        for sd,o in(('L',fl),('R',fr_)):
            hip=H@S['thigh.'+sd].translation;ank=S['foot.'+sd].translation+Vector(o[:3]);d=ank-hip;L=d.length;a,b=Ld;Lm=(a+b)*.999
            if L>Lm: ank=hip+d*(Lm/L);d=ank-hip;L=Lm
            u=d.normalized();fw=Vector((0,-1,0));fw=(fw-u*fw.dot(u)).normalized();ca=max(-1,min(1,(a*a+L*L-b*b)/(2*a*L)));kn=hip+u*(a*ca)+fw*(a*math.sqrt(1-ca*ca))
            M['thigh.'+sd]=aim('thigh.'+sd,hip,kn,S);M['shin.'+sd]=aim('shin.'+sd,kn,ank,S)
            F=S['foot.'+sd].copy();F.translation=ank;pt=o[3] if len(o)>3 else 0
            M['foot.'+sd]=about(ank,Matrix.Rotation(pt,4,'X'))@F
        out.append(M)
    # cloak: damped springs dragged by the chest
    ang=[[0,0],[0,0],[0,0]];vel=[[0,0],[0,0],[0,0]];pa=None;pv=Vector();cl=[]
    for lp in range(3 if loop else 1):
        for i in range(N+(0 if loop else 1)):
            C=out[i]['chest'];p=C@Vector((0,0.0,0));v=(p-pa) if pa is not None else Vector();pa=p.copy();ac=v-pv;pv=v
            e=(C@rest['chest'].inverted()).to_euler();fwd=.022*24/24 if name=='walk' else 0
            for k in range(3):
                wind=.05*math.sin(i/N*2*math.pi*(2 if loop else 1)+k*1.1)
                tgt=[-e.x*.55*(k==0)+D(6+5*k)*0+(-v.y-0)*(-1.7)+D(13 if name=='walk' else 3)*(k+1)/2+wind*.8,(-e.z*.5*(k==0))-v.x*2.2+.04*math.sin(i/N*2*math.pi+k)]
                for j in(0,1):
                    vel[k][j]=(vel[k][j]+(tgt[j]-ang[k][j])*(.20-.045*k))*.74;ang[k][j]+=vel[k][j]
            if lp==(2 if loop else 0):cl.append([list(x) for x in ang])
    if loop:cl.append([list(x) for x in cl[0]])
    act=bpy.data.actions.new('NEW_'+name);arm.animation_data.action=act
    pq={}
    for i in range(N+1):
        M=out[i]
        for b in ORDER:
            pb=PB[b];bn=pb.bone;pb.rotation_mode='QUATERNION'
            if b.startswith('cloak'):
                k=int(b[-1])-1;x=max(-.25,min(.95,cl[i][k][0]));pb.matrix_basis=(rest[b].to_3x3().inverted()@(Matrix.Rotation(x,3,'X')@Matrix.Rotation(max(-.6,min(.6,cl[i][k][1])),3,'Z'))@rest[b].to_3x3()).to_4x4()
            else:
                pm=M[bn.parent.name] if bn.parent else None
                pb.matrix_basis=(rest[b].inverted()@M[b]) if pm is None else ((pm@(rest[bn.parent.name].inverted()@rest[b])).inverted()@M[b])
            q=pb.rotation_quaternion.copy()
            if b in pq and pq[b].dot(q)<0:q.negate();pb.rotation_quaternion=q
            pq[b]=q
            pb.keyframe_insert('rotation_quaternion',frame=1+i);pb.keyframe_insert('location',frame=1+i);
    return act
acts=[build('idle','idle',72,m_idle,loop=True),build('rise','rise',48,m_keep),build('slam','slam',56,m_slam),build('sweep','sweep',44,m_sweep),build('stagger','stagger',24,m_stagger),build('death','death',72,m_keep),build('walk','slam',36,m_walk,srcf=1,loop=True)]
for a in list(bpy.data.actions):
    if not a.name.startswith('NEW_'):bpy.data.actions.remove(a)
ad=arm.animation_data
for t in list(ad.nla_tracks):ad.nla_tracks.remove(t)
for a in acts:
    a.name=a.name[4:];a.use_fake_user=True
if __name__=='__main__':
    ad.action=None
    for a in acts:
        tr=ad.nla_tracks.new();tr.name=a.name;tr.strips.new(a.name,1,a);tr.mute=False
    for o in list(bpy.data.objects):
        if o.name.startswith('Icosphere') and not o.parent:bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath='/home/claude/t/dark_knight_new.glb',export_format='GLB',export_animation_mode='NLA_TRACKS',export_optimize_animation_size=True,export_yup=True,export_force_sampling=True)
