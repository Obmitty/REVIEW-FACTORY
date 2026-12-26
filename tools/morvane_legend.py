"""Morvane, made heavier. Run: python3 tools/morvane_legend.py  (pip install bpy)
Reads glb/dark_knight.glb (as made by morvane_clips.py), writes it back with:
  armour  - bigger pauldrons with lames, tassets, a high gorget, a longer greatsword, taller crown
  cloak   - a new full-length cloak on five chains of five bones; its motion is simulated (weight, wind, floor, body) and baked into every clip
  clips   - idle rise slam sweep stagger death (body kept), and new: walk (feet solved onto the ground), draw, carry, cleave, bound, feel
Run it on the ORIGINAL file only once: it stops if the new cloak is already there. WALK_SPEED (printed) = ground speed in model units per second."""
import bpy,math,sys,os,random
import numpy as np
from mathutils import Matrix,Vector,Euler
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SRC=os.environ.get('DK_SRC',ROOT+'/glb/dark_knight.glb');OUT=os.environ.get('DK_OUT',ROOT+'/glb/dark_knight.glb')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=SRC)
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'):bpy.data.objects.remove(o)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene;sc.render.fps=24;D=math.radians
OB={o.data.materials[0].name:o for o in bpy.data.objects if o.type=='MESH'}
assert 'ck0_0' not in arm.data.bones,'already done: start from the original glb'
def act(A):
    arm.animation_data.action=A;arm.animation_data.action_slot=A.slots[0]
def ss(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
# ---------------------------------------------------------------- armour
def groups(o):return {g.index:g.name for g in o.vertex_groups}
def dom(o,v,G):
    return max(((G[g.group],g.weight) for g in v.groups),key=lambda q:q[1],default=('',0))[0]
GRIP=Vector((0,-.33,1.16))
for nm,o in OB.items():
    G=groups(o)
    for v in o.data.vertices:
        b=dom(o,v,G);p=v.co
        if b=='sword':                                   # a longer, broader blade; the hilt keeps its size
            d=GRIP.z-.10-p.z
            if d>0:p.z=GRIP.z-.10-d*1.34;p.x*=1.22
        elif b.startswith('upper_arm') and p.z>1.60:     # pauldrons
            s=1 if p.x>0 else -1;c=Vector((s*.33,0,1.74));q=p-c;k=1.36;v.co=c+Vector((q.x*k+s*.050,q.y*k,q.z*k+.03))
        elif b=='head' and p.z>2.30:p.z=2.30+(p.z-2.30)*1.75;p.x*=1.06;p.y*=1.06
        elif b=='chest' and p.z>1.45:p.x*=1.13;p.y*=1.08
def addmesh(mat,verts,faces,weights):
    """new part on an existing material; weights = {bone:w} or fn(co)->{bone:w}"""
    o=OB[mat];me=bpy.data.meshes.new('n');me.from_pydata(verts,[],faces);me.update()
    n=bpy.data.objects.new('n',me);sc.collection.objects.link(n);me.materials.append(o.data.materials[0])
    for i,v in enumerate(verts):
        for b,w in (weights(Vector(v)) if callable(weights) else weights).items():
            if w<=0:continue
            g=n.vertex_groups.get(b) or n.vertex_groups.new(name=b);g.add([i],w,'REPLACE')
    for p in me.polygons:p.use_smooth=True
    PARTS.setdefault(mat,[]).append(n)
PARTS={}
def plate(fn,nu,nv,th,mat,w,rim=None):
    """a curved plate with thickness and a raised rim. fn(u,v)->(point,normal)"""
    V=[];F=[]
    for s in(0,1):
        for j in range(nv+1):
            for i in range(nu+1):
                p,n=fn(i/nu,j/nv);e=min(i,nu-i,j if rim!='bottom' else 9,nv-j);V.append(tuple(p+n*(th*s+(.007 if e==0 and s else 0))))
    N=(nu+1)*(nv+1);ix=lambda s,i,j:s*N+j*(nu+1)+i
    for j in range(nv):
        for i in range(nu):
            F.append((ix(1,i,j),ix(1,i+1,j),ix(1,i+1,j+1),ix(1,i,j+1)));F.append((ix(0,i,j+1),ix(0,i+1,j+1),ix(0,i+1,j),ix(0,i,j)))
    for i in range(nu):
        F.append((ix(0,i,0),ix(0,i+1,0),ix(1,i+1,0),ix(1,i,0)));F.append((ix(1,i,nv),ix(1,i+1,nv),ix(0,i+1,nv),ix(0,i,nv)))
    for j in range(nv):
        F.append((ix(1,0,j),ix(1,0,j+1),ix(0,0,j+1),ix(0,0,j)));F.append((ix(0,nu,j),ix(0,nu,j+1),ix(1,nu,j+1),ix(1,nu,j)))
    addmesh(mat,V,F,w)
for s in(1,-1):
    sd='L' if s>0 else 'R'
    for k in range(3):                                   # lames down the upper arm, each tucked under the one above
        def f(u,v,k=k):
            a=D(-105)+D(210)*u;r=.150-.012*k+.018*v;z=1.66-.085*k-.12*v;c=Vector((s*(.335+.010*k),-.02-.035*(k+v),0));n=Vector((s*math.cos(a),math.sin(a),.25)).normalized();return c+Vector((s*math.cos(a)*r,math.sin(a)*r,z)),n
        plate(f,14,3,.014,'dk_steel' if k%2==0 else 'dk_steel_dark',{'upper_arm.'+sd:1})
    def g(u,v):                                          # tassets over the thighs
        a=D(-150)+D(118)*u if s<0 else D(-30)-D(118)*u;a=D(-90)+s*(D(16)+D(82)*u);r=.225+.055*v;z=1.10-.36*v+.06*abs(u-.5);n=Vector((math.cos(a),math.sin(a)*.8,.12)).normalized();return Vector((math.cos(a)*r,math.sin(a)*r*.86,z)),n
    plate(g,10,7,.014,'dk_steel',lambda c,sd=sd:{'hips':1-.65*ss(1.06,.78,c.z),'thigh.'+sd:.65*ss(1.06,.78,c.z)})
def g(u,v):a=D(18)+D(144)*u;r=.195+.075*v;z=1.80+.23*v*(1-.35*abs(2*u-1)**3);n=Vector((math.cos(a),math.sin(a),-.2)).normalized();return Vector((math.cos(a)*r,math.sin(a)*r*.95+.02,z)),n
plate(g,18,5,.013,'dk_steel_dark',{'chest':1})          # gorget, open at the front so the helm still reads
# ---------------------------------------------------------------- cloak
cl=OB['dk_cloth'];G=groups(cl);import bmesh
bm=bmesh.new();bm.from_mesh(cl.data);dl=bm.verts.layers.deform.active;kill=[v for v in bm.verts if any(G[g].startswith('cloak') and w>.02 for g,w in v[dl].items()) or (v.co.y>.13 and v.co.z>1.6)]
bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(cl.data);bm.free();print('old cloak verts removed',len(kill),'left',len(cl.data.vertices))
NC,NS=5,5;LEN=2.02;XS=[-.40,-.20,0,.20,.40]
def rest_pt(c,t):                                        # chain c, 0..1 down
    x=XS[c]*(1+.55*t);y=.21+.05*(1-abs(c-2)/2)+.30*t*t;z=1.80-.03*abs(c-2)-LEN*.86*t;return Vector((x,y,max(.03,z)))
bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT');eb=arm.data.edit_bones
for i in(1,2,3):eb.remove(eb['cloak%d'%i])
for c in range(NC):
    par=eb['chest']
    for k in range(NS):
        b=eb.new('ck%d_%d'%(c,k));b.head=rest_pt(c,k/NS);b.tail=rest_pt(c,(k+1)/NS);b.parent=par;par=b
bpy.ops.object.mode_set(mode='OBJECT')
for g in list(cl.vertex_groups):
    if g.name.startswith('cloak'):cl.vertex_groups.remove(g)
NU,NV=44,34;R=random.Random(5);hem=[.80+.20*(.5+.5*math.sin(i*1.7+1))*(.6+.4*R.random()) for i in range(NU+1)]
V=[];W=[]
for j in range(NV+1):
    for i in range(NU+1):
        u=i/NU*(NC-1);c=min(NC-2,int(u));fu=u-c;t=j/NV*min(1,hem[i]);a=rest_pt(c,t).lerp(rest_pt(c+1,t),fu);fold=.012+.045*t
        a.y+=fold*math.sin(i/NU*math.pi*13)+.02*math.sin(i/NU*math.pi*5+1)*t;V.append(tuple(a));q=min(NS-1e-4,t*NS)-.5;k0=max(0,int(math.floor(q)));k1=min(NS-1,k0+1);fk=max(0,min(1,q-k0));w={}
        for cc,wc in((c,1-fu),(c+1,fu)):
            for kk,wk in((k0,1-fk),(k1,fk)):w['ck%d_%d'%(cc,kk)]=w.get('ck%d_%d'%(cc,kk),0)+wc*wk
        if t<.10:
            m=1-t/.10
            for z in w:w[z]*=1-m
            w['chest']=m
        W.append(w)
F=[(j*(NU+1)+i,j*(NU+1)+i+1,(j+1)*(NU+1)+i+1,(j+1)*(NU+1)+i) for j in range(NV) for i in range(NU)]
F=[f for f in F if not(f[0]//(NU+1)>NV*.72 and R.random()<.05)]                 # a few holes near the hem
_it=iter(W);addmesh('dk_cloth',V,F,lambda c:next(_it))
for mat,L in PARTS.items():                              # join into the existing skinned meshes: no extra draw calls
    o=OB[mat]
    for n in L:n.matrix_world=o.matrix_world.copy();n.parent=o.parent
    bpy.ops.object.select_all(action='DESELECT')
    for n in L:n.select_set(True)
    o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
# ---------------------------------------------------------------- posing
PB=arm.pose.bones;BODY=['root','hips','spine','chest','head','upper_arm.L','forearm.L','hand.L','upper_arm.R','forearm.R','hand.R','thigh.L','shin.L','foot.L','thigh.R','shin.R','foot.R','sword']
rest={b.name:b.matrix_local.copy() for b in arm.data.bones};BL={b.name:b for b in arm.data.bones}
def sample(a,f):
    act(bpy.data.actions[a]);sc.frame_set(int(f));bpy.context.view_layer.update();return {n:PB[n].matrix.copy() for n in BODY}
def keys(x,ks):
    for (t0,v0),(t1,v1) in zip(ks,ks[1:]):
        if x<=t1:
            k=ss(t0,t1,x);return [a+(b-a)*k for a,b in zip(v0,v1)]
    return list(ks[-1][1])
rotv=lambda r:Euler((r[0],r[2],r[1]),'XYZ').to_matrix().to_4x4()
def about(p,Q):return Matrix.Translation(p)@Q@Matrix.Translation(-p)
S0=sample('idle',1)
FV={}                                                    # the real soles: vertices that follow each foot
for sd in 'LR':
    P=[]
    for o in OB.values():
        G=groups(o);P+=[o.matrix_world@v.co for v in o.data.vertices if dom(o,v,G)=='foot.'+sd]
    FV[sd]=np.array([[*(rest['foot.'+sd].inverted()@(arm.matrix_world.inverted()@p)),1] for p in P]).T
solez=lambda sd,M:float((np.array(M)[2]@FV[sd]).min())
def aim(n,h,t):
    rd=(BL[n].tail_local-BL[n].head_local).normalized();q=rd.rotation_difference((t-h).normalized());return Matrix.Translation(h)@q.to_matrix().to_4x4()@rest[n].to_3x3().to_4x4()
def two(M,a,b,h,e,pole,la,lb):
    d=e-h;L=min(d.length,(la+lb)*.998);u=d.normalized();e=h+u*L;p=(pole-u*pole.dot(u)).normalized();c=max(-1,min(1,(la*la+L*L-lb*lb)/(2*la*L)));m=h+u*la*c+p*la*math.sqrt(1-c*c);M[a]=aim(a,h,m);M[b]=aim(b,m,e);return e
LEG=(BL['thigh.L'].length,BL['shin.L'].length);ARM=(BL['upper_arm.L'].length,BL['forearm.L'].length)
def swordD(grip,d,gx=(1,0,0)):
    """how far the sword (and any hand on it) has moved from its planted rest: blade along d, crossguard near gx"""
    d=Vector(d).normalized();x=Vector(gx);x=(x-d*x.dot(d)).normalized();y=(-d).cross(x);Q=Matrix((x,y,-d)).transposed().to_4x4();return Matrix.Translation(Vector(grip))@Q@Matrix.Translation(-GRIP)
def body(h=(0,0,0),r=(0,0,0),c=(0,0,0),hd=(0,0,0),fl=(0,0,0,0),fr=(0,0,0,0),sw=None,lh=None,plant=True,S=None):
    """one pose. h hips move, r/c/hd hips, chest, head turn (pitch,yaw,roll), feet (x,y,lift,pitch), sw=(grip,dir,guard), lh = free left wrist or None = on the hilt"""
    S=S or S0;M={k:S[k].copy() for k in S};hp=S['hips'].translation;H=Matrix.Translation(Vector(h))@about(hp,rotv(r));M['hips']=H@S['hips'];sp=H@S['spine'];M['spine']=about(sp.translation,rotv([x*.4 for x in c]))@sp
    K=M['spine']@S['spine'].inverted();ch=K@S['chest'];C=about(ch.translation,rotv([x*.6 for x in c]))@K;M['chest']=C@S['chest'];h0=C@S['head'];M['head']=about(h0.translation,rotv(hd))@h0
    for sd,o in(('L',fl),('R',fr)):
        hip=H@S['thigh.'+sd].translation;F=S['foot.'+sd].copy();F.translation+=Vector(o[:3]);F=about(F.translation,Matrix.Rotation(o[3] if len(o)>3 else 0,4,'X'))@F
        want=o[2]+.0;F.translation.z+=want-solez(sd,F)            # the lowest point of the sole sits exactly `lift` above the ground
        e=two(M,'thigh.'+sd,'shin.'+sd,hip,F.translation.copy(),Vector((0,-1,0)),*LEG);F.translation=e;M['foot.'+sd]=F
    DS=swordD(*sw) if sw else Matrix.Identity(4);M['sword']=DS@S0['sword']
    for sd,s in(('L',1),('R',-1)):
        sh=C@S['upper_arm.'+sd].translation
        if sd=='L' and lh is not None:w=Vector(lh);hm=None
        else:hm=DS@S0['hand.'+sd];w=hm.translation.copy()
        pole=(C.to_3x3()@Vector((s*.22,.85,-.40)));e=two(M,'upper_arm.'+sd,'forearm.'+sd,sh,w,pole,*ARM)
        if hm is None:hm=aim('hand.'+sd,e,e+(e-M['forearm.'+sd].translation))
        elif sd=='R' and (e-w).length>.004:M['sword']=Matrix.Translation(e-w)@M['sword']
        hm=hm.copy();hm.translation=e;M['hand.'+sd]=hm
    return M
Z=(0,0,0)
def pchip(t,X,Y):
    """smooth through every key, no overshoot, still where two keys agree"""
    n=len(X)
    if t<=X[0]:return Y[0]
    if t>=X[-1]:return Y[-1]
    h=[X[i+1]-X[i] for i in range(n-1)];d=[(Y[i+1]-Y[i])/h[i] for i in range(n-1)];m=[0]*n
    for i in range(1,n-1):
        if d[i-1]*d[i]>0:a=2*h[i]+h[i-1];b=h[i]+2*h[i-1];m[i]=(a+b)/(a/d[i-1]+b/d[i])
    i=max(k for k in range(n-1) if X[k]<=t);u=(t-X[i])/h[i];return Y[i]*(1+2*u)*(1-u)**2+m[i]*h[i]*u*(1-u)**2+Y[i+1]*u*u*(3-2*u)+m[i+1]*h[i]*u*u*(u-1)
def mixk(t,ks):
    """keys whose values are dicts for body(), blended channel by channel"""
    X=[a for a,_ in ks];o={}
    for q,n in(('h',3),('r',3),('c',3),('hd',3),('fl',4),('fr',4)):
        Y=[(tuple(A.get(q) or ())+(0,)*4)[:n] for _,A in ks];o[q]=tuple(pchip(t,X,[y[c] for y in Y]) for c in range(n))
    o['sw']=tuple(tuple(pchip(t,X,[A['sw'][r][c] for _,A in ks]) for c in range(3)) for r in range(3))
    i=max([k for k in range(len(X)-1) if X[k]<=t] or [0])
    if ks[i][1].get('lh') is not None or ks[i+1][1].get('lh') is not None:
        Y=[A.get('lh') or tuple(HILT(A['sw'])) for _,A in ks];o['lh']=tuple(pchip(t,X,[y[c] for y in Y]) for c in range(3))
    return o
HILT=lambda sw:(swordD(*sw)@S0['hand.L']).translation
PL=((0,-.33,1.16),(0,0,-1),(1,0,0))                      # planted in front
# Tim, 26 Dec 2026: no elbows sticking out. Both arms hang straight and a little away from the body (targets lie out of reach on purpose, so two() straightens them); the sword trails behind, point just clear of the ground
LOW=((-.74,.02,.40),(-.10,.80,-.50),(.30,.85,.55))
LHs=(.72,-.02,.40)
br=lambda t,k=1:math.sin(t*2*math.pi*k)
def c_carry(t):return dict(h=(0,0,-.03-.010*br(t)),r=(D(3),D(-6),0),c=(D(4)+D(1.6)*br(t),D(-4),0),hd=(D(-3)+D(1)*br(t+.1),D(8),0),fl=(.05,-.10,0),fr=(-.06,.14,0),sw=((LOW[0][0],LOW[0][1],LOW[0][2]+.008*br(t)),LOW[1],LOW[2]),lh=(LHs[0],LHs[1],LHs[2]+.008*br(t)))
STEP,ST=1.18,.62
def foot(p):
    p%=1
    if p<ST:q=p/ST;roll=ss(.62,1,q);return -STEP/2+STEP*q-.10*roll,0,D(-16)*(1-ss(0,.14,q))+D(38)*roll
    q=(p-ST)/(1-ST);k=ss(0,1,q);return STEP/2-.10*(1-q)-STEP*k,.17*math.sin(math.pi*q)**1.2,D(38)*(1-ss(0,.45,q))-D(16)*ss(.55,1,q)
def c_walk(t):
    """a slow, heavy, certain stride: chest up, shoulders square, chin down, straight arms swinging from the shoulder, the weight dropping onto each foot"""
    a=2*math.pi*t;y1,z1,p1=foot(t);y2,z2,p2=foot(t+.5);land=sum(math.exp(-((t*2-k-.10)/.13)**2) for k in(-1,0,1,2));dip=.030*math.cos(2*a-.9)-.035*land;sw=math.cos(a)
    return dict(h=(.065*math.sin(a+.4),0,-.12+dip),r=(D(2),D(9)*sw,D(2.5)*math.sin(a)),c=(D(-5)+D(3)*land,-D(18)*sw,-D(4)*math.sin(a)),hd=(D(7)-D(2.5)*land,D(9)*sw,0),fl=(.05,y1,z1,p1),fr=(-.05,y2,z2,p2),
      sw=((LOW[0][0],LOW[0][1]+.22*sw,LOW[0][2]),(LOW[1][0],LOW[1][1],LOW[1][2]+.02*sw),LOW[2]),lh=(LHs[0],LHs[1]-.42*sw,LHs[2]))
def c_draw(t):return mixk(t,[(0,dict(hd=(D(26),0,0),c=(D(9),0,0),h=(0,0,-.03),sw=PL)),(.10,dict(hd=(D(26),0,0),c=(D(9),0,0),h=(0,0,-.03),sw=PL)),(.36,dict(hd=(D(-7),0,0),c=(D(1),0,0),h=(0,0,0),sw=PL)),(.46,dict(hd=(D(-5),0,0),c=(D(8),0,0),h=(0,-.03,-.07),r=(D(5),0,0),sw=PL)),
  (.60,dict(hd=(D(-10),0,0),c=(D(-8),0,0),h=(0,.03,.01),sw=((0,-.40,1.52),(0,-.10,-1),(1,0,0)),fr=(-.05,.10,0))),(.70,dict(hd=(D(-8),D(6),0),c=(D(-6),D(-8),0),h=(0,.03,0),sw=((-.10,-.44,1.50),(-.35,-.30,-.85),(.9,-.2,0)),fr=(-.06,.14,0),lh=None)),
  (.86,dict(h=(0,0,-.05),r=(D(3),D(-8),0),c=(D(6),D(-10),0),hd=(D(-4),D(10),0),fl=(.05,-.10,0),fr=(-.06,.14,0),sw=((-.52,-.10,1.12),(-.26,.35,-.95),(.45,.75,.45)),lh=(.44,-.18,1.14))),(1,c_carry(0))])
def c_cleave(t):return mixk(t,[(0,c_carry(0)),(.18,dict(h=(0,.10,-.10),r=(D(2),D(-20),0),c=(D(-2),D(-20),0),hd=(D(-2),D(28),0),fl=(.05,-.10,0),fr=(-.10,.30,0),sw=((-.48,.02,1.30),(-.30,.90,-.25),(.3,.3,.9)),lh=(.20,-.34,1.40))),
  (.38,dict(h=(0,.14,.02),r=(D(-8),D(-6),0),c=(D(-16),D(-6),0),hd=(D(8),D(6),0),fl=(.05,-.10,0),fr=(-.10,.30,0),sw=((-.04,-.12,2.02),(0,.72,.42),(1,0,0)))),(.47,dict(h=(0,.15,.03),r=(D(-9),0,0),c=(D(-19),0,0),hd=(D(10),0,0),fl=(.05,-.20,.10),fr=(-.10,.30,0),sw=((-.02,-.08,2.05),(0,.80,.30),(1,0,0)))),(.505,dict(h=(0,-.10,-.06),r=(D(4),0,0),c=(D(-6),0,0),hd=(D(0),0,0),fl=(.06,-.58,.12),fr=(-.10,.30,0,D(8)),sw=((-.01,-.62,1.98),(0,-.12,1),(1,0,0)))),(.532,dict(h=(0,-.32,-.16),r=(D(14),0,0),c=(D(10),0,0),hd=(D(-12),0,0),fl=(.07,-.74,.02),fr=(-.10,.30,0,D(22)),sw=((0,-.98,1.44),(0,-.95,.10),(1,0,0)))),
  (.555,dict(h=(0,-.44,-.24),r=(D(20),0,0),c=(D(20),0,0),hd=(D(-20),0,0),fl=(.07,-.74,0),fr=(-.10,.30,0,D(30)),sw=((0,-1.02,1.02),(0,-.62,-.62),(1,0,0)))),(.60,dict(h=(0,-.46,-.28),r=(D(22),0,0),c=(D(24),0,0),hd=(D(-22),0,0),fl=(.07,-.74,0),fr=(-.10,.30,0,D(30)),sw=((0,-1.02,.92),(0,-.62,-.66),(1,0,0)))),
  (.74,dict(h=(0,-.44,-.25),r=(D(20),0,0),c=(D(20),0,0),hd=(D(-14),0,0),fl=(.07,-.74,0),fr=(-.10,.30,0,D(30)),sw=((0,-1.01,.95),(0,-.60,-.66),(1,0,0)))),(.88,dict(h=(0,-.12,-.08),r=(D(6),0,0),c=(D(6),0,0),hd=(D(-4),0,0),fl=(.03,-.30,.05),fr=(-.03,.06,0),sw=((0,-.55,1.24),(0,-.16,-.98),(1,0,0)))),(1,dict(sw=PL))])
def c_bound(t):                                          # the net drags him down; the last thing he does is reach
    sh=.012*math.sin(t*150)*(ss(0,.1,t)-ss(.8,.95,t));k=mixk(t,[(0,dict(sw=PL)),(.10,dict(h=(0,.12,-.10),r=(D(-10),D(8),0),c=(D(-20),D(8),D(6)),hd=(D(-18),0,D(8)),fr=(-.10,.34,0),sw=PL,lh=(.52,-.02,1.62))),
     (.26,dict(h=(0,.05,-.20),r=(D(8),D(-6),0),c=(D(12),D(-10),D(-6)),hd=(D(6),0,D(-8)),fr=(-.10,.40,0,D(20)),fl=(.06,-.12,0),sw=PL,lh=(.50,.10,1.10))),(.42,dict(h=(0,-.02,-.55),r=(D(10),0,0),c=(D(16),0,0),hd=(D(10),0,0),fr=(-.08,.52,0,D(58)),fl=(.08,-.26,0),sw=((0,-.44,1.02),(0,.05,-1),(1,0,0)),lh=(.34,-.34,.72))),
     (.56,dict(h=(0,-.02,-.57),r=(D(10),0,0),c=(D(12),0,0),hd=(D(-14),0,0),fr=(-.08,.52,0,D(58)),fl=(.08,-.26,0),sw=((0,-.44,1.00),(0,.05,-1),(1,0,0)),lh=(.26,-.50,.95))),(.74,dict(h=(0,-.05,-.56),r=(D(14),D(-10),0),c=(D(12),D(-14),0),hd=(D(-16),D(8),0),fr=(-.08,.52,0,D(58)),fl=(.08,-.26,0),sw=((0,-.44,1.00),(0,.05,-1),(1,0,0)),lh=(.16,-.78,1.30))),
     (.90,dict(h=(0,-.04,-.57),r=(D(14),D(-8),0),c=(D(14),D(-10),0),hd=(D(-12),D(6),0),fr=(-.08,.52,0,D(58)),fl=(.08,-.26,0),sw=((0,-.44,1.00),(0,.05,-1),(1,0,0)),lh=(.17,-.76,1.24))),(1,dict(h=(0,-.02,-.58),r=(D(12),0,0),c=(D(20),0,0),hd=(D(22),0,0),fr=(-.08,.52,0,D(58)),fl=(.08,-.26,0),sw=((0,-.44,.99),(0,.05,-1),(1,0,0)),lh=(.24,-.52,.86)))])
    k['c']=tuple(a+b for a,b in zip(k.get('c',Z),(sh*2,0,sh*3)));return k
KNEEL=dict(h=(0,0,-.56),r=(D(8),0,0),c=(D(22),0,0),hd=(D(28),0,0),fr=(-.08,.52,0,D(58)),fl=(.08,-.26,0),sw=((0,-.46,1.03),(0,.05,-1),(1,0,0)))
def c_feel(t):                                           # alone in the dark, kneeling at his sword. He feels a thread let go
    A=dict(KNEEL);B=dict(KNEEL,c=(D(16),0,0),hd=(D(6),D(-4),0));C=dict(KNEEL,c=(D(4),D(-8),0),hd=(D(-12),D(-16),0),h=(0,0,-.55));E=dict(C,lh=(.12,-.30,1.02));F=dict(E,c=(D(8),D(-6),0),hd=(D(8),D(-10),0));q=mixk(t,[(0,A),(.24,A),(.27,dict(A,c=(D(18),0,0),hd=(D(20),0,0))),(.36,dict(A,c=(D(20),0,0),hd=(D(22),0,0))),(.55,C),(.70,E),(.82,E),(1,F)])
    b=.006*br(t,3);q['h']=(q['h'][0],q['h'][1],q['h'][2]+b);return q
# ---------------------------------------------------------------- the cloak's own weight
def cloak(Ms,loop=False,vy=0.0,wind=.5,N=None):
    """verlet chains hung from the chest, 10 substeps a frame; returns joint positions per frame"""
    att=[rest['chest'].inverted()@rest_pt(c,0) for c in range(NC)];seg=[[(rest_pt(c,(k+1)/NS)-rest_pt(c,k/NS)).length*1.0 for k in range(NS)] for c in range(NC)]
    P=np.array([[list(rest_pt(c,k/NS)) for k in range(NS+1)] for c in range(NC)]);Q=P.copy();SUB=10;dt=1/24/SUB;n=len(Ms);runs=(3 if loop else 1);out=[];tt=0
    seq=[0]*30+list(range(n-(1 if loop else 0)))*runs
    for si,fi in enumerate(seq):
        A=Ms[fi];B=Ms[(fi+1)%(n-1) if loop else min(n-1,fi+1)] if si>=30 else A
        for s in range(SUB):
            tt+=dt;f=(s+1)/SUB;top=np.array([list((A['chest']@a).lerp(B['chest']@a,f)) for a in att]);w=np.array([.35*math.sin(tt*1.3)*wind,(1.0+.7*math.sin(tt*2.1)+.4*math.sin(tt*3.7+1))*wind+vy*2.4,.15*wind*math.sin(tt*2.7)])
            vel=(P-Q)*.988;Q=P.copy();ph=np.sin(tt*3.1+np.arange(NC)*1.3)[:,None,None]*.5*wind;P=P+vel+(np.array([0,0,-9.0])+w+ph*np.array([.5,1,0]))*dt*dt;P[:,0]=top
            hp=np.array(A['hips'].translation.lerp(B['hips'].translation,f));ch=np.array(A['chest'].translation.lerp(B['chest'].translation,f));legs=[(A['thigh.'+q].translation.lerp(B['thigh.'+q].translation,f),A['shin.'+q].translation.lerp(B['shin.'+q].translation,f),A['foot.'+q].translation.lerp(B['foot.'+q].translation,f)) for q in 'LR']
            for it in range(5):
                for k in range(NS):
                    d=P[:,k+1]-P[:,k];l=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;df=d*(1-np.array([seg[c][k] for c in range(NC)])[:,None]/l)
                    if k==0:P[:,1]-=df
                    else:P[:,k]+=df*.5;P[:,k+1]-=df*.5
                for k in range(1,NS+1):                  # neighbours keep their spacing, loosely
                    d=P[1:,k]-P[:-1,k];l=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;r=.20*(1+.55*k/NS);df=d*(1-r/l)*.16;P[:-1,k]+=df;P[1:,k]-=df
                for a,b,r in [(hp+[0,0,-.1],ch+[0,0,.15],.27)]+[(np.array(x),np.array(y),.17) for L in legs for x,y in((L[0],L[1]),(L[1],L[2]))]:
                    ab=b-a;k=np.clip(((P[:,1:]-a)@ab)/(ab@ab),0,1)[...,None];c=a+k*ab;d=P[:,1:]-c;l=np.linalg.norm(d,axis=2,keepdims=True)+1e-9;m=l<r;P[:,1:]=np.where(m,c+d/l*r,P[:,1:])
                lo=P[...,2]<.03
                if lo.any():P[...,2][lo]=.03;Q[...,0][lo]=P[...,0][lo]-(P[...,0][lo]-Q[...,0][lo])*.4;Q[...,1][lo]=P[...,1][lo]-(P[...,1][lo]-Q[...,1][lo])*.4-vy*dt*.6
        if si>=len(seq)-(n-1 if loop else n):out.append(P.copy())
    if loop:                                             # close the seam
        m=8;last=out[-m:];pre=out[0]
        for i in range(m):
            k=ss(0,1,(i+1)/(m+1));out[-m+i]=out[-m+i]*(1-k*.6)+pre*k*.6
        out.append(out[0].copy())
    return out
def bake(name,Ms,ck):
    a=bpy.data.actions.new('NEW_'+name);act_new(a);pq={}
    for i,M in enumerate(Ms):
        for c in range(NC):
            for k in range(NS):M['ck%d_%d'%(c,k)]=aim('ck%d_%d'%(c,k),Vector(ck[i][c][k]),Vector(ck[i][c][k+1]))
        for b in BODY+['ck%d_%d'%(c,k) for c in range(NC) for k in range(NS)]:
            pb=PB[b];bn=pb.bone;pb.rotation_mode='QUATERNION';pm=M[bn.parent.name] if bn.parent else None
            B=(rest[b].inverted()@M[b]) if pm is None else ((pm@(rest[bn.parent.name].inverted()@rest[b])).inverted()@M[b])
            l,q,s=B.decompose()
            if b in pq and pq[b].dot(q)<0:q.negate()
            pq[b]=q;pb.rotation_quaternion=q;pb.location=(0,0,0) if b.startswith('ck') else l;pb.scale=(1,1,1);pb.keyframe_insert('rotation_quaternion',frame=1+i)
            if not b.startswith('ck'):pb.keyframe_insert('location',frame=1+i)
    return a
def act_new(a):
    arm.animation_data.action=a
    if not a.slots:a.slots.new('OBJECT',arm.name)
    arm.animation_data.action_slot=a.slots[0]
def lift(M):
    """old clips: if a sole is under the ground, raise it and bend the leg to suit"""
    for sd in 'LR':
        z=solez(sd,M['foot.'+sd])
        if abs(z)>.003 and z<.03:F=M['foot.'+sd];F.translation.z-=z;e=two(M,'thigh.'+sd,'shin.'+sd,M['thigh.'+sd].translation.copy(),F.translation.copy(),Vector((0,-1,0)),*LEG);F.translation=e
    return M
def tuck(M):
    """old clips: same hands, elbows back against the ribs instead of out to the sides"""
    C=(M['chest']@S0['chest'].inverted()).to_3x3()
    for sd,s in(('L',1),('R',-1)):
        h=M['hand.'+sd].copy();e=two(M,'upper_arm.'+sd,'forearm.'+sd,M['upper_arm.'+sd].translation.copy(),h.translation.copy(),C@Vector((s*.22,.85,-.40)),*ARM);h.translation=e;M['hand.'+sd]=h
    return M
ONLY=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else None
acts=[];N={}
for n in('idle','rise','slam','sweep','stagger','death'):
    f=[int(x) for x in bpy.data.actions[n].frame_range];Ms=[sample(n,i) for i in range(f[0],f[1]+1)]
    if n!='death':Ms=[lift(M) for M in Ms]
    if n in('idle','rise'):Ms=[tuck(M) for M in Ms]
    N[n]=(Ms,n=='idle',0,.5)
WS=STEP/ST/(56/24);print('WALK_SPEED',round(WS,3))
for n,fn,nf,lp,vy in(('walk',c_walk,56,1,WS),('draw',c_draw,132,0,0),('carry',c_carry,72,1,0),('cleave',c_cleave,64,0,0),('bound',c_bound,150,0,0),('feel',c_feel,190,0,0)):
    N[n]=([body(**fn(i/nf)) for i in range(nf+1)],lp,vy,.25 if n=='feel' else 1.3 if n=='bound' else .7)
for n,(Ms,lp,vy,w) in N.items():
    if ONLY and n not in ONLY:continue
    acts.append(bake(n,Ms,cloak(Ms,lp,vy,w)))
    lo=[min(solez(sd,M['foot.'+sd]) for sd in 'LR') for M in Ms];print(n,len(Ms),'lowest sole %.3f..%.3f'%(min(lo),max(lo)),flush=True)
for a in list(bpy.data.actions):
    if not a.name.startswith('NEW_'):bpy.data.actions.remove(a)
ad=arm.animation_data;ad.action=None
for t in list(ad.nla_tracks):ad.nla_tracks.remove(t)
for a in acts:
    a.name=a.name[4:];a.use_fake_user=True;tr=ad.nla_tracks.new();tr.name=a.name;st=tr.strips.new(a.name,1,a);st.action_slot=a.slots[0];st.name=a.name
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_animation_mode='NLA_TRACKS',export_optimize_animation_size=True,export_yup=True,export_force_sampling=True)
print('wrote',OUT,os.path.getsize(OUT)//1024,'KB')
