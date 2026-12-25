"""Blender (bpy). Makes glb/lantern.glb and tools/glide.json.   python3 tools/lantern_glide.py [preview.jpg]
lantern.glb - the Wayfarer's lantern: base ring you can hang from, five ribs (one for each promise), stacked roof, carrying handle. Materials: iron, brass, glass.
glide.json  - Corin's three glide clips, keyed on a stand-in with his exact proportions as Blender F-curves (so every joint has its own arc and delay), baked at 30 a second:
  grab .7 s (left hand to the belt, the lantern whipped up, right hand joins, the catch, legs swing through), hang 3.2 s loop, land .5 s.
  Channels are the names index.html uses in apply(); `sw` = swing of the whole body about his hands, `ra` = 0 lantern on the belt .. 1 in both hands overhead, `fl` = flare."""
import bpy,math,json,sys,os
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
# ------------------------------------------------ the lantern
MAT={}
def mat(n,c,m=.7,r=.45):
    if n not in MAT:
        a=bpy.data.materials.new(n);a.use_nodes=True;b=a.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=r;MAT[n]=a
    return MAT[n]
mat('iron',(.030,.030,.036));mat('brass',(.42,.26,.09));mat('glass',(.55,.62,.5),0,.1)
OBS=[]
def lathe(pts,m,n=30,name='l'):
    V=[];F=[]
    for i in range(n):
        a=i/n*math.tau
        for r,z in pts:V.append((r*math.cos(a),r*math.sin(a),z))
    k=len(pts)
    for i in range(n):
        for j in range(k-1):F.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1))
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.materials.append(mat(m,(0,0,0)));o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    OBS.append(o);return o
def tube(pts,r,m,res=6,cyc=False,taper=None):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;c.resolution_u=res;s=c.splines.new('NURBS');s.points.add(len(pts)-1)
    for i,p in enumerate(pts):s.points[i].co=(*p,1);s.points[i].radius=taper(i/(len(pts)-1)) if taper else 1
    s.use_endpoint_u=not cyc;s.use_cyclic_u=cyc;s.order_u=3;o=bpy.data.objects.new('t',c);sc.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o=bpy.context.object;o.data.materials.clear();o.data.materials.append(mat(m,(0,0,0)));o.select_set(False);OBS.append(o);return o
lathe([(0,-.030),(.150,-.030),(.172,-.018),(.196,-.012),(.200,.004),(.190,.016),(.168,.022),(.160,.036),(0,.036)],'iron')      # base
lathe([(.196,-.040),(.212,-.030),(.216,-.018),(.206,-.006),(.192,-.010),(.188,-.026),(.196,-.040)],'brass')                     # the rim he holds
lathe([(0,.470),(.176,.470),(.206,.478),(.210,.494),(.186,.512),(.140,.540),(.112,.556),(.126,.566),(.122,.578),(.078,.606),(.050,.636),(.036,.650),(.046,.662),(.036,.678),(0,.684)],'iron')
lathe([(.150,.450),(.170,.452),(.172,.468),(.150,.470),(.150,.450)],'brass');lathe([(.150,.036),(.166,.038),(.164,.054),(.150,.054),(.150,.036)],'brass')
for i in range(5):                                       # five ribs, each a twisted pair of threads
    a=i/5*math.tau+.3
    for q in(0,math.pi):
        P=[]
        for k in range(15):
            t=k/14;r=.158+.030*math.sin(math.pi*t);w=t*math.tau*1.5+q;P.append(((r+.008*math.cos(w))*math.cos(a)-.008*math.sin(w)*math.sin(a),(r+.008*math.cos(w))*math.sin(a)+.008*math.sin(w)*math.cos(a),.040+.425*t))
        tube(P,.0075,'iron',2)
    P=[(.150*math.cos(a),.150*math.sin(a),.545),(.168*math.cos(a),.168*math.sin(a),.555),(.182*math.cos(a),.182*math.sin(a),.582)];tube(P,.008,'brass',4,taper=lambda t:1-.7*t)
tube([(.0,-.03,.672),(.0,-.03,.70),(0,0,.716),(0,.03,.70),(0,.03,.672)],.008,'brass',4)
tube([(.196*math.cos(t),0,.478+.300*math.sin(t)*(1 if .3<t<2.84 else .9)) for t in [math.pi*k/14 for k in range(15)]],.0085,'iron',3)       # handle, up
lathe([(.128,.046),(.142,.12),(.146,.25),(.140,.38),(.124,.462)],'glass',24)
BY={m:[o for o in sc.objects if o.type=='MESH' and o.data.materials[0].name==m] for m in('iron','brass','glass')}
for m,L in BY.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();L[0].name='lt_'+m
    for p in L[0].data.polygons:p.use_smooth=True
    if hasattr(L[0].data,'set_sharp_from_angle'):L[0].data.set_sharp_from_angle(angle=.9)
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=ROOT+'/glb/lantern.glb',export_format='GLB',export_yup=True,use_selection=True,export_texcoords=False);print('lantern',os.path.getsize(ROOT+'/glb/lantern.glb')//1024,'KB',sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'),'faces')
LANT=[o for o in sc.objects if o.type=='MESH']
# ------------------------------------------------ the glide: keys as F-curves on one empty, a custom property per channel
FPS=30;R0=dict(sw=0,rz=0,ry=0,tRX=0,tRY=0,tRZ=0,hRX=0,hRY=0,hRZ=0,lsX=.03,lsY=0,lsZ=.17,leX=-.35,lwX=0,rsX=-.1,rsY=0,rsZ=-.25,reX=-.55,rwX=0,lhX=0,lhZ=.05,lkX=0,laX=0,rhX=0,rhZ=-.05,rkX=0,raX=0,ra=0,fl=0)
UP=dict(lsX=-2.98,lsY=0,lsZ=.30,leX=-.16,lwX=.10,rsX=-2.98,rsY=0,rsZ=-.30,reX=-.16,rwX=.10)
HANG=dict(UP,sw=.16,tRX=-.05,hRX=-.16,lhX=.20,lkX=.42,laX=.55,rhX=.06,rkX=.62,raX=.60,lhZ=.05,rhZ=-.04,ra=1,fl=.35)
AIR=dict(R0,tRX=.16,hRX=.05,lhX=-.85,lkX=1.15,laX=.2,rhX=-.25,rkX=.85,raX=.3,lsX=-1.0,lsZ=.7,leX=-.6,rsX=-.8,rsZ=-.8,reX=-.6)
def clip(name,n,keys,loop=False,delay={}):
    """keys = [(second,{channel:value})]; a channel is keyed only where it is named, so arcs overlap"""
    e=bpy.data.objects.new(name,None);sc.collection.objects.link(e);out={}
    for ch in R0:e[ch]=0.0
    for t,K in keys:
        for ch,v in K.items():e[ch]=float(v);e.keyframe_insert('["%s"]'%ch,frame=(t+delay.get(ch,0)*(0 if t==0 else 1))*FPS)
    A=e.animation_data.action
    fcs=[fc for l in A.layers for s in l.strips for b in s.channelbags for fc in b.fcurves] if hasattr(A,'layers') and len(A.layers) else list(A.fcurves)
    for fc in fcs:
        for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED' if not loop else 'AUTO'
        if loop:fc.modifiers.new('CYCLES')
        fc.update();ch=fc.data_path[2:-2];out[ch]=[round(fc.evaluate(i*1.0)*1000) for i in range(n+1)]
    return out
G={}
G['grab']=clip('grab',21,[(0,dict(AIR)),
 (.10,dict(lsX=.34,lsY=.25,lsZ=.16,leX=-1.55,lwX=.2,tRY=.22,tRZ=-.10,tRX=.20,hRX=.30,hRY=.35,ra=0)),                      # hand to the belt, he looks down at it
 (.15,dict(ra=.02)),(.20,dict(lsX=-1.5,lsY=0,lsZ=.55,leX=-1.25,rsX=-1.6,rsZ=-.55,reX=-.9,tRY=-.12,tRX=.02,hRX=-.25,hRY=.05,ra=.45,lhX=-.95,lkX=1.35,rhX=-.55,rkX=1.15)),
 (.31,dict(UP,ra=1,tRY=0,tRZ=0,tRX=-.16,hRX=-.50,hRY=0,sw=-.10,fl=.2)),                                                      # both hands on it, arms long
 (.40,dict(sw=-.34,tRX=-.02,lhX=-1.05,lkX=.75,laX=.35,rhX=-.80,rkX=.85,raX=.35,leX=-.05,reX=-.05,fl=1,hRX=-.35)),             # it takes his weight: his legs swing through
 (.56,dict(sw=.36,tRX=-.14,lhX=.42,lkX=.55,rhX=.22,rkX=.80,leX=-.24,reX=-.24,fl=.7,hRX=-.05)),(.70,dict(HANG))],delay=dict(lkX=.03,rkX=.05,laX=.06,raX=.08,hRX=.02))
G['hang']=clip('hang',96,[(t*3.2,dict(UP,sw=.16+.075*math.sin(t*math.tau),rz=.035*math.sin(t*math.tau+1.2),ry=.05*math.sin(t*math.tau+.4),tRX=-.05-.035*math.sin(t*math.tau-.5),tRZ=.03*math.sin(t*math.tau+2),hRX=-.14-.05*math.sin(t*math.tau-.9),hRY=.10*math.sin(t*math.tau+.8),hRZ=-.03*math.sin(t*math.tau),
  lhX=.20+.13*math.sin(t*math.tau-.7),lkX=.42+.15*math.sin(t*math.tau-1.3),laX=.55+.10*math.sin(t*math.tau-1.8),rhX=.06+.15*math.sin(t*math.tau-1.1),rkX=.62+.16*math.sin(t*math.tau-1.8),raX=.60+.10*math.sin(t*math.tau-2.3),lhZ=.05+.02*math.sin(t*math.tau),rhZ=-.04+.02*math.sin(t*math.tau),
  leX=-.16-.05*math.sin(t*math.tau+.3),reX=-.16-.05*math.sin(t*math.tau+.9),ra=1,fl=.35+.08*math.sin(t*math.tau*2))) for t in [k/8 for k in range(9)]],loop=True)
G['land']=clip('land',15,[(0,dict(HANG)),(.09,dict(sw=0,lhX=-.95,lkX=1.35,laX=-.40,rhX=-.62,rkX=1.20,raX=-.45,tRX=.34,hRX=-.18,lsX=-2.2,lsZ=.35,leX=-.9,rsX=-1.5,rsZ=-.6,reX=-.9,ra=.85,fl=.5)),
 (.22,dict(lhX=-.80,lkX=1.20,rhX=-.50,rkX=1.05,tRX=.40,hRX=-.05,lsX=-1.0,lsZ=.40,leX=-1.4,rsX=-.4,rsZ=-.75,reX=-.7,ra=.40,fl=.1)),(.36,dict(lsX=.30,lsY=.2,leX=-1.35,lsZ=.18,ra=0,fl=0,tRX=.16)),(.5,dict(R0))])
json.dump(G,open(ROOT+'/tools/glide.json','w'),separators=(',',':'));print({k:(len(v),len(next(iter(v.values())))) for k,v in G.items()},os.path.getsize(ROOT+'/tools/glide.json')//1024,'KB')
if len(sys.argv)>1:                                      # a look at it, on capsules
    from mathutils import Matrix
    from PIL import Image,ImageDraw
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(c);sc.camera=c;c.data.lens=48;c.location=(5.0,-2.6,1.3);c.rotation_euler=(Vector((0,0,1.25))-Vector(c.location)).to_track_quat('-Z','Y').to_euler()
    l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=4;l.rotation_euler=(.8,0,.9);sc.collection.objects.link(l);w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1)
    skin=bpy.data.materials.new('x');skin.diffuse_color=(.7,.5,.4,1);TMP=[]
    X=lambda a:Matrix.Rotation(a,4,'X');Y=lambda a:Matrix.Rotation(a,4,'Y');Zr=lambda a:Matrix.Rotation(a,4,'Z');T=lambda *a:Matrix.Translation(a);E=lambda x,y,z:X(x)@Y(y)@Zr(z);UPZ=X(math.pi/2)  # his y-up space -> Blender
    def cap(M,h,r):
        bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=10);o=bpy.context.object;o.matrix_world=UPZ@M@T(0,-h/2,0)@X(math.pi/2);TMP.append(o)
    ims=[];sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=200,260;sc.render.image_settings.file_format='JPEG'
    for n,i in [('grab',k) for k in(0,3,6,9,12,15,17,21)]+[('hang',k) for k in(0,24,48,72)]+[('land',k) for k in(0,3,7,15)]:
        p={k:v[i]/1000 for k,v in R0.items() for v in [None]} if 0 else {k:(G[n][k][i]/1000 if k in G[n] else R0[k]) for k in R0};g=Vector((0,1.90,.10));B=T(*g)@E(p['sw'],p['ry'],p['rz'])@T(*-g);to=B@T(0,1,0)@E(p['tRX'],p['tRY'],p['tRZ']);cap(to@T(0,.45,0),.5,.14);cap(to@T(0,.78,0)@E(p['hRX'],p['hRY'],0),.26,.13);hands=[]
        for s,q in((1,'l'),(-1,'r')):
            a=to@T(.25*s,.37,0)@E(p[q+'sX'],p[q+'sY'],p[q+'sZ']);cap(a,.3,.05);f=a@T(0,-.3,0)@X(p[q+'eX']);cap(f,.27,.045);hands.append((f@T(0,-.27,0)).translation);h=B@T(.1*s,.93,0)@X(p[q+'hX'])@Zr(p[q+'hZ']);cap(h,.43,.07);k=h@T(0,-.43,0)@X(p[q+'kX']);cap(k,.44,.055);cap(k@T(0,-.44,.06)@X(p[q+'aX'])@X(-1.57),.2,.04)
        lp=(Vector((.25,.82,.06)) if p['ra']<.02 else hands[0].lerp(hands[0].lerp(hands[1],.5),max(0,min(1,(p['ra']-.45)/.5))))
        for o in LANT:o.matrix_world=UPZ@T(*lp)@X(-math.pi/2)@Matrix.Scale(.42+.2*p['ra'],4)
        sc.render.filepath='/tmp/g.jpg';bpy.ops.render.render(write_still=True);im=Image.open('/tmp/g.jpg').convert('RGB').point(lambda v:int((v/255)**.7*255));ImageDraw.Draw(im).text((4,4),'%s %.2f'%(n,i/30),fill=(200,0,0));ims.append(im)
        for o in TMP:bpy.data.objects.remove(o)
        TMP.clear()
    o=Image.new('RGB',(1600,520))
    for i,m in enumerate(ims):o.paste(m,(i%8*200,i//8*260))
    o.save(sys.argv[1],quality=82)
