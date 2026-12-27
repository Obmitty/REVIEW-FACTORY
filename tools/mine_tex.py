"""Blender (bpy). Makes tex/mine_c.jpg and tex/mine_n.jpg: the four surfaces of Mission 3 (rock wall, trodden floor, pit timber, old iron), 1024 px each, 2x2, seamless.
Each is a sculpted sheet (a height field on a 1024 mesh) rendered in Cycles from straight above, so hollows are dark because light does not reach them; mine_n = the slopes of the same sheet.
Pale on purpose: the game multiplies them by the colour of whatever wears them.   python3 tools/mine_tex.py [names...]"""
import bpy,sys,os,math
import numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));N=1024;NAMES=['rock','floor','timber','iron']
v,u=np.mgrid[0:N,0:N]/N;v=1-v-1/N
def H(a,b,s):q=np.sin(a*127.1+b*311.7+s*74.7)*43758.5453;return q-np.floor(q)
def pn(fu,fv,s,U=None,V=None):
    x=(u if U is None else U)*fu;y=(v if V is None else V)*fv;X=np.floor(x);Y=np.floor(y);a=x-X;b=y-Y;a=a*a*(3-2*a);b=b*b*(3-2*b)
    h=lambda i,j:H((X+i)%fu,(Y+j)%fv,s);return (h(0,0)*(1-a)+h(1,0)*a)*(1-b)+(h(0,1)*(1-a)+h(1,1)*a)*b
def fb(fu,fv,s,n=5,U=None,V=None):return sum(pn(fu*2**i,fv*2**i,s+i,U,V)*.5**i for i in range(n))/sum(.5**i for i in range(n))
def vor(fu,fv,s,jit=.85,U=None,V=None):
    """distance to the nearest cell, gap to the next, id, and where in the cell (dx,dy)"""
    x=(u if U is None else U)*fu;y=(v if V is None else V)*fv;X=np.floor(x);Y=np.floor(y);D=np.full((5,)+x.shape,9.)
    for i in range(-2,3):
        for j in range(-2,3):
            cx=X+i;cy=Y+j;px=cx+.5+jit*(H(cx%fu,cy%fv,s)-.5);py=cy+.5+jit*(H(cx%fu,cy%fv,s+5)-.5);dx=x-px;dy=y-py;d=np.hypot(dx,dy);k=H(cx%fu,cy%fv,s+9);nr=d<D[0]
            D[1]=np.where(nr,D[0],np.minimum(D[1],d));D[2]=np.where(nr,k,D[2]);D[3]=np.where(nr,dx,D[3]);D[4]=np.where(nr,dy,D[4]);D[0]=np.where(nr,d,D[0])
    return D[0],D[1]-D[0],D[2],D[3],D[4]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));fr=lambda x:x-np.floor(x)
def facet(fu,fv,s,U,V):          # broken faces: every cell is a flat plane leaning its own way
    d,g,k,dx,dy=vor(fu,fv,s,.9,U,V);a=k*6.283*7;return (k-.5)*.5+(dx*np.cos(a)+dy*np.sin(a))*.75,g,k
def mix(a,b,k):return np.array(a)[None,None]*(1-k[...,None])+np.array(b)[None,None]*k[...,None]
def S(n):
    if n=='rock':
        U=u+.10*(fb(4,4,2)-.5)+.035*(fb(14,14,80)-.5);V=v+.10*(fb(4,4,3)-.5)+.035*(fb(14,14,81)-.5);a,g,k=facet(4,5,4,U,V);b,g2,k2=facet(9,13,14,U+.02*(fb(30,30,82)-.5),V+.02*(fb(30,30,83)-.5));c,g3,k3=facet(26,34,24,U,V)
        h=.55*a+.24*b*ss(-.1,.3,a+.3)+.09*c+.35*(fb(3,3,1)-.5)-.05*(1-ss(0,.05,g))*ss(.45,.6,pn(6,6,84))
        st=fr(v*9+.9*fb(3,2,31)+.25*a);h+=.05*ss(0,.12,st)*(1-st)                                            # layers in the stone
        for i in range(34):                                                                                   # strokes of a pick
            x0,y0,w,l=[float(H(i,q,40.)) for q in (1,2,3,4)];an=-.9+.5*(w-.5);x=(u-x0+.5)%1-.5;y=(v-y0+.5)%1-.5;p=x*math.cos(an)+y*math.sin(an);q=-x*math.sin(an)+y*math.cos(an);L=.03+.05*l;m=(1-ss(.7,1,np.abs(p)/L))*(1-ss(.2,1,np.abs(q)/.0075));h-=.10*m
        h+=.05*(fb(48,48,5,4)-.5);t=.62+.10*(k-.5)+.10*(k2-.5)+.06*(k3-.5)+.22*(fb(20,20,6)-.5);C=mix((.92,.87,.83),(.80,.82,.86),ss(.35,.65,fb(3,3,50)))*t[...,None]*1.5
        r=ss(.55,.74,fb(5,4,60))*ss(-.2,.25,h);C=C*(1-.42*r[...,None])+mix((.95,.62,.36),(.80,.46,.26),fb(14,14,62))*(.42*r*(.7+.4*fb(30,30,63)))[...,None];return h*.13,C
    if n=='floor':
        h=.35*fb(3,3,1)+.12*(fb(24,24,2,4)-.5);C0=.70+.22*(fb(10,10,3)-.5);C=mix((.90,.82,.74),(.74,.72,.72),ss(.35,.65,fb(4,4,5)))*C0[...,None]
        for f,s,w,zz in ((7,11,.36,.30),(17,21,.34,.13),(38,31,.33,.06),(70,41,.30,.030)):
            U=u+.35/f*(fb(f*2,f*2,s)-.5)*1.6;V=v+.35/f*(fb(f*2,f*2,s+1)-.5)*1.6;d,g,k,dx,dy=vor(f,f,s,.8,U,V);on=k>(.62 if f==7 else .42);r=w*(.45+.55*fr(k*7.3));a=fr(k*13)*6.283;px=dx*np.cos(a)+dy*np.sin(a);py=-dx*np.sin(a)+dy*np.cos(a);d=np.maximum.reduce([np.abs(px),np.abs(py)*1.35,np.abs(px*.6+py*.9),np.abs(px*.8-py*.75)])*1.12;e=np.clip(1-(d/r)**2.2,0,1)*on;z=zz*(np.minimum(e*1.6,1)*(.55+.45*fr(k*3.1))+.5*(dx*np.cos(a)+dy*np.sin(a))*(e>0));m=ss(.02,.18,e)
            h=h+z*(e>0);tn=.72+.55*(fr(k*5.7)-.5);cc=mix((1.,.95,.90),(.82,.88,.96),fr(k*9.1))*tn[...,None];C=C*(1-m[...,None])+cc*m[...,None];h-=.02*(1-ss(0,.10,np.abs(d-r)))*on*(e<=0)
        return h*.075,C
    if n=='timber':                                                                                          # the grain runs along u
        w=.9*fb(2,3,5)+.12*np.sin(2*math.pi*u);gv=v*13+w*1.5
        for i in range(4):
            q=np.hypot(((u-float(H(i,1,2.))+.5)%1-.5)*.55,((v-float(H(i,2,2.))+.5)%1-.5))/.045;gv=gv+.9*np.exp(-q*q*.6)*np.sign(((v-float(H(i,2,2.))+.5)%1-.5)+1e-6)
        g=fr(gv);r=np.abs(g-.5)*2;h=.40+.16*r+.10*(fb(4,90,6,4)-.5)*2;f=pn(5,170,9);h+=.06*(f-.5);t=.66+.26*r+.14*(f-.5)
        for i in range(4):
            q=np.hypot(((u-float(H(i,1,2.))+.5)%1-.5)*.8,((v-float(H(i,2,2.))+.5)%1-.5))/.030;m=1-ss(.7,1.2,q);h=h*(1-m)+m*(.46+.06*np.cos(q*14));t=t*(1-m)+m*(.40+.10*np.cos(q*14))
        for i in range(9):                                                                                     # splits
            x0,y0,l=[float(H(i,k,7.)) for k in (1,2,3)];x=(u-x0+.5)%1-.5;y=(v-y0+.018*np.sin(u*9+i)*0-.010*np.sin(x*17+i)+.5)%1-.5;L=.10+.26*l;wd=.0055*np.clip(1-(x/L)**2,0,1);m=(np.abs(y)<wd)*1.;h-=.55*ss(0,1,np.clip(1-np.abs(y)/np.maximum(wd,1e-5),0,1))*(wd>0);t*=1-.45*m
        x=fr(u*22+.8*fb(4,4,15));h+=.035*ss(.0,.2,x)*(1-ss(.2,1,x))*ss(.45,.62,pn(4,5,16))                      # adze marks
        C=mix((1.,.86,.68),(.78,.70,.62),ss(.35,.68,fb(3,7,20)))*t[...,None]*1.22;return h*.05,C
    d,g,k,dx,dy=vor(15,15,3,.85);h=.10*np.minimum(d,.6)+.05*(fb(60,60,4,3)-.5);r=ss(.44,.66,fb(5,5,8,6));p=ss(.62,.80,pn(70,70,6))*r;h+=.10*r*(fb(40,40,9,4)-.3)-.12*p
    t=.66+.14*(k-.5)+.18*(fb(80,8,12,3)-.5);C=mix((.86,.90,.95),(.70,.73,.78),fb(6,6,13))*t[...,None]*1.25;C=C*(1-r[...,None])+mix((.74,.50,.36),(.46,.31,.24),fb(26,26,14))*r[...,None]*(.75+.5*fb(50,50,17))[...,None]
    for i in range(26):
        x0,y0,l,a=[float(H(i,q,18.)) for q in (1,2,3,4)];an=(a-.5)*1.2;x=(u-x0+.5)%1-.5;y=(v-y0+.5)%1-.5;P=x*math.cos(an)+y*math.sin(an);q=-x*math.sin(an)+y*math.cos(an);m=(np.abs(P)<.05+.10*l)*(np.abs(q)<.0011);h-=.05*m;C+=.22*m[...,None]
    return h*.05,C
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;me=bpy.data.meshes.new('s');P=48;M=N+2*P;ii=np.arange(M)-P;co=np.zeros((M*M,3),np.float32);X,Y=np.meshgrid(ii/N,1-(ii+1)/N);co[:,0]=(X+.5/N).ravel();co[:,1]=(Y+.5/N).ravel()
a=np.arange(M*M).reshape(M,M);q=np.stack([a[1:,:-1],a[1:,1:],a[:-1,1:],a[:-1,:-1]],-1).reshape(-1,4);me.vertices.add(M*M);me.loops.add(q.size);me.polygons.add(len(q));me.vertices.foreach_set('co',co.ravel());me.loops.foreach_set('vertex_index',q.ravel().astype(np.int32));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype=np.int32));me.update()
at=me.color_attributes.new('t','FLOAT_COLOR','POINT');ob=bpy.data.objects.new('s',me);sc.collection.objects.link(ob);m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=1;b.inputs['Specular IOR Level'].default_value=0;c=nt.nodes.new('ShaderNodeVertexColor');c.layer_name='t';nt.links.new(c.outputs[0],b.inputs['Base Color']);me.materials.append(m)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));cam.data.type='ORTHO';cam.data.ortho_scale=1;cam.location=(.5,.5,2);sc.collection.objects.link(cam);sc.camera=cam
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=.7;l.data.angle=.9;l.rotation_euler=(-.45,-.25,0);sc.collection.objects.link(l);w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.max_bounces=2;sc.cycles.use_denoising=False;sc.render.resolution_x=sc.render.resolution_y=N;sc.view_settings.view_transform='Raw';sc.render.image_settings.file_format='PNG'
PC,PN=ROOT+'/tex/mine_c.jpg',ROOT+'/tex/mine_n.jpg';A=Image.open(PC).convert('RGB') if os.path.exists(PC) else Image.new('RGB',(2*N,2*N));B=Image.open(PN).convert('RGB') if os.path.exists(PN) else Image.new('RGB',(2*N,2*N));only=sys.argv[1:]
for i,n in enumerate(NAMES):
    if only and n not in only:continue
    h,C=S(n);ix=ii%N;co[:,2]=h[np.ix_(ix,ix)].ravel();me.vertices.foreach_set('co',co.ravel());c=np.ones((M*M,4),np.float32);c[:,:3]=np.clip(C[np.ix_(ix,ix)].reshape(-1,3),.02,1);at.data.foreach_set('color',c.ravel());me.update()
    sc.render.filepath='/tmp/_m.png';bpy.ops.render.render(write_still=True);im=np.asarray(Image.open('/tmp/_m.png').convert('RGB')).astype(np.float32)/255;im=im*(.66/im.mean());im=np.where(im>.88,.88+(im-.88)*.4,im);box=((i%2)*N,i//2*N);A.paste(Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)),box)
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*N/2;gy=(np.roll(h,1,0)-np.roll(h,-1,0))*N/2;k=1/np.sqrt(1+gx*gx+gy*gy);nm=np.stack([-gx*k,-gy*k,k],-1)*.5+.5;B.paste(Image.fromarray((nm*255).astype(np.uint8)),box);print(n,round(float(h.max()-h.min()),3),float(np.abs(gx).mean()),flush=True)
A.save(PC,quality=86);B.save(PN,quality=88);print(os.path.getsize(PC)//1024,os.path.getsize(PN)//1024,'KB');q=Image.new('RGB',(2000,1000));q.paste(A.resize((1000,1000)),(0,0));q.paste(B.resize((1000,1000)),(1000,0));q.save('/tmp/mine.jpg')
