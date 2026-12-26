"""Cuts the short real sounds in audio/foley/ (27 Dec 2026). Breaths and shock grunts: Corin's voice (Puck). Steps: Kenney "Impact Sounds" (CC0). Leaves: "Different steps" by TinyWorlds, OpenGameArt (CC0).
python3 tools/foley.py breaths.wav shock.wav <folder with grass0-4 snow0-4 wood0-4 concrete0-4 leaves01-02 .ogg>
The cut points below belong to those two recordings: list the pieces of a new one first, then change them."""
import sys,os,subprocess,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/audio/foley/';os.makedirs(R,exist_ok=True);SR=44100
def load(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
def put(n,y,peak,fi=.006,fo=.05,af='anull'):
    y=y.astype(float).copy();a=max(1,int(fi*SR));b=max(1,int(fo*SR));y[:a]*=np.linspace(0,1,a);y[-b:]*=np.linspace(1,0,b);y*=peak/np.abs(y).max()
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',af,'-b:a','80k',R+n+'.mp3'],input=y.astype(np.float32).tobytes(),check=True)
br,sh,K=load(sys.argv[1]),load(sys.argv[2]),sys.argv[3]
cut=lambda x,a,b:x[int(a*SR):int(b*SR)]
for i,(a,b) in enumerate(((9.38,9.58),(11.38,11.60),(18.14,18.35))):put('in%d'%i,cut(br,a,b),.5,.03,.05,'lowpass=f=5200')
for i,(a,b) in enumerate(((7.60,7.99),(16.41,16.79),(18.99,19.35),(20.66,21.02))):put('out%d'%i,cut(br,a,b),.5,.03,.10,'lowpass=f=4600')
for i,(a,b) in enumerate(((3.92,4.66),(12.10,12.60))):put('gasp%d'%i,cut(br,a,b),.7,.01,.10)
SHK=((0,1.72),(4.78,6.35),(10.55,11.68))
for i,(a,b) in enumerate(SHK):put('shock%d'%i,cut(sh,a,b),.8,.004,.06)
for k,s,af in(('grass','grass','lowpass=f=3600'),('snow','snow','lowpass=f=4200'),('wood','wood','anull'),('stone','concrete','anull')):
    for i in range(5):put('%s%d'%(k,i),load('%s/%s%d.ogg'%(K,s,i)),.7,.002,.03,af)
for i in(0,1):put('leaf%d'%i,load('%s/leaves0%d.ogg'%(K,i+1)),.6,.004,.05,'lowpass=f=3000,highpass=f=180')   # the hiss above 3 kHz is what sounds like paper
