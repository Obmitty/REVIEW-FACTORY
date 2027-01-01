"""All wood and bark pictures, out of photographs of real wood (Poly Haven, CC0; Tim, 1 Jan 2027: wood must look like real wood).
   python3 tools/wood.py PHOTODIR        PHOTODIR holds <name>_diff2k.jpg and <name>_disp2k.png, rough_wood_nor.png
Writes the wood places of: the picture inside index.html (TXIMG: plank, wood), tex/surfaces.jpg (barkoak barkpine barkbirch barkring beam), tex/mine_c.jpg + mine_n.jpg (timber), and BARKR (relief of the barks).
The game multiplies these with the colour of the thing, so they are pale: brightness of the photo round a fixed mean, and only part of its colour. Do not run tools/surfaces.py for these names again."""
import sys,os,io,json,base64,re
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
D=sys.argv[1];R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));N=512
L=lambda p:np.asarray(Image.open(os.path.join(D,p)).convert('RGB')).astype(np.float64)/255
def wrapx(a,w,o):                                            # w wide piece from x=o, its end blended into what lies before its start
    b=int(w*.16);p=a[:,o:o+w].copy();k=(np.arange(b)/b)[None,:,None];k=k*k*(3-2*k);p[:,-b:]=p[:,-b:]*(1-k)+a[:,o-b:o]*k;return p
def wrapy(a,h,o):return np.swapaxes(wrapx(np.swapaxes(a,0,1),h,o),0,1)
def tone(a,mean=.80,con=1.,chroma=.45,flat=.12,lo=.10):
    a=np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((N,N),Image.LANCZOS)).astype(np.float64)/255
    l=a@np.array([.299,.587,.114]);big=G(l,N*flat,mode='wrap');d=l/(big*.75+l.mean()*.25);d=np.maximum(d,1e-3)**con;d=d/d.mean()*mean;d=np.where(d>.9,.9+(d-.9)*.35,d)
    c=a/(l[...,None]+1e-3);c=c/c.reshape(-1,3).mean(0);c=1+(c-1)*chroma;return np.clip(d[...,None]*c,lo,1)
img=lambda t:Image.fromarray((t*255+.5).astype(np.uint8))
A=L('weathered_brown_planks_diff2k.jpg');dark=(A@np.ones(3)).mean(1);print('rows',A.shape)
def gaps(d,n):                                               # rows darker than their neighbourhood = the gaps between boards
    q=d/G(d,30,mode='wrap');o=[]
    for i in np.argsort(q):
        if all(min(abs(i-j),len(d)-abs(i-j))>60 for j in o):o.append(int(i))
        if len(o)>=n:break
    return sorted(o)
g=gaps(dark,14);print('boards',g);T={}
i0=g[1];i1=min(g,key=lambda y:abs(y-(i0+1000)));T['plank']=tone(wrapx(A[i0:i1],1100,500),.84,1.1,.42)
B=L('brown_planks_03_diff2k.jpg');g=gaps((B@np.ones(3)).mean(0),10);print('boards',g);j0=g[1];j1=min(g,key=lambda y:abs(y-(j0+1100)));T['wood']=tone(wrapy(B[:,j0:j1],1200,500),.80,1.05,.5)
W=L('rough_wood_diff2k.jpg');T['beam']=tone(W,.82,1.25,.45)
K=L('bark_willow_02_diff2k.jpg');T['barkoak']=tone(K,.78,1.35,.5)
T['barkpine']=tone(L('pine_bark_diff2k.jpg'),.80,1.5,.38)
Q=L('sakura_bark_diff2k.jpg');T['barkring']=tone(Q,.80,1.3,.5)
s=open(R+'/index.html',encoding='utf8').read()
# birch: white skin from the sakura photo, the dark marks of the sculpted one over it
S=R+'/tex/surfaces.jpg';sf=Image.open(S).convert('RGB');rs=np.random.RandomState(5);yy,xx=np.mgrid[0:N,0:N]/N;nz=G(rs.rand(N,N),1.2,mode='wrap');nz=(nz-nz.mean())/nz.std();nb=G(rs.rand(N,N),(3,14),mode='wrap');nb=(nb-nb.mean())/nb.std();mk=np.zeros((N,N))
for i in range(95):                                          # the cross marks of birch: thin, level, pointed at both ends, torn
    a,b=rs.rand(2);w=.012+.10*rs.rand()**3;q=.0016+.0035*rs.rand();dx=(xx-a+.5)%1-.5;dy=(yy-b+.5+.004*np.sin(dx*25+i))%1-.5;u=np.abs(dx)/w;mk=np.maximum(mk,np.clip(1.25-np.abs(dy)/(q*np.sqrt(np.clip(1-u*u,0,1))+1e-5)+.22*nz,0,1)*(u<1)*(.55+.45*rs.rand()))
for a,b,w,h in [(.3,.27,.085,.030),(.78,.7,.06,.024),(.55,.93,.045,.018)]:      # old branch scars: a dark eye under a brow
    dx=((xx-a+.5)%1-.5)/w;dy=((yy-b+.5)%1-.5)/h;r=np.hypot(dx,dy+.8*dx*dx);mk=np.maximum(mk,np.clip(1.5-1.35*r+.30*nz+.25*nb,0,1)*.95)
d=tone(Q,.92,.6,.2);T['barkbirch']=np.clip(d*(1-.86*G(mk,.6,mode='wrap'))[...,None]*(1-.05*np.clip(nb,0,2))[...,None],.06,1)
for n,(x,y) in {'barkoak':(0,0),'barkpine':(1,0),'barkbirch':(2,0),'barkring':(3,0),'beam':(2,2)}.items():sf.paste(img(T[n]),(x*N,y*N))
sf.save(S,quality=88)
a="TXIMG='data:image/jpeg;base64,";i=s.index(a)+len(a);j=s.index("'",i);im=Image.open(D+'/tx_orig.png').convert('RGB');im.paste(img(T['plank']),(2*N,0));im.paste(img(T['wood']),(3*N,0));o=io.BytesIO();im.save(o,'JPEG',quality=90);s=s[:i]+base64.b64encode(o.getvalue()).decode()+s[j:];print('TXIMG',len(o.getvalue())//1024,'KB')
# relief of the barks, 48x48, the picture's own height
J=json.load(open(R+'/tools/bark_relief.json'))
for n,f in {'barkoak':'bark_willow_02','barkpine':'pine_bark','barkring':'sakura_bark'}.items():
    h=np.asarray(Image.open(f'{D}/{f}_disp2k.png')).astype(np.float64);h=h if h.ndim==2 else h.mean(2);k=48;q=h.shape[0]//k;h=h[:q*k,:q*k].reshape(k,q,k,q).mean((1,3))[::-1];lo,hi=np.percentile(h,[1,99]);J[n]=[int(v*255) for v in np.clip((h-lo)/(hi-lo),0,1).ravel()]
    s,c=re.subn(n+r":'[A-Za-z0-9+/=]+'",lambda m:n+":'"+base64.b64encode(bytes(J[n])).decode()+"'",s);assert c==1,(n,c)
json.dump(J,open(R+'/tools/bark_relief.json','w'));open(R+'/index.html','w',encoding='utf8').write(s)
# the mine's timber: grain along x
P=R+'/tex/mine_c.jpg';m=Image.open(P).convert('RGB');H=m.size[0]//2;q=np.rot90(W);l=q@np.array([.299,.587,.114]);l=l/(G(l,200,mode='wrap')*.6+l.mean()*.4);c=q/(l[...,None]+1e-3);c/=c.reshape(-1,3).mean(0)
t=np.clip(np.array([.80,.69,.53])*(l**1.15)[...,None]*(1+(c-1)*.5),.03,1);m.paste(img(t).resize((H,H),Image.LANCZOS),(0,H));m.save(P,quality=88)
P=R+'/tex/mine_n.jpg';m=Image.open(P).convert('RGB');n=np.asarray(Image.open(D+'/rough_wood_nor.png').convert('RGB')).astype(np.float64)/127.5-1;n=np.rot90(n);n=np.stack([-n[...,1],n[...,0],n[...,2]],-1);m.paste(img(n*.5+.5).resize((H,H),Image.LANCZOS),(0,H));m.save(P,quality=90)
v=Image.new('RGB',(1600,800))
for k,n in enumerate(['plank','wood','beam','barkoak','barkpine','barkbirch','barkring']):v.paste(img(T[n]).resize((400,400)),(k%4*400,k//4*400))
v.paste(Image.open(R+'/tex/mine_c.jpg').crop((0,H,H,2*H)).resize((400,400)),(1200,400));v.save(D+'/wood.jpg')
