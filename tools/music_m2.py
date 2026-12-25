#!/usr/bin/env python3
"""Original music for Mission 2, synthesised from scratch (numpy only, no samples): music/saltmarsh.mp3 (calm, coastal, 60 bpm) and music/tower.mp3 (tense drone). Both loop."""
import numpy as np,subprocess,os
SR=32000;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));rng=np.random.default_rng(4)
hz=lambda m:440*2**((m-69)/12)
def add(B,x,t,g,pan):
    i=int(t*SR);n=B.shape[1];ix=(np.arange(len(x))+i)%n   # wraps, so the loop has no seam
    np.add.at(B[0],ix,x*g*np.cos(pan));np.add.at(B[1],ix,x*g*np.sin(pan))
def harp(m,d=4.5):
    f=hz(m);t=np.arange(int(d*SR))/SR;x=sum(np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*(.9+.75*k))*(.9**k)/k**1.25 for k in range(1,9));return x*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.3)
def pad(m,d,a=2.6):
    t=np.arange(int(d*SR))/SR;x=0
    for c in (-5,-1.5,2,6):
        f=hz(m)*2**(c/1200);p=rng.random()*6.28
        for k in range(1,7):x=x+np.sin(2*np.pi*f*k*t+p*k)/k**2.1
    e=np.minimum(1,t/a)*np.minimum(1,(d-t)/a);return x/4*np.sin(e*np.pi/2)**2
def flute(m,d):
    t=np.arange(int(d*SR))/SR;v=1+.0035*np.sin(2*np.pi*4.6*t)*np.minimum(1,t/1.0);ph=2*np.pi*hz(m)*np.cumsum(v)/SR;n=rng.normal(0,1,len(t));n=np.convolve(n,np.ones(12)/12,'same')
    e=np.minimum(1,t/.22)*np.minimum(1,(d-t)/.5);return (np.sin(ph)+.22*np.sin(2*ph)+.07*np.sin(3*ph)+.05*n)*e
def verb(B,sec,wet,lp):
    n=int(sec*SR);out=np.zeros_like(B)
    for c in (0,1):
        h=rng.normal(0,1,n)*np.exp(-np.arange(n)/SR*6.9/sec);H=np.fft.rfft(h,B.shape[1]);f=np.fft.rfftfreq(B.shape[1],1/SR);H/=1+(f/lp)**2
        out[c]=np.fft.irfft(np.fft.rfft(B[c])*H,B.shape[1])          # circular: tail wraps too
    return B+out/np.abs(out).max()*np.abs(B).max()*wet
def save(B,name,db):
    B=B/np.sqrt((B**2).mean())*10**(db/20);B=np.tanh(B*1.0);p=(np.clip(B.T,-1,1)*32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-c:a','libmp3lame','-b:a','96k',f'{ROOT}/music/{name}.mp3'],input=p,check=True)
# --- Saltmarsh: 16 bars of 4 at 60 bpm, slow chords, a few plucked notes, a flute that mostly rests
B=np.zeros((2,64*SR))
CH=[[50,57,62,66],[43,55,62,66],[47,54,62,66],[45,57,61,64],[50,57,62,69],[43,55,59,66],[52,55,59,62],[45,52,57,62]]
for i in range(8):
    for k,m in enumerate(CH[i]):add(B,pad(m+(12 if k else 0),10.4),i*8,.075 if k else .11,.5+.18*k)
AR=[(0,62),(1.5,69),(3,74),(4.5,78),(6,76)],[(0,55),(2,66),(3.5,71),(5.5,74)],[(0,59),(1.5,66),(3,74),(5,73)],[(0,57),(2,64),(4,69),(6.5,73)],[(0,62),(1.5,69),(3,78),(4.5,81),(6,78)],[(0,55),(2,67),(4,74)],[(0,52),(1.5,67),(3,71),(5,74),(6.5,79)],[(0,57),(3,69),(5,76)]
for i,b in enumerate(AR):
    for q,m in b:add(B,harp(m),i*8+q+rng.normal(0,.012),.17+.03*rng.random(),.55+.45*rng.random())
for t,m,d in [(9,81,2.6),(11.7,78,1.4),(13.2,76,2.6),(26,73,1.4),(27.5,74,1.4),(29,69,3.0),(41,83,2.4),(43.5,81,1.4),(45,78,2.8),(58,74,1.4),(59.5,76,1.4),(61,74,3.0)]:add(B,flute(m-12,d),t,.10,.7)
save(verb(B,3.2,.55,2600),'saltmarsh',-23)
# --- the tower: low beating drone, a slow pulse, metal far away
B=np.zeros((2,48*SR));t=np.arange(48*SR)/SR
for f,g in [(36.6875,.5),(36.875,.4),(73.5,.24),(73.8125,.2),(110.1875,.10),(116.5625,.09),(174.625,.03)]:
    e=.62+.38*np.sin(2*np.pi*t*(2 if f<80 else 3)/48+f);x=np.sin(2*np.pi*f*t)*g*e;B[0]+=x;B[1]+=np.roll(x,190)
for i in range(16):
    for o,g in ((0,.5),(.34,.3)):
        u=np.arange(int(.7*SR))/SR;add(B,np.sin(2*np.pi*(44*u+3*(1-np.exp(-u*16))))*np.exp(-u*6.5),i*3+o,g,.785)
for t0,f0 in [(5,311),(13.5,233),(22,349),(30.5,246),(39,294)]:
    u=np.arange(int(7*SR))/SR;x=sum(np.sin(2*np.pi*f0*r*u+r)*np.exp(-u*d) for r,d in ((1,.55),(1.47,.7),(2.09,.9),(2.56,1.2)))*np.minimum(1,u/1.6)*np.minimum(1,(7-u)/1);add(B,x,t0,.035,.3+rng.random())
save(verb(B,4.5,.5,1500),'tower',-23)
