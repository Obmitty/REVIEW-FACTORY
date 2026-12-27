"""Blender (bpy). Makes glb/minekit.glb: everything made or broken in the mine of Mission 3.   python3 tools/mine_kit.py [preview.jpg]
Mesh names <part>__<material>; index.html (MKIT) welds them into the rooms and gives them the surfaces of tex/mine_c.jpg. Vertex colours = baked shade (Cycles, AO).
Coordinates are the game's: x left, y up, z forward, metres, origin on the floor (lamp, stal, bucket: at the hook or root). Wood grain: the long side of the piece.
rock0-5 boulders of radius 1 · stal0-2 · beam 1 m of .30 x .30 along y · strap · lamp · crate barrel pick shovel rope bucket sacks · cart (l = 1.5) wheel · leverb levera · cagep cagef · bigp · pipe · anvil hearth bellows · rail 1 m along z · helmet · post (lamp post)"""
import bpy,bmesh,math,sys,os,random
from mathutils import Vector as Q,Matrix,noise
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;pi=math.pi;sin,cos=math.sin,math.cos
COL=dict(rock=(.5,.45,.42),timber=(.42,.28,.16),iron=(.25,.25,.27),brass=(.7,.5,.2),rope=(.6,.48,.3),glow=(1,.8,.4),cloth=(.5,.42,.3),dark=(.03,.02,.02));MAT={}
for q in 'xyz':COL['timber'+q]=COL['timber']                              # timberx, y, z: which way the grain of that piece runs
for n,c in COL.items():
    a=bpy.data.materials.new(n);a.use_nodes=True;a.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);a.diffuse_color=(*c,1);MAT[n]=a
OBS={};PART='';random.seed(4);P=lambda v:(v[0],-v[2],v[1])
def put(bm,m,smooth=.6):
    if m=='timber':m='timbery'
    me=bpy.data.meshes.new('m')
    for v in bm.verts:v.co=P(v.co)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(me);bm.free();me.materials.append(MAT[m]);o=bpy.data.objects.new('m',me);sc.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    me.set_sharp_from_angle(angle=smooth);OBS.setdefault((PART,m),[]).append(o);return o
def T(at,r=(0,0,0),s=(1,1,1)):return Matrix.Translation(at)@Matrix.Rotation(r[2],4,'Z')@Matrix.Rotation(r[1],4,'Y')@Matrix.Rotation(r[0],4,'X')@Matrix.Diagonal((*s,1))
def box(m,at,s,r=(0,0,0),bev=.012,w=0,cut=.3):
    """a bevelled block; w = how crooked a hand left it"""
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=Q((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    b=min(bev,min(s)*.3);bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=2 if b>.015 else 1,affect='EDGES',profile=.6)
    for ax in range(3):
        n=int(s[ax]/cut)
        for k in range(1,n):
            c=Q((0,0,0));c[ax]=-s[ax]/2+s[ax]*k/n;d=Q((0,0,0));d[ax]=1;bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=c,plane_no=d)
    if w:
        k=random.random()*50
        for v in bm.verts:p=Q((v.co.x*2.2+k,v.co.y*2.2,v.co.z*2.2));v.co+=noise.noise_vector(p)*w+noise.noise_vector(p*4)*w*.35
    if m=='timber':d=Q((0,0,0));d[max(range(3),key=lambda i:s[i])]=1;d=T((0,0,0),r).to_3x3()@d;m+='xyz'[max(range(3),key=lambda i:abs(d[i]))]
    bmesh.ops.transform(bm,matrix=T(at,r),verts=bm.verts);return put(bm,m)
def lathe(m,pts,at=(0,0,0),r=(0,0,0),n=18,cap=1):
    bm=bmesh.new();R=[[bm.verts.new((q*sin(i/n*2*pi),y,q*cos(i/n*2*pi))) for i in range(n)] for q,y in pts]
    for a,b in zip(R,R[1:]):
        for i in range(n):bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    if cap:bm.faces.new(R[0]);bm.faces.new(R[-1])
    bmesh.ops.transform(bm,matrix=T(at,r),verts=bm.verts);return put(bm,m)
def cyl(m,at,rd,h,r=(0,0,0),n=12):return lathe(m,[(rd*.9,0),(rd,.08*rd),(rd,h-.08*rd),(rd*.9,h)],at,r,n)
def tube(m,pts,rd,n=7,sub=5,cyc=False):
    p=[Q(q) for q in pts];C=[];N=len(p)
    for i in range(N if cyc else N-1):
        a,b,c,d=p[(i-1)%N] if cyc or i else p[0],p[i],p[(i+1)%N],p[(i+2)%N] if cyc or i+2<N else p[-1]
        for k in range(sub):t=k/sub;C.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not cyc:C.append(p[-1])
    bm=bmesh.new();R=[];L=len(C)
    for i,c in enumerate(C):
        t=(C[(i+1)%L if cyc else min(L-1,i+1)]-C[(i-1)%L if cyc else max(0,i-1)]).normalized();s=t.cross(Q((0,1,0)) if abs(t.y)<.9 else Q((1,0,0))).normalized();u=s.cross(t);R.append([bm.verts.new(c+s*cos(j/n*2*pi)*rd+u*sin(j/n*2*pi)*rd) for j in range(n)])
    for i in range(L if cyc else L-1):
        for j in range(n):a,b=R[i],R[(i+1)%L];bm.faces.new((a[j],a[(j+1)%n],b[(j+1)%n],b[j]))
    if not cyc:bm.faces.new(R[0]);bm.faces.new(R[-1])
    return put(bm,m)
bolt=lambda at,ax=(0,0,0),rd=.022:lathe('iron',[(rd,0),(rd,.5*rd),(rd*.55,rd*.95)],at,ax,7)
# ------------------------------------------------------------------ stone
def rock(k,sy=1,tris=460,sp=1):
    random.seed(90+k);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1);F=[]
    for i in range(16):v=Q((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized();F.append((v,.58+.28*random.random()))
    for v in bm.verts:
        p=v.co.copy();n=p.copy();p*=1+.18*noise.noise(n*1.4+Q((k*7,0,0)))
        for f,d in F:
            q=p.dot(f)-d
            if q>0:p-=f*q*.96
        l=p.y*5.5+k+.9*noise.noise(n*2);e=l-math.floor(l);p*=1+.035*(e if e<.85 else (1-e)*5.6)*(k%2)                      # layers
        c=noise.voronoi(n*3.2+Q((k,0,0)),distance_metric='DISTANCE')[0];p*=1-.07*max(0,1-(c[1]-c[0])/.10)+.03*noise.noise(n*7);v.co=Q((p.x*1.18,p.y*1.18*sy,p.z*1.18))
    o=put(bm,'rock',.75);d=o.modifiers.new('d','DECIMATE');d.ratio=tris/5120;return o
for k in range(6):PART='rock%d'%k;rock(k)
def spike(at,h,r,k):
    bm=bmesh.new();n=7;R=[];L=7
    for i in range(L+1):
        t=i/L;q=r*(1-t)**1.15*(1+.16*sin(t*19+k))+.006;R.append([bm.verts.new((at[0]+q*(1+.18*sin(3*a+k))*sin(a)+.05*h*sin(t*3+k),at[1]-h*t,at[2]+q*(1+.15*cos(2*a+k))*cos(a))) for a in [j/n*2*pi for j in range(n)]])
    for a,b in zip(R,R[1:]):
        for j in range(n):bm.faces.new((a[j],a[(j+1)%n],b[(j+1)%n],b[j]))
    bm.faces.new(R[-1]);put(bm,'rock',1.2)
for k in range(3):
    PART='stal%d'%k;random.seed(k+3)
    for i in range(6):a=i*2.4;d=.42*math.sqrt(i/6);spike((d*sin(a),.12,d*cos(a)),(1.2-.13*i)*(.7+.6*random.random()),.26-.022*i,k*3+i)
# ------------------------------------------------------------------ pit timber
PART='beam';box('timber',(0,.5,0),(.30,1.0,.30),bev=.045,w=.012,cut=.2)
PART='strap'
for s in (1,-1):box('iron',(0,0,s*.185),(.10,.62,.018),bev=.006);[bolt((0,y,s*.194),(s*pi/2,0,0),.026) for y in (-.24,-.08,.10,.25)]
box('iron',(0,.30,0),(.10,.02,.38),bev=.006)
PART='rail'
for x,y,w,h in ((0,.005,.12,.018),(0,.055,.022,.09),(0,.108,.062,.034)):box('iron',(x,y,0),(w,h,1.0),bev=.006,cut=.5)
for z in (-.36,.12):box('iron',(.055,.018,z),(.05,.03,.07));box('iron',(-.055,.018,z+.2),(.05,.03,.07))
# ------------------------------------------------------------------ light: hangs from its ring at the origin
PART='lamp';tube('iron',[(0,0,0),(.03,-.03,0),(0,-.06,0),(-.03,-.03,0)],.007,6,4,True);tube('iron',[(-.085,-.20,0),(-.08,-.10,0),(0,-.055,0),(.08,-.10,0),(.085,-.20,0)],.007)
lathe('brass',[(.012,-.075),(.05,-.095),(.055,-.12),(.095,-.155),(.10,-.175),(.06,-.18)]);lathe('glow',[(.055,-.18),(.068,-.22),(.068,-.30),(.055,-.335)],n=14);lathe('iron',[(.06,-.335),(.10,-.34),(.105,-.36),(.105,-.41),(.085,-.43),(.02,-.435)])
for i in range(5):a=i/5*2*pi+.3;tube('iron',[(.088*sin(a),-.17,.088*cos(a)),(.092*sin(a),-.26,.092*cos(a)),(.09*sin(a),-.35,.09*cos(a))],.005,5,3)
tube('iron',[(.09*sin(a),-.26,.09*cos(a)) for a in [i/10*2*pi for i in range(10)]],.005,5,2,True)
# ------------------------------------------------------------------ what lies about
PART='crate';w=.36
for i in range(4):
    x=-.27+i*.18
    for s in (1,-1):box('timber',(x,.36,s*w),(.172,.64,.03),w=.004);box('timber',(s*w,.36,x),(.03,.64,.172),w=.004)
    box('timber',(x,.70,0),(.172,.028,.74),w=.004)
for s in (1,-1):
    for q in (1,-1):box('timber',(s*.37,.36,q*.37),(.06,.72,.06),w=.004)
    for y in (.09,.62):box('timber',(0,y,s*.385),(.74,.08,.03),w=.003);box('timber',(s*.385,y,0),(.03,.08,.74),w=.003);[bolt((x,y,s*.40),(s*pi/2,0,0),.014) for x in (-.27,.27)]
    box('timber',(0,.355,s*.385),(.07,.72,.026),(0,0,s*.85))
PART='barrel';n=14
for i in range(n):
    a=i/n*2*pi;bm=bmesh.new();R=[]
    for j in range(7):
        t=j/6;q=.255+.065*(1-(2*t-1)**2);y=.02+.86*t;hw=q*math.tan(pi/n)*.985;R.append([bm.verts.new((x*cos(a)+z*sin(a),y,-x*sin(a)+z*cos(a))) for x,z in ((-hw,q-.03),(hw,q-.03),(hw*.98,q+.006*(i%3)),(-hw*.98,q+.006*(i%3)))])
    for A,B in zip(R,R[1:]):
        for k in range(4):bm.faces.new((A[k],A[(k+1)%4],B[(k+1)%4],B[k]))
    bm.faces.new(R[0]);bm.faces.new(R[-1]);put(bm,'timber')
lathe('timber',[(.24,.80),(.24,.83)]);[lathe('iron',[(r-.004,y-.028),(r+.010,y-.026),(r+.012,y+.026),(r-.004,y+.028)],n=24,cap=0) for y,r in ((.10,.272),(.27,.305),(.63,.305),(.80,.272))]
PART='pick';tube('timber',[(0,.03,0),(.012,.35,0),(0,.70,0),(0,.92,0)],.021,8);box('iron',(0,.86,0),(.075,.085,.07),bev=.01);bm=bmesh.new();R=[]
for i in range(15):
    t=i/7-1;s=1-.88*abs(t)**1.6;x=t*.40;y=.86-.13*t*t;R.append([bm.verts.new((x+dx,y+dy*s*.032,dz*s*.028)) for dx,dy,dz in ((0,1,1),(0,1,-1),(0,-1,-1),(0,-1,1))])
for A,B in zip(R,R[1:]):
    for k in range(4):bm.faces.new((A[k],A[(k+1)%4],B[(k+1)%4],B[k]))
bm.faces.new(R[0]);bm.faces.new(R[-1]);put(bm,'iron',.8)
PART='shovel';tube('timber',[(0,.34,0),(.01,.7,.01),(0,1.12,0)],.018,8);tube('timber',[(-.07,1.13,0),(.07,1.13,0)],.018,8);cyl('iron',(0,.24,0),.025,.16);bm=bmesh.new();G=[]
for i in range(7):
    t=i/6;hw=.115*(1 if t<.55 else math.sqrt(max(0,1-((t-.55)/.46)**2)));G.append([bm.verts.new((hw*(j/3-1),.28-.30*t,.025*((j/3-1)**2)*1.2-.01+.035*t*t)) for j in range(7)])
for A,B in zip(G,G[1:]):
    for j in range(6):bm.faces.new((A[j],A[j+1],B[j+1],B[j]))
bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.008);put(bm,'iron')
PART='rope'
for i in range(5):tube('rope',[((.21-.014*(i%2)+.006*sin(a*3+i))*sin(a),.022+i*.036+.008*sin(a*2+i),(.21-.014*(i%2))*cos(a)) for a in [j/12*2*pi for j in range(12)]],.021,7,2,True)
tube('rope',[(.20,.17,.03),(.27,.06,.10),(.36,.02,.04),(.45,.02,.12)],.020,7,4)
PART='sacks'
for at,s,r in (((-.20,.17,0),(.26,.17,.36),.2),((.24,.16,.05),(.24,.16,.34),-.3),((.02,.45,.02),(.25,.15,.35),1.2)):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    for v in bm.verts:n=v.co.copy();e=lambda a:math.copysign(abs(a)**.62,a);v.co=Q((e(n.x)*s[0],e(n.y)*s[1]*(1-.25*n.x*n.x),e(n.z)*s[2]))*(1+.10*noise.noise(n*2.3+Q(at)*5));v.co.y=max(v.co.y,-s[1]*.95)
    bmesh.ops.transform(bm,matrix=T(at,(0,r,0)),verts=bm.verts);put(bm,'cloth',1.4)
PART='bucket';lathe('timber',[(.02,.03),(.165,.03),(.17,0),(.20,.30),(.18,.30),(.155,.05),(.02,.05)],n=16,cap=0);[lathe('iron',[(r,y-.016),(r+.008,y),(r,y+.016)],n=20,cap=0) for y,r in ((.06,.176),(.24,.196))];tube('iron',[(-.195,.27,0),(-.14,.42,0),(0,.49,0),(.14,.42,0),(.195,.27,0)],.008)
PART='helmet';lathe('iron',[(.17,0),(.165,.012),(.118,.02),(.115,.07),(.085,.12),(.03,.145),(.004,.148)],n=20,cap=0);lathe('brass',[(.004,.03),(.035,.028),(.035,0)],(0,.075,.10),(pi/2,0,0));
# ------------------------------------------------------------------ tub on rails
PART='cart';l=1.5
for z in (-.52,-.17,.17,.52):box('timber',(0,.335,z),(.90,.09,.13),w=.004)
for s in (1,-1):box('timber',(s*.40,.40,0),(.12,.11,l),w=.004);box('iron',(s*.40,.40,l/2+.02),(.16,.15,.05));box('iron',(s*.40,.40,-l/2-.02),(.16,.15,.05))
box('timber',(0,.485,0),(.96,.05,l-.06),w=.003)
for j in range(4):
    y=.575+j*.137;k=.47+.045*j/3
    for s in (1,-1):box('timber',(s*(k+.015),y,0),(.045,.130,l-.02+.06*j/3),(0,0,-s*.10),w=.005);box('timber',(0,y,s*(l/2-.02+.03*j/3)),(k*2-.02,.130,.045),(s*.08,0,0),w=.005)
for s in (1,-1):
    for q in (1,-1):box('iron',(s*.505,.79,q*(l/2-.02)),(.07,.62,.07),(q*.08,0,-s*.10),bev=.012);[bolt((s*.555,.56+.15*i,q*(l/2-.10)),(0,0,-s*pi/2),.018) for i in range(4)]
    box('iron',(s*.545,1.10,0),(.075,.045,l+.12));box('iron',(0,1.10,s*(l/2+.035)),(1.15,.045,.075));box('iron',(s*.535,.80,0),(.022,.56,.09),(0,0,-s*.10));[bolt((s*(.545+.0),.62+.18*i,0),(0,0,-s*pi/2),.018) for i in range(3)]
    tube('iron',[(-.10,.42,s*(l/2+.03)),(-.09,.40,s*(l/2+.13)),(0,.39,s*(l/2+.17)),(.09,.40,s*(l/2+.13)),(.10,.42,s*(l/2+.03))],.016)
PART='wheel';lathe('iron',[(.05,-.055),(.10,-.05),(.11,-.03),(.17,-.03),(.20,-.045),(.235,-.045),(.235,-.03),(.212,-.02),(.208,.045),(.175,.045),(.165,.01),(.09,.01),(.075,.05),(.03,.055)],(0,0,0),(0,0,-pi/2),22)
for i in range(6):a=i/6*2*pi;box('iron',(.012,.125*sin(a),.125*cos(a)),(.04,.03,.10),(-a,0,0),bev=.008)
# ------------------------------------------------------------------ lever of the points
PART='leverb';box('timber',(0,.05,0),(.74,.10,.20),w=.006);box('timber',(0,.05,.26),(.74,.10,.16),w=.006);box('iron',(0,.115,.08),(.46,.03,.36))
for s in (1,-1):box('iron',(0,.28,.08+s*.085),(.34,.32,.035),bev=.02);[bolt((x,.22+.10*abs(x)*2,.08+s*.103),(s*pi/2,0,0),.02) for x in (-.11,.11)]
cyl('iron',(0,.40,-.06),.035,.28,(pi/2,0,0));[bolt((x,.13,z),(0,0,0),.028) for x in (-.19,.19) for z in (-.05,.21)]
PART='levera';lathe('iron',[(.052,-.05),(.055,0),(.038,.10),(.030,.70),(.034,.74)],n=10);lathe('timber',[(.034,.72),(.046,.76),(.040,.86),(.050,.98),(.044,1.03),(.012,1.045)],n=12);lathe('brass',[(.050,.70),(.053,.715),(.050,.735)],n=12,cap=0);tube('iron',[(.05,.90,0),(.10,.82,0),(.075,.70,0),(.04,.60,0)],.010,6)
# ------------------------------------------------------------------ the cage that goes up, and its head frame
PART='cagep'
for i in range(9):box('timber',(-1.02+i*.255,.06,0),(.245,.09,2.3),w=.005)
for s in (1,-1):
    box('iron',(0,.045,s*1.13),(2.36,.13,.07));box('iron',(s*1.15,.045,0),(.07,.13,2.3));box('iron',(0,2.36,s*1.10),(2.36,.10,.08));box('iron',(s*1.13,2.36,0),(.08,.10,2.28))
    for q in (1,-1):box('iron',(s*1.12,1.2,q*1.10),(.085,2.35,.085),bev=.014);box('iron',(s*1.05,2.22,q*1.02),(.05,.42,.05),(q*.7,0,s*.7))
    for y in (.55,1.10):box('iron',(s*1.12,y,0),(.05,.06,2.2))
    for i in range(6):box('iron',(s*1.12,.58,-.90+i*.36),(.025,1.05,.025),bev=.005)
for q in (1,-1):tube('iron',[(q*1.05,2.40,q*1.03),(0,3.05,0),(-q*1.05,2.40,-q*1.03)],.030,7,3)
for y in (.55,1.1):box('iron',(0,y,-1.10),(2.2,.06,.05))
lathe('iron',[(.05,2.98),(.10,3.0),(.10,3.12),(.05,3.15)]);tube('rope',[(0,3.05,0),(0,9,0),(0,18,0)],.035,8,2)
PART='cagef'
for s in (1,-1):
    for q in (1,-1):box('timber',(s*1.46,2.6,q*1.46),(.26,5.2,.26),bev=.03,w=.012);box('timber',(s*1.46,4.55,q*1.05),(.15,1.05,.15),(q*.75,0,0),bev=.02,w=.008);box('iron',(s*1.46,5.02,q*1.46),(.29,.34,.29),bev=.012);box('timber',(s*1.46,.10,q*1.46),(.40,.20,.40),bev=.03,w=.01)
    box('timber',(0,5.22,s*1.46),(3.4,.28,.28),bev=.03,w=.012);box('timber',(s*1.46,5.46,0),(.28,.26,3.4),bev=.03,w=.012)
# ------------------------------------------------------------------ the big lift of the Tapping Dark: a floor of planks with rails
PART='bigp'
for i in range(12):box('timber',(-1.54+i*.28,.03,0),(.27,.10,3.38),w=.006)
for s in (1,-1):
    box('iron',(0,0,s*1.70),(3.46,.16,.08));box('iron',(s*1.70,0,0),(.08,.16,3.4));box('iron',(s*1.62,2.75,0),(.10,.12,3.34));box('iron',(s*1.62,1.05,0),(.05,.07,3.2));box('timber',(s*1.62,.62,0),(.05,.16,3.2),w=.006)
    for q in (1,-1):box('iron',(s*1.62,1.4,q*1.62),(.10,2.75,.10),bev=.014);box('iron',(s*1.62,2.45,q*1.38),(.05,.62,.05),(q*.8,0,0))
box('iron',(0,2.80,0),(3.34,.12,.12));lathe('iron',[(.08,2.84),(.12,2.88),(.12,3.02),(.05,3.06)]);tube('rope',[(0,2.9,0),(0,7,0),(0,14,0)],.045,8,2)
# ------------------------------------------------------------------ pipe with a wheel and a gauge, 5 m
PART='pipe';lathe('iron',[(.13,0),(.13,5.0)],n=16)
for y in (.10,1.02,2.45,3.9,4.9):lathe('iron',[(.13,y-.05),(.20,y-.045),(.20,y-.006),(.19,y),(.20,y+.006),(.20,y+.045),(.13,y+.05)],n=18,cap=0);[bolt((.17*sin(a),y+.045,.17*cos(a)),(0,0,0),.018) for a in [i/7*2*pi for i in range(7)]]
lathe('iron',[(.10,-.60),(.10,.60)],(0,1.5,0),(0,0,pi/2),14);[lathe('iron',[(.10,-.03),(.15,-.03),(.15,.03),(.10,.03)],(x,1.5,0),(0,0,pi/2),14,0) for x in (-.56,-.24,.24,.56)]
cyl('iron',(0,1.5,.08),.06,.20,(pi/2,0,0));tube('brass',[(.17*sin(a),1.5+.17*cos(a),.30) for a in [i/12*2*pi for i in range(12)]],.018,8,2,True)
for i in range(5):a=i/5*2*pi;tube('brass',[(0,1.5,.29),(.17*sin(a),1.5+.17*cos(a),.30)],.012,6,1)
lathe('brass',[(.03,0),(.105,.01),(.11,.05),(.095,.06)],(0,2.02,.14),(pi/2,0,0),18);lathe('dark',[(.09,.055),(.09,.056)],(0,2.02,.14),(pi/2,0,0),18);cyl('brass',(0,2.02,.02),.025,.13,(pi/2,0,0))
# ------------------------------------------------------------------ whoever worked here
PART='anvil';lathe('timber',[(.36,0),(.33,.05),(.31,.50),(.30,.52)],n=18);lathe('iron',[(.322,.38),(.335,.40),(.330,.45),(.315,.46)],n=20,cap=0);box('iron',(0,.58,0),(.34,.12,.42),bev=.03);box('iron',(0,.70,0),(.18,.16,.24),bev=.04);box('iron',(0,.85,.03),(.24,.17,.56),bev=.025);lathe('iron',[(.105,0),(.095,.10),(.06,.24),(.015,.34)],(0,.87,.30),(pi/2,0,0),14)
tube('timber',[(.10,.955,-.20),(.30,.965,-.02),(.42,.97,.08)],.017,7,3);box('iron',(.05,.985,-.25),(.09,.08,.17),(0,.85,0),bev=.012)
PART='hearth'
def bricks(x0,x1,y0,y1,z,axis,t=.24):
    r=0;y=y0
    while y<y1-.02:
        x=x0-(r%2)*.16
        while x<x1-.02:
            a=max(x0,x);b=min(x1,x+.31)
            if b-a>.05:c=(a+b)/2;box('rock',((c,y+.075,z) if axis=='x' else (z,y+.075,c)),((b-a-.012,.138,t) if axis=='x' else (t,.138,b-a-.012)),(0,random.uniform(-.02,.02),0),bev=.012,w=.006,cut=.9)
            x+=.31
        y+=.15;r+=1
bricks(-1.2,1.2,0,.75,.60,'x');bricks(-1.2,1.2,0,.75,-.60,'x');bricks(-.6,.6,0,.75,1.1,'z');bricks(-.6,.6,0,.75,-1.1,'z');bricks(-1.2,1.2,.75,2.4,-.62,'x');box('dark',(0,.60,0),(2.0,.16,1.1));[box('iron',(s*1.12,1.35,.55),(.09,1.25,.09)) for s in (1,-1)]
bm=bmesh.new();a=[bm.verts.new(q) for q in ((-1.3,1.95,-.75),(1.3,1.95,-.75),(1.3,1.95,.72),(-1.3,1.95,.72))];b=[bm.verts.new(q) for q in ((-.42,3.3,-.70),(.42,3.3,-.70),(.42,3.3,-.05),(-.42,3.3,-.05))]
for i in range(4):bm.faces.new((a[i],a[(i+1)%4],b[(i+1)%4],b[i]))
bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.05);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True);put(bm,'iron');box('iron',(0,1.95,.73),(2.68,.12,.06));box('iron',(0,4.6,-.38),(.84,2.7,.64),bev=.02)
random.seed(5)
for i in range(26):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.075+.05*random.random());bmesh.ops.transform(bm,matrix=T((random.uniform(-.85,.85),.72+.05*random.random(),random.uniform(-.38,.38)),(i,i*2,0),(1.3,.8,1)),verts=bm.verts);put(bm,'glow' if i%3 else 'dark',.3)
PART='bellows';[box('timber',(0,y,0),(.72,.05,1.05),(r,0,0),w=.004) for y,r in ((.55,0),(1.02,-.16))];[lathe('cloth',[(q,y) for q,y in ((.33,.57+.075*i),(.37,.60+.075*i),(.33,.64+.075*i))],(0,0,.0),(0,0,0),20,0) for i in range(6)];[box('timber',(s*.42,.45,z),(.09,.9,.09),w=.005) for s in (1,-1) for z in (-.42,.42)];cyl('iron',(0,.66,.5),.055,.45,(pi/2,0,0))
PART='plank'
for i in range(4):box('timber',(random.uniform(-.1,.1),.03+.055*(i//2),-.13+.26*(i%2)),(2.4,.05,.23),(0,random.uniform(-.06,.06),0),w=.006)
# ------------------------------------------------------------------ join, bake the shade into the vertices, export
bpy.context.view_layer.update();E=[]
for (p,m),L in OBS.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:
        bpy.context.view_layer.objects.active=o;o.select_set(True)
        for md in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1:bpy.ops.object.join()
    o=L[0];o.name=o.data.name=p+'__'+m
    if m=='rock' and p.startswith('rock'):
        for f in o.data.polygons:f.use_smooth=True
        o.data.set_sharp_from_angle(angle=.62)
    a=o.data.color_attributes.new('Col','BYTE_COLOR','CORNER');o.data.color_attributes.active_color=a;E.append(o)
sc.render.engine='CYCLES';sc.cycles.samples=40;w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.55
for o in E:
    for q in E:q.hide_render=q.name.split('__')[0]!=o.name.split('__')[0]
    if o.name.endswith('glow'):
        for d in o.data.color_attributes['Col'].data:d.color=(1,1,1,1)
        continue
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
for q in E:q.hide_render=False
bpy.ops.object.select_all(action='SELECT');F=ROOT+'/glb/minekit.glb';bpy.ops.export_scene.gltf(filepath=F,export_format='GLB',export_yup=True,use_selection=True,export_texcoords=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
print('minekit',os.path.getsize(F)//1024,'KB',' '.join('%s:%d'%(o.name,sum(len(p.vertices)-2 for p in o.data.polygons)) for o in E))
if len(sys.argv)>1:
    names=[];[names.append(o.name.split('__')[0]) for o in E if o.name.split('__')[0] not in names];x=0;z=0
    for i,n in enumerate(names):
        c=(i%9,i//9)
        for o in E:
            if o.name.split('__')[0]==n:
                b=2.2/max(2.2,1);big=n in('cagep','cagef','bigp','pipe','hearth');k=.36 if big else (1.2 if n in('lamp','helmet','bucket','rope','pick','shovel') else .8);o.location=P((c[0]*2.1-8.4,-c[1]*2.3+(1.0 if n[:4] in('stal','lamp') else 0),0));o.scale=(k,)*3;o.rotation_euler=(0,0,.5)
    for n,m in MAT.items():
        nt=m.node_tree;c=nt.nodes.new('ShaderNodeVertexColor');c.layer_name='Col';x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[6].default_value=(*COL[n],1);nt.links.new(c.outputs[0],x.inputs[7]);nt.links.new(x.outputs[2],nt.nodes['Principled BSDF'].inputs['Base Color'])
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.location=P((0,-2.5,26));cam.rotation_euler=(Q(P((0,-4.1,0)))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=46;l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=3.5;l.rotation_euler=(.7,.3,.5);sc.collection.objects.link(l);w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1)
    sc.cycles.samples=16;sc.cycles.use_denoising=False;sc.render.resolution_x=1700;sc.render.resolution_y=1000;sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='JPEG';sc.render.filepath=sys.argv[1];bpy.ops.render.render(write_still=True)
