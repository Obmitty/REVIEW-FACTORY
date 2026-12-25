"""Blender (bpy). Makes tex/surfaces.jpg (16 seamless surfaces, 512 px each, 4x4) and tools/bark_relief.json.   python3 tools/surfaces.py [names...]
Each surface is a sculpted sheet: a height field on a 512x512 mesh, lit and rendered in Cycles from straight above, so grooves are dark because light does not reach them.
They are pale on purpose: the game multiplies them by the colour of whatever wears them (kinds 16-31 of TXK in index.html, same order as NAMES).
bark_relief.json = the four barks as 48x48 heights (0-255), used to push real ridges into the trunks near the player."""
import bpy,sys,os,json,math
import numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));N=512
NAMES=['barkoak','barkpine','barkbirch','barkring','pantile','scallop','reed','adobe','canvas','basalt','beam','ashlar','snow','iron','turf','brick']
v,u=np.mgrid[0:N,0:N]/N;v=1-v-1/N                          # u right, v up, both 0..1 and seamless
def H(a,b,s):q=np.sin(a*127.1+b*311.7+s*74.7)*43758.5453;return q-np.floor(q)
def pn(fu,fv,s,U=None,V=None):                              # seamless value noise
    x=(u if U is None else U)*fu;y=(v if V is None else V)*fv;X=np.floor(x);Y=np.floor(y);a=x-X;b=y-Y;a=a*a*(3-2*a);b=b*b*(3-2*b)
    h=lambda i,j:H((X+i)%fu,(Y+j)%fv,s);return (h(0,0)*(1-a)+h(1,0)*a)*(1-b)+(h(0,1)*(1-a)+h(1,1)*a)*b
def fb(fu,fv,s,n=4,U=None,V=None):return sum(pn(fu*2**i,fv*2**i,s+i,U,V)*.5**i for i in range(n))/sum(.5**i for i in range(n))
def vor(fu,fv,s,jit=.8,U=None,V=None):                      # distance to nearest cell, gap to the next, cell id
    x=(u if U is None else U)*fu;y=(v if V is None else V)*fv;X=np.floor(x);Y=np.floor(y);D=np.full((3,)+x.shape,9.)
    for i in range(-2,3):
        for j in range(-2,3):
            cx=X+i;cy=Y+j;px=cx+.5+jit*(H(cx%fu,cy%fv,s)-.5);py=cy+.5+jit*(H(cx%fu,cy%fv,s+5)-.5);d=np.hypot(px-x,py-y);k=H(cx%fu,cy%fv,s+9)
            near=d<D[0];D[1]=np.where(near,D[0],np.minimum(D[1],d));D[2]=np.where(near,k,D[2]);D[0]=np.where(near,d,D[0])
    return D[0],D[1]-D[0],D[2]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));fr=lambda x:x-np.floor(x)
def courses(rows,cols,s,off=.5,jw=0):
    y=v*rows;r=np.floor(y);x=u*cols+off*(r%2)+jw*(H(r%rows,0,s)-.5);c=np.floor(x);return fr(x),fr(y),H(c%cols,r%rows,s),r
def S(name):                                                # -> height (metres-ish, 0..~.1), tone (pale multiplier), relief strength
    t=np.ones((N,N))
    if name=='barkoak':
        U=u+.006*np.sin(2*math.pi*(v*3+u))+.045*(fb(6,5,1)-.5);b=.42*np.sin(2*math.pi*v*2+np.floor(U*9)*2.1);r1=np.abs(fr(U*9+.15*np.sin(2*math.pi*(v*2+U*2)))-.5)*2;r2=np.abs(fr(U*9+.5-.20*np.sin(2*math.pi*(v*3+U*3)))-.5)*2
        g=np.minimum(r1,.35+.65*r2);h=ss(.02,.60,g)*(.62+.6*fb(9,5,3));h-=.20*ss(.60,.74,pn(12,20,8))*ss(.3,.6,h);h+=.12*(fb(44,14,5,3)-.5);t=.80+.25*ss(.1,.7,h)+.12*(fb(20,6,7)-.5);return h*.062,t
    if name=='barkpine':
        U=u+.03*(fb(4,4,2)-.5);V=v+.02*(fb(4,4,3)-.5);d,g,k=vor(5,3,4,.85,U,V);h=ss(.03,.20,g)*(.55+.45*k);d2,g2,k2=vor(11,8,14,.9,U,V);h+=.22*ss(.02,.16,g2)*ss(.05,.25,g)*(.4+.8*k2);h+=.10*(fb(26,40,5,3)-.5);t=.74+.24*ss(.05,.5,h)+.10*(k-.5)+.05*(k2-.5);return h*.070,t
    if name=='barkbirch':
        h=.5+.10*(fb(3,8,1)-.5);t=np.full((N,N),1.)
        for i in range(46):
            a,b,w,q=[float(H(i,k,3.)) for k in(1,2,3,4)];w=.03+.11*w*w;q=.004+.007*q;du=np.abs((u-a+.5)%1-.5);dv=np.abs((v-b+.012*np.sin(du*30)+.5)%1-.5);m=(1-ss(.6,1,du/w))*(1-ss(.5,1,dv/q));h-=.30*m;t-=.72*m
        for i in range(5):
            a,b=float(H(i,1,8.)),float(H(i,2,8.));du=np.abs((u-a+.5)%1-.5)/.10;dv=((v-b+.5)%1-.5)/.055;r=np.hypot(du,dv+.4*du);m=1-ss(.55,1,r+.25*(fb(12,12,i+3)-.5));h+=.22*m*np.clip(dv+.6,0,1.4)-.18*m*(dv<-.1);t-=.55*m*ss(-.1,-.5,dv)+.18*m
        e=fr(v*5+.25*fb(4,2,6)*1.0);h+=.10*ss(.0,.12,e)*(1-ss(.12,1,e))*ss(.45,.6,pn(5,5,9));h+=.03*(fb(60,8,2,2)-.5);return h*.03,np.clip(t,.12,1.05)
    if name=='barkring':
        w=v*9+.16*np.sin(2*math.pi*u*2)+.5*(fb(4,1,2)-.5);e=fr(w);h=.25+.6*ss(0,.16,e)*(1-.55*e);h-=.20*ss(.70,.9,pn(26,9,5))*ss(.1,.4,e);h+=.14*(fb(60,9,3,3)-.5);t=.76+.25*ss(.2,.8,h)+.06*(H(np.floor(w)%9,1,3)-.5);return h*.055,t
    if name=='pantile':
        x,y,k,r=courses(6,8,2,0);a=np.sin(math.pi*x);h=.12+.62*np.maximum(a,0)**.8-.10*ss(.86,1,x);h=h*(.72+.28*(1-y))+.30*(1-y);h-=.5*(1-ss(0,.05,1-y))*0;h-=.10*(1-ss(0,.03,x)*ss(0,.03,1-x));h+=.03*(fb(30,30,3,3)-.5)+.05*(k-.5);t=.86+.16*(k-.5)*1.4+.08*(fb(9,9,5)-.5);t*=.80+.20*ss(0,.10,y)*1.0;return h*.10,t
    if name=='scallop':
        h=np.zeros((N,N));t=np.ones((N,N));R=8;C=8
        for r in range(-1,R+1):
            y=v*R-r;x=u*C+.5*(r%2);c=np.floor(x);x=x-c-.5;k=H(c%C,r%R,4);d=np.where(y<.5,np.hypot(x,y-.5)/.5,np.abs(x)/.5);m=(d<.965)&(y>=0)&(y<1.6);z=(.75-.40*y)+.06*(k-.5)-.16*ss(.8,.965,d)+.03*(np.sin(x*40+k*9)*.5)
            up=m&(z>h);h=np.where(up,z,h);t=np.where(up,.80+.28*(k-.5)+.10*(1-ss(.75,.965,d)),t)
        return (h+.03*(fb(40,16,3)-.5))*.075,t
    if name=='reed':
        h=np.zeros((N,N));w=0
        for q in range(3):
            U=u+.012*np.sin(2*math.pi*(v*(1+q)+q*.3));f=(44,31,57)[q];x=fr(U*f);k=H(np.floor(U*f)%f,q,3);L=fr(v*(2+q)+k);z=np.sqrt(np.maximum(0,1-(2*x-1)**2))*.5+.55*k*(1-.6*L)+.12*q;h=np.maximum(h,z)
        e=fr(v*4+.06*fb(16,1,4));h=h*(.7+.5*(1-e))+.35*(1-e);t=.70+.30*ss(.2,1.3,h)+.12*(H(np.floor(u*44)%44,1,3)-.5);return h*.055,t
    if name=='adobe':
        h=.5*fb(3,3,2)+.18*fb(11,9,5)+.07*(fb(60,60,3,2)-.5);c=vor(4,3,7,.9,u+.05*fb(5,5,1),v)[1];h-=.09*(1-ss(0,.022,c))*ss(.45,.6,pn(4,4,11))
        for i in range(70):
            a,b,w=[float(H(i,k,6.)) for k in(1,2,3)];an=w*6.28;x=(u-a+.5)%1-.5;y=(v-b+.5)%1-.5;p=x*math.cos(an)+y*math.sin(an);q=-x*math.sin(an)+y*math.cos(an);h+=.05*(np.abs(p)<.02+.012*w)*(np.abs(q)<.0022)
        x,y,k,r=courses(5,3,9,.5,.3);h+=.07*(1-ss(0,.10,np.minimum(y,1-y)))*-1*ss(.4,.6,pn(3,3,20));t=.90+.12*(fb(4,4,8)-.5)*1.6;return h*.075,t
    if name=='canvas':
        a=np.sin(math.pi*u*128)**2;b=np.sin(math.pi*v*128)**2;ch=(np.floor(u*128)+np.floor(v*128))%2;h=.10*np.where(ch>0,a,b)+.55*fb(2,3,3)+.10*np.sin(2*math.pi*(u*3+.5*fb(2,2,4)));sx=np.abs(fr(u*2)-.5);h+=.22*(1-ss(.0,.022,sx));st=(sx>.028)&(sx<.036)&(fr(v*36)<.55);h+=.10*st;t=.93+.05*(fb(3,3,5)-.5)-.12*((sx>.022)&(sx<.027));return h*.045,t
    if name=='basalt':
        V=v+.05*(fb(3,2,2)-.5);y=V*5;e=fr(y);r=np.floor(y);k=H(r%5,2,3);c=np.minimum(e,1-e);h=.55+.25*(k-.5)+.35*(fb(4,6,4)-.5)-.55*(1-ss(0,.05,c+.02*fb(20,4,3)));d,g,q=vor(4,7,6,.9);h+=.16*(q-.5);h-=.20*(1-ss(0,.03,g))*ss(.35,.6,pn(5,5,8));h+=.10*(fb(40,40,5,3)-.5);t=.84+.16*(q-.5)+.14*ss(.3,.8,h)+.10*ss(.66,.72,pn(14,14,9));return h*.075,t
    if name=='beam':
        gr=fr(u*17+1.1*fb(3,2,5)+.10*np.sin(2*math.pi*v));k=pn(17,2,4);h=.40+.16*np.abs(np.sin(math.pi*(v*6+.6*fb(5,3,2))))+.20*(np.abs(gr-.5)*2)*(.5+k);cr=np.abs(fr(u*3+.035*np.sin(2*math.pi*v)+.05*fb(2,8,3))-.5);h-=.55*(1-ss(0,.020,cr))*ss(.45,.6,pn(3,3,12))
        for i in range(3):
            q=np.hypot(((u-float(H(i,1,2.))+.5)%1-.5)*1.7,((v-float(H(i,2,2.))+.5)%1-.5))/.05;h+=.10*np.cos(np.minimum(q,3)*5)*(1-ss(1.0,1.6,q))
        h+=.05*(fb(70,6,4,2)-.5);t=.80+.22*ss(.2,.7,h)+.12*(gr-.5)*.6;return h*.055,t
    if name=='ashlar':
        x,y,k,r=courses(5,3,5,.5,.35);b=.030;m=ss(0,b,x*.55)*ss(0,b,(1-x)*.55)*ss(0,b,y*.33)*ss(0,b,(1-y)*.33);h=m*(.62+.30*(k-.5))+.18*m*(fb(12,12,3)-.5)+.07*(fb(60,60,6,2)-.5)-.12*m*ss(.72,.85,pn(17,17,4));t=.80+.24*(k-.5)*1.2+.12*m-.10*(1-m)+.10*(fb(5,5,9)-.5);return h*.085,t
    if name=='snow':
        h=.4*fb(3,3,1)+.16*np.sin(2*math.pi*(v*7+.9*fb(3,2,5)*1.6))+.05*(fb(70,70,3,2)-.5);return h*.05,.97+.04*(fb(6,6,4)-.5)
    if name=='iron':
        d,g,k=vor(12,12,3,.8);h=.35*d+.05*(fb(50,50,4,2)-.5)-.35*ss(.80,.9,pn(30,30,6));t=.86+.10*(k-.5)-.22*ss(.55,.72,fb(5,5,8));return h*.05,t
    if name=='turf':
        h=np.zeros((N,N));t=np.ones((N,N))
        for q in range(4):
            f=(26,34,41,49)[q];U=u+.02*np.sin(2*math.pi*(v*(3+q)+q));x=fr(U*f);c=np.floor(U*f)%f;k=H(c,q,7);L=fr(v*(7+q)+k*5);w=(1-L)**.7;z=(np.abs(x-.5)<.42*w)*(.25+.75*(1-L)+.3*k);up=z>h;h=np.where(up,z,h);t=np.where(up,.62+.36*(1-L)*.6+.22*k,t)
        h+=.5*fb(4,4,2);return h*.085,t
    if name=='brick':
        x,y,k,r=courses(10,4,6,.5);m=ss(0,.05,x)*ss(0,.05,1-x)*ss(0,.13,y)*ss(0,.13,1-y);h=m*(.6+.25*(k-.5))+.14*(fb(40,40,4,3)-.5);t=.74+.30*(k-.5)*m+.16*m+.18*(1-m);return h*.05,t
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
me=bpy.data.meshes.new('s');M=N+64;ii=(np.arange(M)-32)                    # the sheet carries on past the edge, so light at the border is right
co=np.zeros((M*M,3),np.float32);X,Y=np.meshgrid(ii/N,1-(ii+1)/N);co[:,0]=(X+.5/N).ravel();co[:,1]=(Y+.5/N).ravel()
a=np.arange(M*M).reshape(M,M);q=np.stack([a[1:,:-1],a[1:,1:],a[:-1,1:],a[:-1,:-1]],-1).reshape(-1,4);me.vertices.add(M*M);me.loops.add(q.size);me.polygons.add(len(q));me.vertices.foreach_set('co',co.ravel());me.loops.foreach_set('vertex_index',q.ravel().astype(np.int32));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype=np.int32));me.update(calc_edges=True)
at=me.color_attributes.new('t','FLOAT_COLOR','POINT');ob=bpy.data.objects.new('s',me);sc.collection.objects.link(ob);m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=1;b.inputs['Specular IOR Level'].default_value=0;cn=nt.nodes.new('ShaderNodeVertexColor');cn.layer_name='t';nt.links.new(cn.outputs[0],b.inputs['Base Color']);me.materials.append(m)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));cam.data.type='ORTHO';cam.data.ortho_scale=1;cam.location=(.5,.5,2);sc.collection.objects.link(cam);sc.camera=cam
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=1.5;l.data.angle=.35;l.rotation_euler=(-.75,-.45,0);sc.collection.objects.link(l);w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.62
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.max_bounces=2;sc.cycles.use_denoising=False;sc.render.resolution_x=sc.render.resolution_y=N;sc.view_settings.view_transform='Raw';sc.render.image_settings.file_format='PNG'
P=ROOT+'/tex/surfaces.jpg';A=Image.open(P).convert('RGB') if os.path.exists(P) else Image.new('RGB',(4*N,4*N),(230,)*3);only=sys.argv[1:];RJ=ROOT+'/tools/bark_relief.json';J=json.load(open(RJ)) if os.path.exists(RJ) else {}
for i,n in enumerate(NAMES):
    if only and n not in only:continue
    h,t=S(n);t=np.broadcast_to(t,h.shape)
    if n.startswith('bark'):
        k=48;g=h.reshape(N,N)[::-1];s=N/k;d=np.array([[g[int(y*s):int((y+1)*s),int(x*s):int((x+1)*s)].mean() for x in range(k)] for y in range(k)]);d=(d-d.min())/(d.max()-d.min());J[n]=[int(q*255) for q in d.ravel()]
    ix=ii%N;co[:,2]=h[np.ix_(ix,ix)].ravel();me.vertices.foreach_set('co',co.ravel());c=np.ones((M*M,4),np.float32);c[:,:3]=np.clip(t[np.ix_(ix,ix)].ravel(),.05,1)[:,None];at.data.foreach_set('color',c.ravel());me.update()
    sc.render.filepath='/tmp/_s.png';bpy.ops.render.render(write_still=True);im=np.asarray(Image.open('/tmp/_s.png').convert('L')).astype(np.float32)/255
    im=im*(.84/im.mean());im=np.where(im>.9,.9+(im-.9)*.45,im);A.paste(Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).convert('RGB'),((i%4)*N,i//4*N));print(n,round(float(h.max()-h.min()),3),flush=True)
A.save(P,quality=84);json.dump(J,open(RJ,'w'));A.resize((1024,1024)).save('/tmp/surf.jpg');print(os.path.getsize(P)//1024,'KB')
