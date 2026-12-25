"""Blender (bpy). Makes glb/m2kit.glb, the made things of Mission 2.   python3 tools/m2_kit.py [preview.jpg]
Every mesh is called <part>__<material>; index.html (KIT) groups them by part. Coordinates here are the game's own: x left, y up, z forward (P() turns them for Blender).
mask      sized to Corin's head (head space): sea-glass snout, brass rim, leather straps, a breath-pod each side; nothing above the nose, so his eyes stay clear. mcrack = the cracks the Bellwether puts in it.
pod       breath-pod on its stalk      wheel / wpost  sluice wheel (turns about z) and its post
sring / blade / lever   shutter: ring, one louvre (turns about x), handle
bell / byoke  small bell with a claw-shaped counterweight, one rigid piece turning about x at the origin; the yoke stands still
bucket    iron-bound bucket, handle at the origin"""
import bpy,math,sys,os,random
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;tau=math.tau;sin,cos,pi=math.sin,math.cos,math.pi
COL=dict(brass=(.46,.29,.10),bronze=(.36,.24,.10),verdigris=(.13,.30,.24),leather=(.20,.09,.04),glass=(.36,.72,.66),pod=(.95,.80,.36),leaf=(.13,.27,.12),iron=(.06,.065,.075),wood=(.24,.15,.08),crack=(.95,1,1),stone=(.24,.28,.28))
MAT={}
for n,c in COL.items():
    a=bpy.data.materials.new(n);a.use_nodes=True;a.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);a.diffuse_color=(*c,1);MAT[n]=a
OBS={};PART='x';random.seed(5)
P=lambda v:(v[0],-v[2],v[1])
def mesh(V,F,m,smooth=True):
    me=bpy.data.meshes.new('m');me.from_pydata([P(v) for v in V],[],F);me.materials.append(MAT[m]);o=bpy.data.objects.new('m',me);sc.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=smooth
    OBS.setdefault((PART,m),[]).append(o);return o
def xf(V,at=(0,0,0),rx=0,ry=0,rz=0,s=(1,1,1)):
    o=[]
    for x,y,z in V:
        x,y,z=x*s[0],y*s[1],z*s[2];y,z=y*cos(rx)-z*sin(rx),y*sin(rx)+z*cos(rx);x,z=x*cos(ry)+z*sin(ry),-x*sin(ry)+z*cos(ry);x,y=x*cos(rz)-y*sin(rz),x*sin(rz)+y*cos(rz);o.append((x+at[0],y+at[1],z+at[2]))
    return o
def lathe(pts,m,n=36,wob=0,a0=0,a1=tau,**k):
    V=[];F=[];full=a1-a0>tau-.01;N=n if full else n+1
    for i in range(N):
        a=a0+(a1-a0)*i/n
        for r,y in pts:q=r*(1+wob*sin(a*3+y*9)*cos(a*5-y*4));V.append((q*sin(a),y,q*cos(a)))
    k0=len(pts)
    for i in range(n):
        for j in range(k0-1):b=((i+1)%N)*k0;F.append((i*k0+j,b+j,b+j+1,i*k0+j+1))
    return mesh(xf(V,**k),F,m)
def tube(pts,r,m,seg=8,sub=6,cyc=False,flat=1,taper=None,up=(0,1,0)):
    from mathutils import Vector as Q
    p=[Q(q) for q in pts];n=len(p);C=[]
    for i in range(n if cyc else n-1):
        a,b,c,d=(p[(i-1)%n] if cyc or i else p[0]),p[i],p[(i+1)%n],(p[(i+2)%n] if cyc or i+2<n else p[-1])
        for k in range(sub):
            t=k/sub;C.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not cyc:C.append(p[-1])
    e=[max(q[i] for q in p)-min(q[i] for q in p) for i in range(3)]
    if e[1]>max(e[0],e[2]) or (e[2]<.12 and not cyc and up==(0,1,0) and e[1]>.02 and e[0]<=.8 and len(p)<8):up=(0,0,1)
    V=[];F=[];N=len(C);U=Q(up)
    for i,c in enumerate(C):
        t=(C[(i+1)%N if cyc else min(N-1,i+1)]-C[(i-1)%N if cyc else max(0,i-1)]).normalized();s=t.cross(U)
        if s.length<.05:s=t.cross(Q((1,0,.2)))
        s.normalize();u=s.cross(t);q=r*(taper(i/(N-1)) if taper else 1)
        for j in range(seg):a=j/seg*tau;V.append(tuple(c+s*cos(a)*q*flat+u*sin(a)*q))
    for i in range(N if cyc else N-1):
        for j in range(seg):a=i*seg;b=((i+1)%N)*seg;F.append((a+j,a+(j+1)%seg,b+(j+1)%seg,b+j))
    if not cyc:F+= [tuple(range(seg))[::-1],tuple((N-1)*seg+j for j in range(seg))]
    return mesh(V,F,m)
def ball(m,at,s,n=16,h=10,f=None,**k):
    V=[];F=[]
    for i in range(h+1):
        b=-pi/2+pi*i/h
        for j in range(n):a=j/n*tau;q=f(a,b) if f else 1;V.append((cos(b)*sin(a)*q,sin(b)*q,cos(b)*cos(a)*q))
    for i in range(h):
        for j in range(n):F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    return mesh(xf(V,at=at,s=s,**k),F,m)
def box(m,at,s,bev=.02,**k):
    V=[];x,y,z=(q/2 for q in s);b=min(bev,x*.6,y*.6,z*.6)
    o=mesh(xf([(a*x,c*y,d*z) for a in(-1,1) for c in(-1,1) for d in(-1,1)],at=at,**k),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False)
    md=o.modifiers.new('b','BEVEL');md.width=b;md.segments=2;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='b');return o
# ---------------------------------------------------------------- the mask
def podshape(at,s,rz=0,ry=0):
    ball('pod',at,(s*.82,s,s*.82),18,12,lambda a,b:(1+.07*cos(a*6)*cos(b))*(1-.16*max(0,sin(b))**2),rz=rz,ry=ry)
PART='mask';c0=(0,.050,.118);rx,ry_=.094,.047
rim=[(rx*sin(a)*(1-.10*max(0,cos(a))),c0[1]+ry_*cos(a)+(.004 if abs(sin(a))<.4 and cos(a)>0 else 0),c0[2]+.032*cos(a*2)*.35+.024*(1-abs(sin(a)))-.012) for a in [i/20*tau for i in range(20)]]
V=[];F=[];n=28;h=8
for j in range(h+1):
    b=j/h*pi/2
    for i in range(n):
        a=i/n*tau;k=cos(b);x=rx*sin(a)*k*(1-.10*max(0,cos(a)));y=ry_*cos(a)*k;V.append((x,c0[1]+y-.004*sin(b),c0[2]+.024*(1-abs(sin(a)))*k-.012+.105*sin(b)*(1-.10*k)))
for j in range(h):
    for i in range(n):F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
mesh(V,F,'glass');dome=lambda a,b:(rx*sin(a)*cos(b)*1.03,c0[1]+ry_*cos(a)*cos(b)*1.03-.004*sin(b),c0[2]+.024*(1-abs(sin(a)))*cos(b)-.012+.108*sin(b)*(1-.10*cos(b))+.001)
tube(rim,.0105,'brass',10,4,True);tube([(x*1.10,(y-c0[1])*1.13+c0[1],z-.012) for x,y,z in rim],.013,'leather',8,4,True)
for a in (.0,pi):tube([dome(a,b) for b in [i/8*pi/2 for i in range(9)]],.0045,'brass',6,2)
lathe([(0,.012),(.020,.012),(.024,.004),(.024,-.010),(.018,-.014)],'brass',18,at=(0,.046,.216),rx=pi/2);lathe([(0,.003),(.012,.003),(.014,-.004)],'iron',12,at=(0,.046,.229),rx=pi/2)
for s in (1,-1):
    # brass elbow from the snout to the pod, the pod in its cage, straps
    tube([(s*.086,.046,.128),(s*.118,.040,.142),(s*.146,.034,.138)],.0125,'brass',10,5);lathe([(.016,-.006),(.026,-.004),(.028,.004),(.018,.010)],'brass',16,at=(s*.148,.034,.137),rz=-s*pi/2)
    podshape((s*.186,.036,.128),.040,rz=-s*.5)
    for i in range(4):
        a=i/4*tau+.4;tube([(s*.150,.034+.018*cos(a),.137+.018*sin(a)),(s*.184,.037+.043*cos(a),.130+.043*sin(a)),(s*.222,.044+.012*cos(a),.121+.012*sin(a))],.0038,'brass',6,4)
    ball('brass',(s*.224,.045,.120),(.009,.009,.009),10,6)
    tube([(s*.100,.052,.112),(s*.160,.060,.085),(s*.190,.074,.015),(s*.178,.086,-.08),(s*.115,.096,-.165),(0,.100,-.195)],.0125,'leather',8,6,flat=.32)
    lathe([(.012,-.004),(.016,0),(.012,.004)],'brass',10,at=(s*.178,.064,.066),rz=pi/2,ry=s*.5)
PART='mcrack'
for a0,b0,k in [(-.9,.55,5),(-1.6,.8,4),(.2,.7,5),(-2.4,.6,4),(1.2,.62,4)]:
    p=[(-.5,1.05)]
    for i in range(1,k+1):p.append((-.5+(a0+.5)*i/k+random.uniform(-.16,.16),1.05+(b0-1.05)*i/k*1.5+random.uniform(-.06,.06)))
    tube([dome(a,max(.04,b)) for a,b in p],.0034,'crack',4,1,taper=lambda t:1-.6*t)
# ---------------------------------------------------------------- a pod on its stalk
PART='pod';podshape((0,.24,0),.23);tube([(0,-.45,0),(.05,-.25,.02),(0,.04,0)],.022,'leaf',8,5)
for i in range(5):
    a=i/5*tau;V=[];F=[]
    for k in range(7):
        t=k/6;r=.03+.22*sin(t*1.9);y=.02+.30*t-.06*t*t;w=.075*sin(pi*min(1,t*.93+.07))
        for s in(-1,0,1):V.append((r*sin(a)+s*w*cos(a),y-.012*abs(s),r*cos(a)-s*w*sin(a)))
    for k in range(6):
        for s in range(2):F.append((k*3+s,k*3+s+1,k*3+s+4,k*3+s+3))
    mesh(V,F,'leaf')
# ---------------------------------------------------------------- the sluice wheel
PART='wheel';R=.78
tube([(R*sin(i/24*tau),R*cos(i/24*tau),.02*cos(i/24*tau*6)) for i in range(24)],.058,'brass',12,3,True);tube([(R*.40*sin(i/16*tau),R*.40*cos(i/16*tau),0) for i in range(16)],.03,'brass',8,2,True)
for i in range(6):
    a=i/6*tau;d=(sin(a),cos(a));e=(cos(a),-sin(a));tube([(d[0]*.10,d[1]*.10,.02),(d[0]*.42+e[0]*.07,d[1]*.42+e[1]*.07,.05),(d[0]*R,d[1]*R,0)],.040,'bronze',8,5)
    lathe([(0,.27),(.045,.26),(.055,.20),(.034,.10),(.040,.02),(.05,0)],'wood',12,at=(d[0]*R,d[1]*R,.03),rx=pi/2);ball('brass',(d[0]*(R+.05),d[1]*(R+.05),0),(.07,.07,.07),10,6)
lathe([(0,.16),(.07,.155),(.12,.12),(.17,.08),(.17,-.06),(.10,-.10)],'brass',24,rx=pi/2);ball('verdigris',(0,0,.13),(.07,.07,.07),12,8)
PART='wpost';box('stone',(0,-1.05,-.34),(.62,.36,.62),.05);box('stone',(0,-.45,-.36),(.38,1.0,.36),.05);lathe([(.075,.34),(.075,-.2)],'iron',14,at=(0,0,-.2),rx=pi/2);lathe([(.10,.05),(.20,.04),(.22,-.02),(.22,-.14),(.12,-.2)],'bronze',20,at=(0,0,-.16),rx=pi/2)
tube([(-.13,-1.2,-.12),(-.16,-.6,-.12),(-.06,-.1,-.13)],.035,'bronze',8,5);tube([(.13,-1.2,-.12),(.16,-.6,-.12),(.06,-.1,-.13)],.035,'bronze',8,5)
# ---------------------------------------------------------------- a shutter: radius 1
PART='sring';lathe([(1.0,-.16),(1.0,.16),(1.06,.22),(1.20,.22),(1.27,.14),(1.27,-.10),(1.34,-.16),(1.0,-.16)],'brass',48,rx=pi/2)
for i in range(12):a=i/12*tau;ball('bronze',(1.16*sin(a),1.16*cos(a),.22),(.05,.05,.035),10,6)
for i in range(6):a=i/6*tau+.2;tube([(1.22*sin(a),1.22*cos(a),.18),(1.36*sin(a),1.36*cos(a),.10),(1.42*sin(a),1.42*cos(a),-.16)],.045,'bronze',8,4)
PART='blade';V=[];F=[]                                       # half height 1/7, unit half length (scaled in the game to fit the circle)
for i,(y,z) in enumerate([(-.158,.03),(-.10,-.012),(0,-.03),(.10,-.012),(.158,.03),(.158,.052),(.10,.014),(0,-.002),(-.10,.014),(-.158,.052)]):V+=[(-1,y,z),(1,y,z)]
for i in range(10):j=(i+1)%10;F.append((i*2,i*2+1,j*2+1,j*2))
F+=[tuple(range(0,20,2)),tuple(range(1,20,2))[::-1]];mesh(V,F,'verdigris',False);tube([(-1,0,.01),(1,0,.01)],.022,'brass',8,1)
PART='lever';lathe([(.0,.12),(.13,.10),(.17,.02),(.17,-.08)],'brass',20,rx=pi/2);tube([(0,0,.06),(0,.30,.12),(0,.58,.10)],.040,'brass',8,5);ball('wood',(0,.62,.10),(.085,.12,.085),12,8)
# ---------------------------------------------------------------- a small bell with its claw
PART='bell';prof=[(.60,-.80),(.625,-.77),(.60,-.70),(.53,-.60),(.46,-.42),(.42,-.22),(.39,-.05),(.32,.08),(.17,.15),(.0,.17)]
def spl(p,n=4):
    o=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for k in range(n):t=k/n;o.append(tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in(0,1)))
    return o+[p[-1]]
B=spl(prof);lathe(B,'bronze',44,.006);lathe([(max(0,r-.05),y+(-.035 if y>.05 else 0)) for r,y in B],'iron',36)
lathe([(.60,-.80),(.55,-.80)],'brass',36)
for r,y,w in[(.612,-.76,.022),(.50,-.52,.013),(.487,-.485,.009),(.395,-.05,.013),(.38,-.01,.009)]:tube([(r*sin(i/20*tau),y,r*cos(i/20*tau)) for i in range(20)],w,'brass',8,2,True)
for i in range(12):
    a=i*2.4;y=-.72+(i*37%100)/100*.6;r=.60-.2*min(1,(y+.8)/.5)
    ball('verdigris',(sin(a)*r*.98,y,cos(a)*r*.98),(.05,.10+.03*(i%3),.02),8,6,ry=a)
tube([(-.34,.0,0),(.34,0,0)],.0001,'iron',4,1);lathe([(.055,.62),(.055,-.62)],'iron',12,rz=pi/2)                 # the axle
tube([(0,.14,0),(0,.42,-.10),(0,.72,-.50),(0,.78,-.86)],.060,'bronze',10,6,taper=lambda t:1+.25*t)                  # the arm, back over the top
ball('verdigris',(0,.80,-1.06),(.20,.17,.27),16,10,lambda a,b:1+.04*sin(a*7));                                    # the claw
for s,l in((1,1),(-1,.8)):tube([(s*.09,.80,-1.24),(s*.20*l,.82,-1.42),(s*.13*l,.81,-1.62),(s*.01,.80,-1.72)],.085*l,'verdigris',10,6,taper=lambda t:1-.85*t)
for i in range(5):ball('brass',(.12-.06*i,.95-.02*abs(i-2),-1.04-.05*(i%2)),(.028,.028,.028),8,5)
PART='byoke'
for s in(1,-1):
    box('stone',(s*.80,-1.36,0),(.42,.28,.70),.05);tube([(s*.80,-1.25,.16),(s*.78,-.7,.08),(s*.74,.02,0)],.062,'bronze',10,5);tube([(s*.80,-1.25,-.16),(s*.78,-.7,-.08),(s*.74,.02,0)],.062,'bronze',10,5);lathe([(.0,.10),(.12,.09),(.14,0),(.12,-.09),(0,-.10)],'brass',20,at=(s*.74,0,0),rz=pi/2)
# ---------------------------------------------------------------- the bucket
PART='bucket'
for i in range(16):
    a=i/16*tau;V=[]
    for r,y in((.60,-1.95),(.74,-.75),(.69,-.75),(.55,-1.95)):
        for q in(-.19,.19):V.append((r*sin(a+q),y,r*cos(a+q)))
    mesh(V,[(0,1,3,2),(2,3,5,4),(4,5,7,6),(0,2,4,6),(1,7,5,3),(0,6,7,1)],'wood',False)
lathe([(0,-1.90),(.58,-1.90)],'wood',24);
for y,r in((-1.80,.63),(-1.32,.695),(-.84,.75)):lathe([(r-.03,y-.05),(r+.02,y-.05),(r+.02,y+.05),(r-.03,y+.05)],'iron',32)
tube([(.73,-.80,0),(.62,-.30,0),(.10,-.02,0),(-.10,-.02,0),(-.62,-.30,0),(-.73,-.80,0)],.035,'iron',8,6)
# ---------------------------------------------------------------- join by part and material, export
for (p,m),L in OBS.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1:bpy.ops.object.join()
    o=L[0];o.name=o.data.name=p+'__'+m
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');o.data.set_sharp_from_angle(angle=.9)
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=ROOT+'/glb/m2kit.glb',export_format='GLB',export_yup=True,use_selection=True,export_texcoords=False)
print('m2kit',os.path.getsize(ROOT+'/glb/m2kit.glb')//1024,'KB');[print(o.name,len(o.data.polygons)) for o in sc.objects]
if len(sys.argv)>1:
    from mathutils import Vector
    off=dict(mask=(-3.2,1.0,9),mcrack=(-3.2,1.0,9),pod=(-1.9,0,3),wheel=(.2,0,1),wpost=(.2,0,1),sring=(3,0,1),blade=(3,0,1),lever=(4.7,0,1),bell=(-2.6,-2.9,1),byoke=(-2.6,-2.9,1),bucket=(.6,-1.6,1))
    for o in list(sc.objects):
        q=off[o.name.split('__')[0]];o.location=P(q[:2]+(0,));o.scale=(q[2],)*3
        if o.name.startswith('bell_'):o.rotation_euler=(-1.1,0,0)
        if o.name.startswith('blade'):
            for k in range(-3,4):
                c=o.copy();sc.collection.objects.link(c);c.location=P((3,k*.285,0));c.scale=(math.sqrt(1-(k*.285)**2)*1,1,1);c.rotation_euler=(.9,0,0)
            o.hide_render=True
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.location=P((2.6,1.4,13));cam.rotation_euler=(Vector(P((.6,-1.2,0)))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=38
    sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=False
    l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=4;l.rotation_euler=(.7,.3,.5);sc.collection.objects.link(l);w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.7,1)
    sc.render.resolution_x=1100;sc.render.resolution_y=800;sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='JPEG';sc.render.filepath=sys.argv[1];bpy.ops.render.render(write_still=True)
