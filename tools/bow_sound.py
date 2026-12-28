#!/usr/bin/env python3
"""Elin's bow (Tim, 28 Dec 2026: the old one sounded like a mechanical alarm). No ringing note anywhere: string slaps the arm guard, limbs knock, the arrow hisses away. Then tools/pack.py and PK.v.   python3 tools/bow_sound.py"""
import os,subprocess,numpy as np
from scipy.signal import butter,sosfilt
SR=44100;OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/audio/foley/'
def bp(x,a,b,n=2):return sosfilt(butter(n,[a,min(b,SR*.46)],'band',fs=SR,output='sos'),x)
def lp(x,a,n=2):return sosfilt(butter(n,a,'low',fs=SR,output='sos'),x)
def save(k,y,L):
    h=1323;n=len(y)//h;r=np.sqrt((y[:n*h].reshape(n,-1)**2).mean(1)).max();y=y*min(L/r,.92/np.abs(y).max());subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','80k',OUT+k+'.mp3'],input=y.astype(np.float32).tobytes(),check=True)
def loose(i):
    g=np.random.default_rng(40+i);T=.55;t=np.arange(int(T*SR))/SR;N=lambda:g.normal(size=len(t));y=np.zeros(len(t))
    f=[92,84,99][i];w=6.2832*np.cumsum(f*(1+.55*np.exp(-t*42)))/SR                     # the string: very short, falls in pitch, half noise
    y+=.80*(np.sin(w)+.45*np.sin(2.02*w)+.2*np.sin(3.05*w))*np.exp(-t*30)
    y+=.55*bp(N(),900,3600)/.35*np.exp(-t*150);y+=.42*bp(N(),240,900)/.18*np.exp(-t*62)  # slap, and the wood of the limbs
    a=.012;e=np.where(t>a,(1-np.exp(-(t-a)*120))*np.exp(-(t-a)*13),0);n=N();h=bp(n,2600,7200)*np.exp(-t*9)+bp(n,1100,3000)*(1-np.exp(-t*14));y+=.95*e*h/.45       # the arrow goes: hiss, getting lower
    y+=.10*lp(N(),500)/.1*np.where(t>.03,np.exp(-(t-.03)*22),0);y[-2000:]*=np.linspace(1,0,2000);return y
def draw(i):
    g=np.random.default_rng(60+i);T=.62;t=np.arange(int(T*SR))/SR;y=np.zeros(len(t));p=0      # wood under load: tiny ticks, closer together, dull; and glove on string
    while p<T-.06:
        k=int(p*SR);m=min(len(t)-k,int(.035*SR));tt=np.arange(m)/SR;fr=g.uniform(330,620);y[k:k+m]+=g.uniform(.25,.8)*(np.sin(6.2832*fr*tt)*.5+g.normal(size=m)*.35)*np.exp(-tt*190);p+=g.uniform(.022,.055)*(1.25-.6*p/T)
    y=lp(y,1900);y+=.16*bp(g.normal(size=len(t)),500,2200)*np.sin(np.pi*t/T)**1.4;y*=np.minimum(1,t/.05)*np.minimum(1,(T-t)/.08);return y
for i in range(3):save('bowL%d'%i,loose(i),.21)
for i in range(2):save('bowD%d'%i,draw(i),.045)
