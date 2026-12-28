#!/usr/bin/env python3
"""The game's sound effects, cut and layered from public-domain (CC0) recordings (27 Dec 2026). Sources are listed in CREDITS.md.
python3 tools/sounds.py SRC [kind ...]    SRC = folder with one folder per pack; writes audio/foley/<kind><n>.mp3 and tools/sounds.json (kind -> how many).
A layer = 'file' or ('file',{a,b seconds to cut, r speed, g gain, lp, hp, at seconds later, fi, fo fades}). A variant = one layer or a list of them."""
import sys,os,json,subprocess,numpy as np
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
SR=44100;SRC=sys.argv[1];ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));OUT=ROOT+'/audio/foley/'
IDX={}
for d,_,F in os.walk(SRC):
    if '__MACOSX' in d:continue
    for f in F:
        if f.startswith('._') or not f.lower().endswith(('.ogg','.wav','.flac','.mp3')):continue
        k=f.split('.mp3')[0] if '.mp3.' in f else os.path.splitext(f)[0]
        k=k.replace('sfx100v2_','s_').replace('bfh1_','b_');p=d+'/'+f
        pack=os.path.relpath(p,SRC).split(os.sep)[0]
        for q in (k,pack[:12]+'/'+k):IDX.setdefault(q,p)
RAW={}
def raw(k):
    if k not in RAW:RAW[k]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',IDX[k],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
    return RAW[k]
flt=lambda x,f,t:sosfilt(butter(3,min(f,SR*.48),t,fs=SR,output='sos'),x)
def lay(L):
    k,o=(L,{}) if isinstance(L,str) else L
    x=raw(k) if not isinstance(k,np.ndarray) else k
    x=x[int(o.get('a',0)*SR):int(o['b']*SR) if 'b' in o else None].astype(float)
    pk=np.abs(x).max()
    on=np.where(np.abs(x)>pk*.03)[0];x=x[max(0,on[0]-60):]
    r=o.get('r',1)
    if r!=1:n=int(len(x)/r);x=np.interp(np.arange(n)*r,np.arange(len(x)),x)
    if 'lp' in o:x=flt(x,o['lp'],'low')
    if 'hp' in o:x=flt(x,o['hp'],'high')
    x=x/np.abs(x).max();n=int(o.get('fi',.002)*SR);x[:n]*=np.linspace(0,1,n);n=min(len(x)-1,int(o.get('fo',.03)*SR));x[-n:]*=np.linspace(1,0,n)**2
    return x*o.get('g',1),int(o.get('at',0)*SR)
def loud(x):
    h=int(.03*SR);n=max(1,len(x)//h);return np.sqrt((x[:n*h].reshape(n,-1)**2).mean(1)).max() if len(x)>=h else np.sqrt((x**2).mean())
def mix(V,L=.24,rev=0):
    if not isinstance(V,list):V=[V]
    P=[lay(q) for q in V];n=max(len(x)+a for x,a in P);y=np.zeros(n)
    for x,a in P:y[a:a+len(x)]+=x
    if rev:
        rg=np.random.default_rng(3);t=np.arange(int(rev*SR))/SR;ir=rg.normal(size=len(t))*np.exp(-t*6.9/rev);ir=flt(ir,4200,'low');ir/=np.sqrt((ir**2).sum());w=fftconvolve(y,ir);y=np.pad(y,(0,len(w)-len(y)))+.5*w
    e=np.abs(y);th=e.max()*.006;q=np.where(e>th)[0][-1];y=y[:q+200];f=min(len(y)-1,900);y[-f:]*=np.linspace(1,0,f)
    y*=min(L/loud(y),.93/np.abs(y).max());return y
def save(name,y,br='72k'):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a',br,OUT+name+'.mp3'],input=y.astype(np.float32).tobytes(),check=True)
R_=np.random.default_rng(11)
# struck metal: partials that beat a little and die away one after the other, with the knock of the hammer on top
def bell(f,T,par,seed=1,knock=.35):
    g=np.random.default_rng(seed);t=np.arange(int(T*SR))/SR;y=np.zeros(len(t))
    for m,a,d in par:
        for s in (-1,1):y+=a*.5*np.sin(6.2832*f*m*(1+s*.0009*g.uniform(.4,1.4))*t+g.uniform(0,6.28))*np.exp(-t*6.9/(T*d))
    k=flt(g.normal(size=len(t)),min(f*14,9000),'low')*np.exp(-t*90);y=y/np.abs(y).max()+knock*k/np.abs(k).max();y[:30]*=np.linspace(0,1,30);return y
BIG=[(.5,.8,1),(1,.7,.85),(1.19,.55,.7),(1.5,.35,.55),(2,.7,.5),(2.51,.25,.3),(2.67,.22,.28),(3.01,.28,.25),(4.17,.2,.16),(5.43,.14,.1),(6.8,.09,.07)]
SML=[(1,1,1),(2.76,.55,.5),(5.4,.3,.25),(8.93,.14,.12)]     # a free metal bar (celesta, glockenspiel)
def bar(f,T=1.3,b=1):return bell(f,T,[(m,a*(b if i else 1),d) for i,(m,a,d) in enumerate(SML)],int(f),.10)
def tune(N,T=1.5,b=.8):# N = [(note Hz, at, gain)]
    y=np.zeros(int((max(a for _,a,_ in N)+T)*SR)+10)
    for f,a,g in N:x=bar(f,T,b)*g;i=int(a*SR);y[i:i+len(x)]+=x
    return y
def pluck(f,T,damp=.994,seed=2):
    n=int(SR/f);b=np.random.default_rng(seed).normal(size=n);y=np.zeros(int(T*SR));y[:n]=b
    for i in range(n,len(y)):y[i]=damp*.5*(y[i-n]+y[i-n-1] if i>n else y[i-n])
    return y
S=lambda n,**o:(n,o)
seq=lambda f,L,**o:[(f%i,o) if o else f%i for i in L]
K={
 # blades and blows
 'swing':(seq('swosh-%02d',[14,16,17,19,20,22],r=1.05),.16),
 'swingH':([[S('swosh-32',r=.75,a=.5)],[S('swosh-35',r=.72,a=.25)],[S('swosh-41',r=.70,a=.3)]],.2),
 'blade':([S('sword.%d'%i,lp=9000) for i in (1,2,3,7,10)],.15),
 'clash':([[S('sword_clash.%d'%i),S('impactMetal_heavy_00%d'%j,g=.55,lp=3500)] for i,j in ((2,0),(3,1),(5,2),(7,3),(8,4))],.24),
 'clashBig':([[S('sword_clash.6'),S('sword_clash.9',r=.7,g=.8,at=.01),S('impactBell_heavy_000',r=.7,g=.35),S('impactMetal_heavy_002',r=.6,g=.8)]],.27),
 'draw':(['drawKnife1','drawKnife2','drawKnife3'],.12),
 'hit':([[S('hit%02d'%i),S('impactPunch_medium_00%d'%j,g=.6)] for i,j in ((4,0),(11,1),(12,2),(16,3),(23,4),(31,0))],.24),
 'hitH':([[S('hit%02d'%i,r=.85),S('impactPunch_heavy_00%d'%j,g=.9,r=.85)] for i,j in ((7,0),(24,1),(26,2),(33,3))],.27),
 'block':([S('impact.%d'%i) for i in (1,2,5,6,7,8)],.24),
 'metal':([S('impactMetal_medium_00%d'%i) for i in range(5)],.2),
 'metalH':([[S('impactMetal_heavy_00%d'%i,r=.8),S('impactPlate_heavy_00%d'%i,g=.6,r=.8)] for i in range(5)],.26),
 'metalF':([[S('b_metal_falling_01'),S('impactMetal_heavy_001',r=.7)],[S('b_metal_falling_02',r=.8),S('impactMetal_heavy_003',r=.75),S('chain_03',g=.4,at=.1)]],.26),
 'anvil':([bell(1180,1.0,[(1,.8,1),(2.73,.6,.5),(4.1,.4,.3),(5.2,.3,.2)],i,.5) for i in (3,4,5)],.17),
 'chain':(['chain_01','chain_02','chain_03'],.13),
 'latch':(['metalLatch','lock_01','lock_03'],.16),
 'click':([S('metalClick'),S('lock_02'),S('s_switch_01')],.13),
 # glass
 'gtick':([S('b_glass_hit_01'),S('b_glass_hit_02'),S('impactGlass_light_000'),S('impactGlass_light_002'),S('impactGlass_light_004')],.17),
 'gcrack':([[S('b_glass_breaking_0%d'%i),S('b_glass_breaking_0%d'%j,r=.62,g=.8),S('crack0%d'%c,g=.35,a=.1,b=1.0)] for i,j,c in ((1,2,1),(3,5,5),(2,4,6),(5,1,8))],.25),
 'gfall':([S('b_glass_falling_0%d'%i) for i in (1,2,3,4)],.12),
 'gburst':([[S('b_glass_breaking_06'),S('b_glass_breaking_03',r=.5,g=.9),S('b_glass_breaking_04',r=.75,at=.05),S('b_glass_falling_02',at=.35,g=.6),S('b_glass_falling_04',at=.62,g=.45,r=.85),S('b_glass_falling_01',at=.95,g=.35),S('impactGlass_heavy_001',r=.6),S('bang_03',g=.9,r=.6,lp=700)],
            [S('b_glass_breaking_04',r=.6),S('b_glass_breaking_02'),S('b_glass_breaking_05',r=.45,g=.9),S('b_glass_falling_04',at=.30,g=.6),S('b_glass_falling_02',at=.7,g=.4,r=.9),S('impactGlass_heavy_003',r=.55),S('bang_01',g=.9,r=.55,lp=700)]],.28,1.4),
 # stone and earth
 'rock':([S('b_rock_breaking_01'),S('b_rock_breaking_03'),S('b_rock_falling_02'),S('stones_01'),S('b_rock_falling_08')],.2),
 'rockH':([[S('b_rock_breaking_01',r=.62),S('impactMining_00%d'%i,g=.7,r=.7),S('b_hit_02',g=.9,r=.8),S('stones_0%d'%(1+i),g=.35,at=.09)] for i in range(3)],.28),
 'rocks':([S('stones_02'),S('stones_03'),S('b_rock_falling_01'),S('b_rock_falling_03')],.16),
 'cavein':([[S('cave_in_-_starninjas_0',r=.8),S('bang_03',r=.45,lp=400,g=.8,at=.2)],[S('cave_in_-_starninjas_0',a=1.2,r=.65),S('b_rock_breaking_02',r=.6)]],.27),
 'rumble':([S('cave_in_-_starninjas_0',r=.35,lp=260,fi=.5,fo=2),S('cave_in_-_starninjas_0',a=1.3,r=.30,lp=220,fi=.4,fo=2)],.24),
 'stomp':([[S('stomp_01',r=.9),S('impactSoft_heavy_00%d'%i,r=.6),S('stones_04',g=.25,at=.03,r=.8)] for i in range(3)],.27),
 'land':([[S('impactSoft_heavy_00%d'%i,r=.9),S('step_lth%s'%l,g=.7,r=.9)] for i,l in ((0,'1'),(1,'2'),(2,'33'),(3,'4'))],.2),
 'bomb':([[S('bang_03',r=.7),S('cannon_01',r=.6,g=.9),S('spell_fire_01',g=.5,r=.7,at=.05)],[S('bang_01',r=.6),S('cannon_04',r=.6),S('spell_fire_02',g=.5,r=.7,at=.04)]],.29),
 # wood
 'woodK':([S('impactWood_medium_00%d'%i) for i in range(5)],.18),
 'woodH':([[S('impactWood_heavy_00%d'%i),S('impactwood14',a=.1,b=.6,g=.6,r=1+.04*i)] for i in range(4)],.23),
 'plank':([S('impactPlank_medium_00%d'%i) for i in range(5)],.2),
 'chop':([[S('chop'),S('impactwood13',a=.12,b=.75,g=.8,r=1+.06*i),S('b_wood_breaking_0%d'%(i+1),g=.5,at=.015)] for i in range(4)],.25),
 'crackW':([S('crack05',a=.28,b=1.1),S('crack01',a=.17,b=1.1),S('crack09',a=.27,b=.9),S('b_wood_breaking_03')],.22),
 'smashW':([[S('crack07',b=.8),S('impactwood23',a=.1,b=1.2,g=.8),S('b_wood_falling_01',at=.1,g=.5)],[S('crack10',a=.14,b=.9),S('impactwood15',a=.1,b=1.2,g=.8),S('b_wood_falling_02',at=.12,g=.5)]],.25),
 'treefall':([[S('crack03',a=.15,b=2.2,g=.7),S('impactwood04',a=1.3,b=2.6,r=.7,at=.25),S('rustle08',g=.6,r=.7,at=.1),S('stomp_01',r=.6,at=.32,g=1),S('b_hit_02',r=.6,at=.32)]],.28),
 'creak':([S('creak1'),S('creak2'),S('creak3'),S('tree_creak_0',a=2.7,b=4.7)],.12),
 'door':([S('doorOpen_1'),S('doorOpen_2')],.16),
 'chest':([[S('metalLatch'),S('creak3',at=.18,g=.8),S('doorOpen_2',at=.25,g=.5)]],.18),
 # cloth, leather, paper, food
 'cloth':(['cloth1','cloth2','cloth3','cloth4'],.10),
 'leather':(['dropLeather','handleSmallLeather','handleSmallLeather2','beltHandle1'],.11),
 'paper':(['bookFlip1','bookFlip2','bookFlip3'],.10),
 'bite':(['eat_01','eat_04','eat_03'],.14),
 'coin':(['handleCoins','handleCoins2'],.13),
 # water (28 Dec 2026: Tim: swimming "sounds like crunching crisps". The old splashes were all hiss at 3,500-5,500 Hz in sharp ticks. These are hands and bodies in real water, most of it below 1,500 Hz; tops kept soft on purpose)
 'splS':([[('drowning_0',dict(a=1.12,b=1.75,lp=3200,fi=.02,fo=.22)),('swim',dict(a=.98,b=1.55,g=.45,lp=2600,fi=.02,fo=.2))],
          [('drowning_0',dict(a=4.32,b=4.92,lp=3200,fi=.03,fo=.22)),('splash1_0',dict(a=1.28,b=1.75,g=.35,lp=2600,fo=.2))],
          [('drowning_0',dict(a=3.18,b=3.72,lp=3200,fi=.03,fo=.22)),('water',dict(g=.5,r=.8,lp=2600,fo=.1))],
          [('swim',dict(a=.98,b=1.75,lp=3000,fi=.02,fo=.25)),('drowning_0',dict(a=.75,b=1.3,g=.4,lp=2600,fi=.05,fo=.2))],
          [('splash1_0',dict(a=1.28,b=1.95,r=.85,lp=2800,fi=.01,fo=.25)),('drowning_0',dict(a=3.55,b=4.0,g=.6,at=.08,lp=2600,fi=.03,fo=.2))]],.13),
 'splM':([[('splash1_0',dict(a=1.2,b=2.4,lp=4200,fo=.4)),('drowning_0',dict(a=1.12,b=1.9,g=.6,r=.85,at=.03,lp=3000,fi=.02,fo=.3))],
          [('splash2_0',dict(a=1.35,b=2.2,r=.8,lp=3600,fo=.35)),('drowning_0',dict(a=4.32,b=5.0,g=.8,r=.8,lp=3000,fi=.02,fo=.3))],
          [('milk_carton_spill_0',dict(r=.9,lp=3600,fo=.3)),('drowning_0',dict(a=3.18,b=3.9,g=.7,at=.05,lp=3000,fi=.03,fo=.3))],
          [('splash1_0',dict(a=1.2,b=2.4,r=.78,lp=3800,fo=.4)),('swim',dict(a=.98,b=1.8,g=.7,at=.06,lp=2800,fi=.03,fo=.3))]],.2),
 'splB':([[('splash1_0',dict(a=1.2,b=2.6,r=.62,lp=4200,fo=.6)),('milk_carton_spill_0',dict(r=.7,g=.9,lp=3600,fo=.4)),('drowning_0',dict(a=4.2,b=5.2,r=.75,g=.7,at=.18,lp=3000,fi=.05,fo=.5))],
          [('splash2_0',dict(a=1.35,b=2.4,r=.58,lp=3800,fo=.5)),('milk_carton_spill_0',dict(r=.62,g=.9,lp=3400,fo=.4)),('swim',dict(a=.9,b=1.9,r=.75,g=.7,at=.16,lp=3000,fi=.05,fo=.5))]],.26),
 'bubble':(['bubble_01','bubble_02','bubble_03'],.12),
 'wave':([[S('wave_01_cc0-18363__jasinski__alkaibeach'),S('splash_11',at=1.0,g=.4,r=.8)],[S('wave_04_cc0-18363__jasinski__alkaibeach'),S('splash_07',at=.5,g=.4,r=.8)]],.24),
 # fire, air, sky
 'fireball':([S('spell_fire_0%d'%i) for i in (1,2,4)],.2),
 'gust':([S('swosh-28',r=.45,fi=.05),S('swosh-31',r=.42,fi=.05),S('wind_woosh_loop',a=.4,b=2.4,fi=.4,fo=.8)],.18),
 'gas':([S('s_air_01'),S('s_air_02')],.15),
 'spark':([S('shot_02',hp=1800,r=1.3),S('shot_03',hp=1800,r=1.5),S('s_metal_hit_02',hp=2500),S('b_glass_hit_02',hp=3500,r=1.6)],.15),
 'thunder':([[S('s_thunder_01',a=.7)],[S('s_thunder_01',a=.7,r=.75),S('bang_06',r=.35,g=.6,lp=900)]],.25),
 'thunderN':([[S('bang_05',r=1.2,hp=700,g=.8),S('shot_01',r=.8,g=.8),S('s_thunder_01',a=.85,r=1.05,at=.04)],[S('bang_02',r=1.1,hp=600,g=.8),S('shot_03',g=.8,r=.9),S('s_thunder_01',a=.85,r=.9,at=.05)]],.29),
 # bells and small tunes (made here: struck bars, not beeps)
 'bellLo':([bell(110,7,BIG,5)],.24),
 'bellHi':([bell(420,2.6,BIG,6,.5)],.2),
 'pick':([tune([(784,0,.8),(1175,.07,.7)],.9),tune([(880,0,.8),(1319,.07,.7)],.9),tune([(784,0,.8),(988,.07,.7)],.9)],.12),
 'gain':([[S('gem-gather-orig',g=.5,lp=9000),(tune([(1568,0,.6)],.8),{'g':.8})],[S('item_gem_02',g=.7),(tune([(1760,0,.6)],.8),{'g':.8})],[S('item_gem_03',g=.7),(tune([(1976,0,.6)],.8),{'g':.8})]],.10),
 'pay':([[S('handleCoins2'),(tune([(659,0,.5)],.7),{'g':.4})]],.12),
 'check':([tune([(523,0,.8),(784,.11,.8),(1047,.22,.8)],1.6)],.14,1.2),
 'found':([tune([(392,0,.8),(587,.16,.8),(784,.32,.7),(1175,.5,.55)],2.2)],.14,1.6),
 'chime':([tune([(523,0,.7),(784,.12,.7),(1047,.24,.6),(1319,.36,.5),(1568,.5,.35)],2.6)],.13,2.0),
 'glow':([tune([(392,0,.6),(588,.10,.55),(784,.2,.45)],2.2,.45)],.11,1.8),
 'mark':([tune([(880,0,.7),(1319,.09,.6)],.6,.5)],.09),
 # the bow
 'bowD':([[S('creak1',r=1.25,g=.8),S('handleSmallLeather',g=.4)],[S('creak2',r=1.3,g=.8),S('handleSmallLeather2',g=.4)]],.07),
 'bowL':([[(pluck(118,.35,.985,i),{'g':.8,'lp':2600}),S('swosh-%02d'%w,r=1.25,g=.9,at=.01),S('impactWood_light_00%d'%i,g=.35)] for i,w in ((0,17),(1,22),(2,20))],.17),
 'arrow':([[S('impactWood_light_003',r=1.2),S('hit14',g=.7,r=1.2)],[S('impactWood_light_004',r=1.25),S('hit17',g=.7,r=1.25)]],.17),
 # sand under the feet
 'sand':([S('Fantozzi-Sand%s'%i) for i in ('L1','L2','L3','R1','R2','R3')],.14),
 # voices of the monsters: small and scratchy, big and slow, hollow, buzzing
 'imp':([S(i) for i in ('monster_03','grunt_05','weird_06','monster_10','troll_02')],.17),
 'impD':([S('die_01',r=.9),S('die_02',r=.9),S('hurt_02',r=.8)],.18),
 'big':([S('troll_01',r=.8),S('roar_05',r=.85),S('monster_20',r=.85),S('grunt_08',r=.85)],.24),
 'bigR':([[S('roar_05',r=.62),S('monster_20',r=.6,g=.8)],[S('troll-roars_0',a=1.6,b=3.6,r=.8),S('roar_06',r=.6,g=.8)]],.27),
 'bigD':([[S('die_03',r=.6),S('roar_06',r=.6,at=.1)],[S('monster_12',r=.6),S('snore_02',r=.8,at=.2,g=.8)]],.25),
 'bug':([S(i) for i in ('bug_02','bug_05','bug_07','bug_09','bug_12','bug_13')],.12),
 'bugD':([S('bug_10',r=.75),S('bug_03',r=.7)],.14),
 'ghost':([[S('breath_02',r=.55),S('ooh',r=.7,g=.6)],[S('monster_18',r=.55),S('ooh',r=.6,g=.5)],[S('monster_11',r=.5),S('howl',r=.55,g=.5)]],.16,1.0),
 'ghostD':([[S('scream_02',r=.6),S('howl',r=.5,g=.7)]],.17,1.4),
 'houndG':([S('monster-snarls-2_0',a=.3,b=1.9),S('monster-snarls-2_0',a=2.9,b=4.4),S('monster-snarls_0',a=2.0,b=3.6)],.2),
 'houndA':([[S('monster-snarl-attack',a=10.6,b=11.7),S('barking_01',r=.7,g=.6)],[S('monster-snarl-5',a=2.0,b=3.1),S('barking_02',r=.7,g=.6)]],.23),
 'shriek':([[S('scream_01',r=.85),S('monster_19',r=.8,g=.6)]],.2,1.2),
 'man':([S('human_01',r=.86),S('human_03',r=.86),S('human_05',r=.88),S('human_07',r=.86)],.15),
 'wisp':([S('alien_12',r=.8),S('alien_08',r=.8),S('misc_22',r=.7)],.10),
 # the gulls of the bay
 'gull':([S('Seagull_Ambient_%d'%i,hp=700) for i in (3,4,5,6,7)],.10,.8),
}
# the sound of a place, without a seam: the end is faded into the beginning, and a stretch repeats past both ends (the player loops .12 s inside them)
def loop(k,a,T,L=.10,x=1.5,**o):
    y=raw(k)[int(a*SR):int((a+T+x)*SR)].astype(float)
    if 'lp' in o:y=flt(y,o['lp'],'low')
    if 'hp' in o:y=flt(y,o['hp'],'high')
    n=len(y)-int(x*SR);f=np.linspace(0,1,len(y)-n);z=y[:n].copy();z[:len(f)]=z[:len(f)]*np.sqrt(f)+y[n:]*np.sqrt(1-f)
    z*=min(L/np.sqrt((z**2).mean()),.93/np.abs(z).max());p=int(.12*SR);return np.concatenate([z[-p:],z,z[:p]])
LP={'wind':('wind1/wind2',2,34,.10),'gale':('storm_arwen_2022',30,30,.10),'river':('park_ambience_river',20,24,.10),'birds':('park_ambience_birds',30,56,.08),'dawn':('amb_morning_0',2,40,.08),
 'crick':('crickets_1',.3,9,.08),'rain':('rain-loopabl/3',4,26,.10),'shore':('VistulaShort_0',40,30,.10),'fire':('fire',1,20,.10),'cave':('dungeon_ambient_1_0',5,40,.10),'drip':('atmosbasement.mp3_',.5,18,.06),'boil':('water_boiling',.1,3.6,.10),'cart':('rolling',.05,.75,.12),'under':('atmoseerie04',.5,20,.10)}
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);want=set(sys.argv[2:]);N={}
    miss=[]
    for k,v in K.items():
        N[k]=len(v[0])
        if want and k not in want:continue
        for i,V in enumerate(v[0]):
            if isinstance(V,np.ndarray):V=[(V,{})]
            try:y=mix(V,v[1],v[2] if len(v)>2 else 0)
            except KeyError as e:miss.append((k,str(e)));continue
            save(k+str(i),y);print(k+str(i),'%.2fs'%(len(y)/SR),end='  ')
    LL={}
    for k,(f,a,T,L) in LP.items():
        if want and k not in want:continue
        if f not in IDX:miss.append((k,f));continue
        T=min(T,len(raw(f))/SR-a-.3-min(1.5,T*.1));y=loop(f,a,T,L,min(1.5,T*.1));save('L_'+k,y,'64k');LL[k]=round(T,4)
    print('\n',LL,'\nmissing',miss)
    J=ROOT+'/tools/sounds.json';old=json.load(open(J))['loops'] if os.path.exists(J) else {}
    json.dump({'n':N,'loops':{**old,**LL}},open(J,'w'))
