"""The Dark Knight's arms for the wall scene: whole arms (gauntlet, vambrace, elbow, upper arm, pauldron) and his own greatsword (taken from dark_knight.glb).
Run:  python3 tools/knight_arms.py <repo folder>     (needs bpy)   ->  glb/knight_arms.glb
Everything is written in the wall's own frame: x right, y up, z out of the wall towards him, metres, origin at the first blow.
Clips: blow1, blow2 (re-grip first), blow3 (sticks, wrenched out), tear (both hands). Contact times are in MARKS and are repeated in index.html (WALLT)."""
import bpy,bmesh,math,sys
from mathutils import Matrix,Vector,Quaternion
REPO=sys.argv[-1].rstrip('/');FPS=30
bpy.ops.wm.read_factory_settings(use_empty=True)
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)));CI=C.inverted()
MATS={}
def mat(n,c):
    m=bpy.data.materials.new(n);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);MATS[n]=m
for n,c in(('ka_steel',(.05,.05,.065)),('ka_dark',(.02,.02,.03)),('ka_trim',(.12,.07,.22)),('ka_glow',(.7,.5,1))):mat(n,c)
class Part:
    def __init__(s,name):s.bm=bmesh.new();s.name=name;s.m=[]
    def mi(s,m):
        if m not in s.m:s.m.append(m)
        return s.m.index(m)
    def loft(s,rings,m,cap=True):
        i=s.mi(m);R=[[s.bm.verts.new(C.to_3x3()@Vector(p)) for p in r] for r in rings];n=len(R[0]);F=[]
        for a,b in zip(R,R[1:]):
            for k in range(n):F.append(s.bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k])))
        if cap:F.append(s.bm.faces.new(R[0][::-1]));F.append(s.bm.faces.new(R[-1]))
        for f in F:f.material_index=i;f.smooth=True
    def ob(s,sharp=38,bevel=0.0022):
        bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces)
        me=bpy.data.meshes.new(s.name);s.bm.to_mesh(me)
        for m in s.m:me.materials.append(MATS[m])
        o=bpy.data.objects.new(s.name,me);bpy.context.collection.objects.link(o)
        if bevel:
            b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=2;b.limit_method='ANGLE';b.angle_limit=math.radians(sharp);b.harden_normals=False
        w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True
        return o
def ring(cx,cy,cz,rx,rz,n=14,p=2.6,a0=0,tilt=0):
    """rounded-square section across the y axis"""
    o=[]
    for i in range(n):
        a=a0+i/n*2*math.pi;c,s=math.cos(a),math.sin(a);k=(abs(c)**p+abs(s)**p)**(-1/p);x=c*k*rx;z=s*k*rz;o.append((cx+x,cy+z*tilt,cz+z))
    return o
def plate(P,m,y0,y1,x0,x1,z,arch,th,over=.0,n=9,taper=1):
    """an armour lame: arched across x, lying on the back of the hand"""
    R=[]
    for y,k,dz in((y0,1,over),(y0+.25*(y1-y0),1,over*.7),(y1,taper,0)):
        top=[];bot=[]
        for i in range(n):
            u=i/(n-1)*2-1;xm=(x0+x1)/2;hw=(x1-x0)/2*k;x=xm+u*hw;h=z+dz+arch*(1-abs(u)**2.4);top.append((x,y,h));bot.append((x*.98+xm*.02,y,h-th))
        R.append(top+bot[::-1])
    P.loft(R,m)
def spike(P,m,b,t,r,n=7):
    b=Vector(b);t=Vector(t);d=(t-b).normalized();u=d.orthogonal().normalized();v=d.cross(u);P.loft([[tuple(b+(u*math.cos(a)+v*math.sin(a))*r) for a in [i/n*2*math.pi for i in range(n)]],[tuple(b+(t-b)*.55+(u*math.cos(a)+v*math.sin(a))*r*.5) for a in [i/n*2*math.pi for i in range(n)]],[tuple(t+(u*math.cos(a)+v*math.sin(a))*r*.05) for a in [i/n*2*math.pi for i in range(n)]]],m)
OBJ={}
def arm(sd,sg):   # sg: +1 thumb towards +x (left hand), -1 right hand
    # forearm: origin at the wrist, runs down -y to the elbow
    P=Part('fore'+sd)
    P.loft([ring(0,-y,0,rx,rz,18,2.3) for y,rx,rz in((.0,.052,.044),(.06,.056,.048),(.20,.070,.062),(.36,.084,.078),(.48,.078,.074),(.56,.06,.058))],'ka_dark')
    for i,(a,b,r0,r1) in enumerate(((.055,.20,.074,.086),(.17,.33,.084,.099),(.30,.47,.096,.108))):
        P.loft([ring(0,-a,0,r0*.97,r0*.9,18,2.5),ring(0,-a-.012,0,r0,r0*.94,18,2.5),ring(0,-(a+b)/2,0,(r0+r1)/2+.004,((r0+r1)/2+.004)*.94,18,2.5),ring(0,-b+.01,0,r1,r1*.94,18,2.5),ring(0,-b,0,r1*.985,r1*.92,18,2.5)],'ka_steel')
        P.loft([ring(0,-b+.024,0,r1+.004,(r1+.004)*.95,18,2.5),ring(0,-b+.010,0,r1+.006,(r1+.006)*.95,18,2.5)],'ka_trim')
    # keel along the outside, with three spines
    P.loft([[(x*w,-y,.070+h) for x,h in((-.020,0),(0,z),(.020,0),(0,-.02))] for y,w,z in((.05,.5,.016),(.18,1,.030),(.34,1.1,.036),(.47,.7,.020))],'ka_steel')
    for y,l in((.16,.050),(.27,.062),(.38,.070)):spike(P,'ka_trim',(0,-y,.092),(0,-y-.045,.092+l),.013)
    for s in(-1,1):P.loft([[(s*(.060+.10*(y-.10)),-y,.050+dz) for dz in(0,.004)]+[(s*(.052+.10*(y-.10)),-y,.058+dz) for dz in(.004,0)] for y in(.10,.24,.40)],'ka_glow')
    OBJ['fore'+sd]=P.ob()
    # upper arm: origin at the elbow, runs down -y to the shoulder. Elbow ball and cop, mail, lames, pauldron (Tim, 26 Dec 2026: whole arms, not floating forearms)
    P=Part('up'+sd);B=lambda cy,cz,r,sy=1,k=1:[ring(0,cy-math.cos(math.pi*(j+.2)/8.4)*r*sy,cz,math.sin(math.pi*(j+.2)/8.4)*r,math.sin(math.pi*(j+.2)/8.4)*r*k,20,2.05) for j in range(9)][::-1]
    P.loft(B(0,0,.104),'ka_dark');P.loft(B(.004,.034,.106,1.0,.9),'ka_steel')                     # the joint, and the cop over its point
    P.loft([ring(0,-y,0,rx,rz,18,2.2) for y,rx,rz in((.04,.090,.088),(.20,.098,.096),(.40,.112,.110),(.60,.12,.12))],'ka_dark')
    for i,(a,b,r0,r1) in enumerate(((.085,.20,.106,.122),(.17,.30,.120,.140),(.27,.41,.138,.160))):
        P.loft([ring(0,-a,0,r0*.96,r0*.92,20,2.4),ring(0,-a-.012,0,r0,r0*.96,20,2.4),ring(0,-(a+b)/2,0,(r0+r1)/2+.005,((r0+r1)/2+.005)*.96,20,2.4),ring(0,-b+.01,0,r1,r1*.96,20,2.4),ring(0,-b,0,r1*.98,r1*.94,20,2.4)],'ka_steel')
        P.loft([ring(0,-b+.026,0,r1+.004,(r1+.004)*.97,20,2.4),ring(0,-b+.010,0,r1+.007,(r1+.007)*.97,20,2.4)],'ka_trim')
    P.loft(B(-.56,.02,.205,.95,.95),'ka_steel');P.loft([ring(0,-.455,.02,.196,.188,20,2.2),ring(0,-.470,.02,.207,.198,20,2.2)],'ka_trim')
    for s in(-1,1):P.loft([ring(s*.112,0,.020,.012,.070,12,2),ring(s*.128,0,.020,.010,.050,12,2)],'ka_trim')
    spike(P,'ka_trim',(0,.02,.120),(0,.075,.215),.022)
    for q in(-.07,0,.07):spike(P,'ka_trim',(q,-.56,.20),(q*1.5,-.60,.35),.022)
    OBJ['up'+sd]=P.ob()
    # hand: origin at the wrist, fingers along +y, back of the hand +z
    P=Part('hand'+sd)
    P.loft([ring(0,y,0,rx,rz,16,3) for y,rx,rz in((-.03,.046,.036),(.01,.060,.036),(.06,.080,.037),(.13,.090,.036),(.170,.086,.030))],'ka_dark')
    # flared cuff
    P.loft([ring(0,-.105,0,.098,.092,20,2.4),ring(0,-.098,0,.102,.096,20,2.4),ring(0,-.05,0,.084,.074,20,2.4),ring(0,.012,0,.074,.058,20,2.4),ring(0,.012,0,.066,.050,20,2.4),ring(0,-.05,0,.076,.066,20,2.4),ring(0,-.100,0,.092,.086,20,2.4)],'ka_steel',cap=False)
    P.loft([ring(0,-.109,0,.095,.089,20,2.4),ring(0,-.109,0,.101,.095,20,2.4),ring(0,-.094,0,.106,.100,20,2.4),ring(0,-.090,0,.100,.094,20,2.4)],'ka_trim',cap=False)
    for i,(a,b) in enumerate(((.012,.066),(.052,.106),(.092,.150))):plate(P,'ka_steel',a,b,-.078-.005*i,.078+.005*i,.030,.018,.010,over=.007)
    plate(P,'ka_trim',.142,.184,-.092,.092,.030,.020,.013,over=.008)
    for k in range(4):x=-.066+.044*k;spike(P,'ka_steel',(x,.166,.046),(x,.186,.088),.012)
    for s in(-1,1):P.loft([[(s*.084,y,-.018),(s*.095,y,-.010),(s*.095,y,.018),(s*.084,y,.026)] for y in(.03,.08,.15)],'ka_steel')
    OBJ['hand'+sd]=P.ob()
    for f in range(4):
        x=-.066+.044*f;kk=1-.11*abs(f-1.6)
        for j,(L,w) in enumerate(((.080,.0205),(.060,.0185),(.058,.0165))):
            L*=kk;P=Part('f%s%d%d'%(sd,f,j));w1=w*(.93 if j<2 else .5)
            P.loft([ring(0,y,-.003,r,r*.95,10,3) for y,r in((-.004,w*.86),(L*.5,w*.88),(L*(.94 if j<2 else .86),w1*.86))]+([ring(0,L,-.008,w1*.3,w1*.3,10,3)] if j==2 else []),'ka_dark')
            plate(P,'ka_steel',-.008,L*.98,-w*1.06,w*1.06,.004,w*.62,.009,over=.005,n=7,taper=.86 if j<2 else .45)
            if j==2:spike(P,'ka_trim',(0,L*.72,.006),(0,L*1.42,-.014),.0105)
            else:P.loft([ring(0,-.006,0,w*1.10,w*1.02,10,3),ring(0,.006,0,w*1.10,w*1.02,10,3)],'ka_trim')
            OBJ['f%s%d%d'%(sd,f,j)]=P.ob(bevel=.0012)
    for j,(L,w) in enumerate(((.078,.026),(.070,.022))):
        P=Part('t%s%d'%(sd,j));P.loft([ring(0,y,0,r,r*.95,10,3) for y,r in((-.006,w*.86),(L*.5,w*.9),(L*.95,w*(.8 if j==0 else .5)))],'ka_dark');plate(P,'ka_steel',-.008,L,-w*1.06,w*1.06,.006,w*.6,.010,over=.005,n=7,taper=.9 if j==0 else .5)
        if j==1:spike(P,'ka_trim',(0,L*.75,.006),(0,L*1.35,-.010),.011)
        OBJ['t%s%d'%(sd,j)]=P.ob(bevel=.0012)
arm('R',-1);arm('L',1)
# ---- his sword, lifted out of the game model
K=3.2/2.32;before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=REPO+'/glb/dark_knight.glb');new=[o for o in bpy.data.objects if o not in before];parts=[]
for o in new:
    if o.type!='MESH' or 'sword' not in o.vertex_groups:continue
    gi=o.vertex_groups['sword'].index;keep={v.index for v in o.data.vertices if any(g.group==gi and g.weight>.5 for g in v.groups)}
    P=Part('s');vm={};mw=o.matrix_world
    for f in o.data.polygons:
        if all(v in keep for v in f.vertices):
            n=o.name.lower();m='ka_glow' if 'glow' in n else 'ka_trim' if 'trim' in n else 'ka_dark' if ('leather' in n or 'dark' in n) else 'ka_steel'
            vs=[]
            for v in f.vertices:
                if v not in vm:
                    c=mw@o.data.vertices[v].co;z=(c.z-1.15);bl=z<-.16 and abs(c.x)<.06;w=1.55 if bl else 1.0 if z<-.08 else 1.12   # grip centre at the origin; a heavier blade for the close-ups
                    vm[v]=P.bm.verts.new((c.x*K*w,(c.y+.33)*K*(1.3 if bl else .85),z*K))
                vs.append(vm[v])
            try:F=P.bm.faces.new(vs)
            except ValueError:continue
            F.material_index=P.mi(m);F.smooth=True
    parts.append(P)
for o in new:bpy.data.objects.remove(o,do_unlink=True)
sw=[]
for P in parts:
    if len(P.bm.verts):sw.append(P.ob(bevel=0))
print('sword parts',len(sw));bpy.ops.object.select_all(action='DESELECT')
for o in sw:o.select_set(True)
bpy.context.view_layer.objects.active=sw[0]
if len(sw)>1:bpy.ops.object.join()
sword=bpy.context.view_layer.objects.active;sword.name='sword';OBJ['sword']=sword
tip=min((CI.to_3x3()@v.co).y for v in sword.data.vertices);TIP=-tip;print('grip to tip',TIP)
# ---------------------------------------------------------------- motion
V=lambda *a:Vector(a)
def ss(k):k=max(0,min(1,k));return k*k*(3-2*k)
EASE={'s':ss,'in':lambda k:k**2.6,'hit':lambda k:k**1.7,'out':lambda k:1-(1-k)**3,'l':lambda k:k}
def key(ks,t):
    if t<=ks[0][0]:return ks[0],ks[0],0
    for a,b in zip(ks,ks[1:]):
        if t<=b[0]:return a,b,EASE[b[-1]]((t-a[0])/(b[0]-a[0]))
    return ks[-1],ks[-1],0
def frame(d,e):   # sword local -y is the blade, x its width (edge to edge)
    y=-d.normalized();x=(e-y*e.dot(y)).normalized();z=x.cross(y);return Matrix((x,y,z)).transposed()
def pose_sword(ks,t):
    a,b,k=key(ks,t);G=a[1].lerp(b[1],k)
    bow=b[4] if a is not b else 0
    if bow:G=G+bow*math.sin(math.pi*k)
    qa=frame(a[2],a[3]).to_quaternion();qb=frame(b[2],b[3]).to_quaternion()
    if qa.dot(qb)<0:qb.negate()
    return G,qa.slerp(qb,k)
def hand_on(G,q,off,sd,roll):
    """a fist round the hilt: hand x lies along the hilt"""
    M=q.to_matrix();ax=M.col[1].normalized()        # towards the pommel
    s=1 if sd=='L' else -1
    x=(-ax if sd=='R' else ax)*1.0                  # thumbs towards the guard
    x=ax*(1 if sd=='R' else -1)
    z=(M.col[2]*math.cos(roll)+M.col[0]*math.sin(roll));z=(z-x*z.dot(x)).normalized();y=z.cross(x)
    R=Matrix((x,y,z)).transposed();return G+ax*off-R@V(0,.150,-.052),R
def fore(w,S,pole,Lu=.56,Lf=.54):
    d=S-w;L=min(d.length,(Lu+Lf)*.995);u=d.normalized();a=(Lf*Lf+L*L-Lu*Lu)/(2*Lf*L);p=(pole-u*pole.dot(u)).normalized();return (w+u*(Lf*a)+p*(Lf*math.sqrt(max(0,1-a*a)))-w).normalized()
def fore_rot(e,hz):   # -y towards the elbow, keel kept on the hand's back side
    y=-e;z=(hz-y*hz.dot(y)).normalized();x=y.cross(z);return Matrix((x,y,z)).transposed()
FIST=[(78,86,58)]*4
def set_m(o,R,p,F):
    M=Matrix.Translation(p)@R.to_4x4() if isinstance(R,Matrix) else Matrix.Translation(p)@R.to_matrix().to_4x4()
    B=C@M@CI;o.rotation_mode='QUATERNION';o.location=B.to_translation();q=B.to_quaternion();last=PQ.get(o.name)
    if last and last.dot(q)<0:q.negate()
    PQ[o.name]=q;o.rotation_quaternion=q;o.keyframe_insert('location',frame=F);o.keyframe_insert('rotation_quaternion',frame=F)
PQ={}
def fingers(sd,open4,thumb,F,spread=0):
    s=1 if sd=='L' else -1
    for f in range(4):
        o=open4[f];c=[math.radians(a*(1-o)+b*o) for a,b in zip(FIST[f],(14,10,8))]
        base=V(-.066+.044*f,.176,.004);par='hand'+sd
        for j in range(3):
            L=(.080,.060,.058)[j]*(1-.11*abs(f-1.6));R=Matrix.Rotation(-c[j],3,'X')
            if j==0:R=Matrix.Rotation(-math.radians(5)*(f-1.5)*(o+spread),3,'Z')@R
            set_m(OBJ['f%s%d%d'%(sd,f,j)],R,base,F);base=V(0,(.080,.060)[min(j,1)]*(1-.11*abs(f-1.6)),0)
    a=math.radians(62*(1-thumb)+18*thumb)
    R=Matrix.Rotation(-s*math.radians(52-10*thumb),3,'Z')@Matrix.Rotation(-math.radians(58*(1-thumb)+8*thumb),3,'X');set_m(OBJ['t%s0'%sd],R,V(s*.080,.052,-.012),F);set_m(OBJ['t%s1'%sd],Matrix.Rotation(-a,3,'X')@Matrix.Rotation(s*math.radians(38*(1-thumb)),3,'Z'),V(0,.078,0),F)
for sd in 'RL':
    H=OBJ['hand'+sd];OBJ['fore'+sd].parent=H;OBJ['up'+sd].parent=H
    for f in range(4):
        for j in range(3):OBJ['f%s%d%d'%(sd,f,j)].parent=H if j==0 else OBJ['f%s%d%d'%(sd,f,j-1)]
    OBJ['t%s0'%sd].parent=H;OBJ['t%s1'%sd].parent=OBJ['t%s0'%sd]
def arm_at(sd,p,R,S,pole,F):
    set_m(OBJ['hand'+sd],R,p,F);e=fore(p,S,pole);W=fore_rot(e,R.col[2]);set_m(OBJ['fore'+sd],R.transposed()@W,V(0,0,0),F);E=p+e*.54;u=(S-E).normalized();set_m(OBJ['up'+sd],R.transposed()@fore_rot(u,(-(e+u)-u*u.dot(-(e+u))) if (e-u).length>.12 else R.col[2]),R.transposed()@(E-p),F)   # e = wrist to elbow, u = elbow to shoulder, cop on the outside of the bend
AWAY=V(3.5,-6,6)
def swing(name,T,ks,SR,SL,jit,openR=lambda t:[0]*4,openL=lambda t:[0]*4,slide=lambda t:(0,0),thumb=lambda t:(0,0),roll=lambda t:(0,0)):
    start(name)
    for F in range(int(T*FPS)+1):
        t=F/FPS;G,q=pose_sword(ks,t);dG,da=jit(t);G=G+dG
        if da:q=Quaternion(q.to_matrix().col[0],da[0])@Quaternion(q.to_matrix().col[2],da[1])@q
        set_m(sword,q,G,F+1);sl=slide(t);rl=roll(t);sway=G*.22
        pR,RR=hand_on(G,q,-.075+sl[0],'R',.35+rl[0]);pL,RL=hand_on(G,q,.105+sl[1],'L',.35+rl[1])
        lift=lambda o:max(o)*.022
        oR=openR(t);oL=openL(t);pR=pR+RR.col[2]*lift(oR);pL=pL+RL.col[2]*lift(oL)
        arm_at('R',pR,RR,SR+sway,V(.7,-1,.25),F+1);arm_at('L',pL,RL,SL+sway,V(-.35,-1,.35),F+1);th=thumb(t);fingers('R',oR,th[0],F+1);fingers('L',oL,th[1],F+1)
    end(name,T)
ACTS=[]
def start(n):
    PQ.clear()
    for o in OBJ.values():o.animation_data_clear()
def end(n,T):
    for o in OBJ.values():
        ad=o.animation_data;a=ad.action;a.name=n+'_'+o.name;ACTS.append((n,o,a));a.use_fake_user=True
def ring_out(t0,amp,f,dk,t):
    if t<t0:return 0
    x=t-t0;return amp*math.exp(-x*dk)*math.sin(x*f)
# where each blow lands (index.html snaps these to the nearest point of the crack pattern)
P1,P2,P3=V(0,0,0),V(.34,-.20,0),V(.10,.10,0)
MARKS={'blow1':.86,'blow2':2.52,'blow3':.92,'wrench':(1.62,2.22),'free':3.02,'pull':(1.75,3.62),'burst':5.62}
def at(P,d,into=0):d=d.normalized();return P-d*(TIP-.10-into)
# --- 1: in from the right, off screen; edge first; it rebounds
d=V(-.60,-.26,-.86);d0=V(.75,.80,.25)
swing('blow1',2.1,[(0,V(2.35,1.35,2.25),V(.9,.75,.45),V(-.5,.8,-.2),0,'l'),(.42,V(2.15,1.45,2.15),V(.95,.70,.55),V(-.5,.8,-.2),0,'s'),(.86,at(P1,d),d,V(-.35,.90,0),V(.10,.30,.34),'hit'),(.96,at(P1,d)+V(.10,.06,.13),d+V(.05,.08,.03),V(-.35,.90,0),0,'out'),(1.34,at(P1,d)+V(.30,.02,.40),V(-.42,.10,-.92),V(-.35,.90,0),V(0,.05,0),'out'),(2.1,V(1.12,.02,1.60),V(-.40,.62,-.60),V(-.6,.6,.2),0,'s')],
 V(1.95,-.10,1.95),V(1.20,-.30,2.05),lambda t:(V(ring_out(.86,.012,95,9,t),ring_out(.86,.016,83,8,t),0),(ring_out(.86,.045,88,7,t),ring_out(.86,.03,74,7,t))))
# --- 2: the hands shift on the hilt, one after the other, then a harder blow
def op(t0,t1):
    def f(t):
        o=[]
        for i in range(4):
            a=t0+.05*i;b=t1+.07*i;o.append(ss((t-a)/.20)*(1-ss((t-b)/.17))*.75)
        return o
    return f
d=V(-.40,.30,-.98);H0=V(.62,-.10,1.42)
swing('blow2',3.6,[(0,H0,V(-.34,.80,-.46),V(-.6,.5,.3),0,'l'),(.75,H0+V(.01,-.02,.02),V(-.30,.82,-.44),V(-.6,.5,.3),0,'s'),(1.30,H0+V(-.01,.01,-.01),V(-.36,.80,-.42),V(-.6,.5,.3),0,'s'),(1.62,H0+V(.04,-.07,.06),V(-.26,.86,-.36),V(-.6,.5,.3),0,'s'),(2.12,V(1.75,-.62,2.25),V(.80,-.28,.70),V(.5,.8,0),V(.1,-.12,.1),'s'),(2.20,V(1.78,-.64,2.28),V(.82,-.30,.72),V(.5,.8,0),0,'s'),(2.52,at(P2,d),d,V(.55,.80,0),V(.20,-.10,.30),'hit'),(2.62,at(P2,d)+V(.13,-.05,.17),d+V(.07,-.06,.03),V(.55,.80,0),0,'out'),(3.0,at(P2,d)+V(.36,-.06,.50),V(-.30,.42,-.88),V(.5,.8,0),0,'out'),(3.6,V(1.2,-.15,1.9),V(-.2,.8,-.4),V(-.6,.5,.3),0,'s')],
 V(1.70,-.85,2.00),V(.75,-.95,2.10),lambda t:(V(ring_out(2.52,.017,95,8,t),ring_out(2.52,.022,83,7,t),0),(ring_out(2.52,.06,88,6,t),ring_out(2.52,.04,74,6,t))),
 openR=op(.22,.62),openL=op(.80,1.16),slide=lambda t:(-.030*ss((t-.36)/.24),.022*ss((t-.92)/.22)),thumb=lambda t:(ss((t-.22)/.2)*(1-ss((t-.80)/.2))*.8,ss((t-.80)/.2)*(1-ss((t-1.34)/.2))*.8),roll=lambda t:(.35*ss((t-.36)/.24)-.35*ss((t-1.42)/.2),-.30*ss((t-.92)/.22)+.30*ss((t-1.42)/.2)))
# --- 3: a stab with everything behind it. It sticks. Two wrenches, then it rips free
d=V(-.42,-.22,-1.0);S3=at(P3,d,.36);n=d.normalized()
def j3(t):
    a=ring_out(.92,.05,70,9,t);r=[0,0];g=V(0,0,0)
    for t0,A in((1.62,.10),(2.22,.15)):
        k=(t-t0)/.52
        if 0<k<1:e=math.sin(k*math.pi);r[0]+=A*e*math.sin(k*14);r[1]+=A*.8*e*math.sin(k*10+1);g=g-n*(.035*e*(1 if A<.12 else 1.8))
    k=(t-2.80)/.22
    if 0<k<1:r[0]+=.12*math.sin(k*9);g=g-n*.03*k
    return g+V(0,ring_out(.92,.010,80,9,t),0),(a+r[0],a*.6+r[1])
swing('blow3',4.0,[(0,V(1.45,1.05,2.75),V(-.10,.10,-.95),V(-.3,.9,0),0,'l'),(.55,V(1.62,1.10,2.95),V(-.12,.02,-.95),V(-.3,.9,0),0,'s'),(.92,S3,d,V(-.3,.9,0),0,'hit'),(3.02,S3+n*.0,d,V(-.3,.9,0),0,'l'),(3.20,S3-n*.70+V(.18,.10,.1),V(-.30,.10,-1),V(-.3,.9,0),0,'out'),(3.62,S3-n*1.25+V(.55,.25,.35),V(-.05,.65,-.7),V(-.3,.9,0),0,'out'),(4.0,V(2.7,1.0,3.2),V(.1,.9,-.3),V(-.3,.9,0),0,'s')],
 V(1.55,-.15,2.10),V(.80,-.30,2.20),j3)
# --- 4: both hands in the hole
start('tear')
def grip_R(s,tw=0,pit=0):   # right hand (s=1): fingers into the wall, palm against the broken edge
    y=V(.16*s,.02,-1);z=V(-1*s,.10+tw,-.10+pit)
    y.normalize();z=(z-y*z.dot(y)).normalized();x=y.cross(z);return Matrix((x,y,z)).transposed()
def rest_R(s):
    y=V(-.15*s,.75,-.75).normalized();z=V(-.55*s,.45,.55);z=(z-y*z.dot(y)).normalized();return Matrix((y.cross(z),y,z)).transposed()
# (time, x, y, z, twist, open, ease): mirrored, with the left a beat behind and lower
HK=[(0,.95,-1.05,1.15,0,.9,'l'),(.55,.62,-.45,.62,0,1,'s'),(.98,.36,.02,.235,0,.85,'s'),(1.16,.40,.02,.200,0,.12,'s'),(1.62,.43,.01,.225,.18,0,'s'),(1.75,.60,.02,.34,.30,0,'in'),(2.02,.98,-.18,.78,.50,.1,'out'),(2.36,.86,-.20,.62,.2,.9,'s'),(2.76,.66,.05,.235,0,.85,'s'),(2.94,.70,.05,.200,0,.10,'s'),(3.46,.74,.04,.235,.20,0,'s'),(3.62,.95,.02,.38,.34,0,'in'),(3.92,1.36,-.22,.86,.55,.1,'out'),(4.24,1.20,-.15,.62,.2,.9,'s'),(4.58,.96,.10,.235,0,.85,'s'),(4.74,1.00,.10,.200,0,.08,'s'),(5.40,1.04,.08,.250,.24,0,'s'),(5.62,1.34,.06,.48,.40,0,'in'),(6.2,1.9,-.2,1.2,.6,.2,'out')]
def hk(t):
    a,b,k=key(HK,t);return [p+(q-p)*k for p,q in zip(a[1:6],b[1:6])]
for F in range(int(6.2*FPS)+1):
    t=F/FPS;set_m(sword,Matrix.Identity(3),AWAY,F+1)
    for sd,s,dl,oy in(('R',1,0,.03),('L',-1,.07,-.07)):
        tt=t if any(abs(t-m)<.30 for m in(1.75,3.62,5.62)) else t-dl
        x,y,z,tw,o=hk(tt);st=0
        for a,b in((1.2,1.75),(3.0,3.62),(4.8,5.62)):
            if a<t<b:st=(t-a)/(b-a)
        sh=V(math.sin(t*97+s)*.006,math.sin(t*83+2*s)*.007,math.sin(t*71)*.004)*st*st
        # the piece in his left hand comes away lower than the right
        p=V(s*x+.10,y+oy+.08,z)+sh;g=min(1,max(0,(t-.45)/.4));R=grip_R(s,tw,0)
        if g<1:
            q=rest_R(s).to_quaternion();q2=R.to_quaternion()
            if q.dot(q2)<0:q2.negate()
            R=q.slerp(q2,ss(g)).to_matrix()
        S=V(s*(.62+.30*x),-1.02,1.10+.25*z);arm_at(sd,p,R,S,V(s*1.0,-.25,.35),F+1)
        cl=[max(0,o-.06*f) if o>.5 else o for f in range(4)];FIST_=FIST[0];fingers(sd,[.18+.82*c for c in cl],.55+.45*o,F+1,spread=.6)
end('tear',6.2)
for o in OBJ.values():
    ad=o.animation_data;ad.action=None
    for n,ob,a in ACTS:
        if ob is o:
            tr=ad.nla_tracks.new();tr.name=n;st=tr.strips.new(n,1,a)
bpy.context.scene.render.fps=FPS
bpy.ops.export_scene.gltf(filepath=REPO+'/glb/knight_arms.glb',export_format='GLB',export_animation_mode='NLA_TRACKS',export_optimize_animation_size=True,export_optimize_animation_keep_anim_object=True,export_yup=True,export_apply=True,export_force_sampling=True)
print('marks',MARKS,'TIP',TIP)
