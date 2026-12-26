"""Gives Morvane whole arms and ankles (Tim, 26 Dec 2026: "his arms are partially off").
Adds to glb/dark_knight.glb: mail sleeve inside the upper arm, a real elbow (ball, cop, wing, spine), three vambrace lames with keel and cuff, ankle ball and greave cuff.
Everything is rigid on one bone, so clips are untouched. Run once, after morvane_legend.py:  python3 tools/morvane_joints.py"""
import bpy,math,os
from mathutils import Vector,Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SRC=os.environ.get('DK_IN',ROOT+'/glb/dark_knight.glb');OUT=os.environ.get('DK_OUT',ROOT+'/glb/dark_knight.glb')
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=24;bpy.ops.import_scene.gltf(filepath=SRC)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'):bpy.data.objects.remove(o,do_unlink=True)
OB={o.data.materials[0].name:o for o in bpy.data.objects if o.type=='MESH'}
assert 'joints' not in OB['dk_steel'].data.attributes,'already done'
ADD={}
def add(mat,bone,V,F):
    b=ADD.setdefault(mat,([],[],[]));k=len(b[0]);b[0].extend(V);b[1].extend([tuple(i+k for i in f) for f in F]);b[2].extend([bone]*len(V))
def frame(h,t,up):
    y=(t-h).normalized();z=(up-y*up.dot(y)).normalized();x=y.cross(z);return lambda a,b,c:tuple(h+x*a+y*b+z*c)
def tube(mat,bone,P,rings,n=20,sq=1.0,cap=True):
    """rings: (along, radius across, radius out)"""
    V=[P(math.cos(i/n*6.28319)*r,y,math.sin(i/n*6.28319)*q) for y,r,q in rings for i in range(n)];F=[]
    for j in range(len(rings)-1):
        for i in range(n):a=j*n+i;b=j*n+(i+1)%n;F.append((a,b,b+n,a+n))
    if cap:F.append(tuple(range(n-1,-1,-1)));F.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
    add(mat,bone,V,F)
def lame(mat,bone,P,a,b,r0,r1,k=.94):tube(mat,bone,P,[(a,r0*.96,r0*k*.96),(a+.006,r0,r0*k),((a+b)/2,(r0+r1)/2+.004,((r0+r1)/2+.004)*k),(b-.006,r1,r1*k),(b,r1*.96,r1*k*.96)])
def ball(mat,bone,P,r,sy=1.0,n=18,m=9):tube(mat,bone,P,[(-math.cos(math.pi*(j+.15)/(m+.3))*r*sy,math.sin(math.pi*(j+.15)/(m+.3))*r,math.sin(math.pi*(j+.15)/(m+.3))*r) for j in range(m+1)],n)
def spine(mat,bone,P,b,t,r):
    b=Vector(b);t=Vector(t);d=(t-b).normalized();u=d.orthogonal().normalized();v=d.cross(u);R=[]
    for f,k in((0,1),(.55,.5),(1,.04)):R+=[P(*(b+(t-b)*f+(u*math.cos(i*.8976)+v*math.sin(i*.8976))*r*k)) for i in range(7)]
    add(mat,bone,R,[(j*7+i,j*7+(i+1)%7,j*7+7+(i+1)%7,j*7+7+i) for j in(0,1) for i in range(7)]+[tuple(range(14,21))])
B=arm.data.bones;H=lambda n:arm.matrix_world@B[n].head_local
for sd,s in(('L',1),('R',-1)):
    S,E,W=H('upper_arm.'+sd),H('forearm.'+sd),H('hand.'+sd);out=((E-S).normalized()-(W-E).normalized()).normalized()   # the outside of the bend
    U=frame(S,E,out);L=(E-S).length;ua='upper_arm.'+sd;fa='forearm.'+sd
    tube('dk_steel_dark',ua,U,[(.10,.10,.10),(.26,.098,.096),(.34,.088,.086),(L+.01,.078,.076)])                                   # mail under the lames
    for y in(.295,.330,.365):tube('dk_steel_dark',ua,U,[(y-.012,.092-.02*(y-.295),.090),(y,.099-.03*(y-.295),.097),(y+.012,.092-.02*(y-.295),.090)])
    P=frame(E,W,out);l=(W-E).length
    ball('dk_steel_dark',fa,P,.088);lame('dk_steel',fa,P,-.030,.052,.104,.108,.98)                                                 # elbow
    # cop: a dome over the point of the elbow, a wing to the outside, a spine
    Q=lambda a,b,c:P(a,b,c);ball('dk_steel',fa,lambda a,b,c:P(a*1.0,b*1.0-.010,c*.80+.045),.082)
    side=1 if (Vector(P(1,0,0))-Vector(P(0,0,0))).x*s>0 else -1
    n=12;V=[]
    for k,th in((1,.012),(1,-.012)):
        for i in range(n):a=i/n*6.28319;V.append(P(side*(.098+th*.5+.030*(1-abs(math.cos(a)))),.010+math.cos(a)*.088,.015+math.sin(a)*.105))
        for i in range(n):a=i/n*6.28319;V.append(P(side*(.112+th),.010+math.cos(a)*.045,.015+math.sin(a)*.055))
    F=[]
    for o,fl in((0,1),(2*n,-1)):
        for i in range(n):
            j=(i+1)%n;q=(o+i,o+j,o+n+j,o+n+i);F.append(q if fl>0 else q[::-1])
        F.append(tuple(range(o+n,o+2*n)))
    for i in range(n):j=(i+1)%n;F.append((i,2*n+i,2*n+j,j))
    add('dk_trim',fa,V,F);spine('dk_trim',fa,P,(0,-.02,.098),(0,-.075,.185),.020)
    for a,b,r0,r1 in((.060,.150,.106,.101),(.135,.225,.099,.092),(.210,.300,.091,.086)):lame('dk_steel',fa,P,a,b,r0,r1)              # vambrace
    lame('dk_trim',fa,P,.284,.302,.092,.093)
    lame('dk_steel',fa,P,.300,.352,.080,.098,.95);lame('dk_trim',fa,P,.346,.360,.101,.102,.95)                                     # cuff over the wrist
    tube('dk_steel_dark',fa,P,[(.30,.066,.064),(l+.03,.056,.054)])
    V=[P(x,y,z) for y,w,h in((.07,.4,.108),(.15,1,.124),(.24,.9,.110),(.31,.4,.094)) for x,z in((-.018*w,h-.022),(0,h),(.018*w,h-.022),(0,h-.05))]
    add('dk_steel',fa,V,[(j*4+i,j*4+(i+1)%4,j*4+4+(i+1)%4,j*4+4+i) for j in range(3) for i in range(4)]+[(3,2,1,0),(12,13,14,15)])
    for y in(.12,.20,.27):spine('dk_trim',fa,P,(0,y,.108),(0,y-.035,.150),.010)
    K,A=H('shin.'+sd),H('foot.'+sd);G=frame(K,A,Vector((0,-1,0)));m=(A-K).length                                                   # ankle
    ball('dk_steel_dark','foot.'+sd,frame(A,A+Vector((0,0,-1)),Vector((0,-1,0))),.072);lame('dk_steel','shin.'+sd,G,m-.13,m-.02,.074,.092);lame('dk_trim','shin.'+sd,G,m-.026,m-.010,.094,.095)
    tube('dk_steel_dark','foot.'+sd,frame(A,A+Vector((0,-.10,-.12)),Vector((0,-1,0))),[(0,.066,.066),(.05,.070,.070),(.10,.060,.050)])
bpy.ops.object.select_all(action='DESELECT')
for mat,(V,F,bn) in ADD.items():
    o=OB[mat];me=bpy.data.meshes.new('n');me.from_pydata(V,[],F);me.update();n=bpy.data.objects.new('n',me);sc.collection.objects.link(n);me.materials.append(o.data.materials[0]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for e in bm.edges:e.smooth=len(e.link_faces)==2 and e.calc_face_angle(0)<math.radians(42)
    bm.to_mesh(me);bm.free()
    for i,b in enumerate(bn):(n.vertex_groups.get(b) or n.vertex_groups.new(name=b)).add([i],1,'REPLACE')
    n.parent=o.parent;n.matrix_world=Matrix.Identity(4);o.data.attributes.new('joints','BOOLEAN','POINT') if mat=='dk_steel' else 0
    for x in bpy.context.selected_objects:x.select_set(False)
    n.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
ad=arm.animation_data;acts=sorted(bpy.data.actions,key=lambda a:a.name);ad.action=None
for t in list(ad.nla_tracks):ad.nla_tracks.remove(t)
for a in acts:a.use_fake_user=True;tr=ad.nla_tracks.new();tr.name=a.name;st=tr.strips.new(a.name,int(round(a.frame_range[0])),a);st.action_slot=a.slots[0];st.name=a.name
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_animation_mode='NLA_TRACKS',export_optimize_animation_size=True,export_yup=True,export_force_sampling=True)
print('wrote',OUT,os.path.getsize(OUT)//1024,'KB',[(a.name,round(a.frame_range[1]-a.frame_range[0],1)) for a in acts])
