#!/usr/bin/env python3
"""How Corin climbs (Tim, 28 Dec 2026). Blender (bpy). python3 tools/climb.py [preview.jpg] -> tools/climb.json, pasted into index.html as CLC.
Hands, feet and body are empties with Blender F-curves. A hand or foot that carries weight is keyed in the space of the WALL, so it cannot slide on it; the body
goes past it. The joints are then worked out on his exact proportions (shoulder, elbow, hip, knee) and baked.
  up    one cycle = 1 m of his own size (0.8 m in the world): right hand + left foot, then left hand + right foot; push with the legs, then reach
  side  one cycle = .7 to his right (played backwards for the left): the leading pair opens, the other closes
  lad   one cycle = two rungs, .5 apart (0.4 m in the world): never fewer than three points on it
  top   over the edge: palms press, knee up, stand (.8 s, no wall)
Wall in front of him at z = D. Channels as in index.html apply(); px py pz = body, per thousand."""
import bpy,math,json,os,sys
from mathutils import Vector,Matrix,Euler
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
N=32;tau=math.tau
def curve(keys,off=0,loop=True,ease='AUTO_CLAMPED'):
    """keys [(phase,value)] -> function of phase; off = how far it has gone after one round"""
    e=bpy.data.objects.new('k',None);sc.collection.objects.link(e)
    for t,v in keys:e.location.x=v;e.keyframe_insert('location',index=0,frame=t*100)
    A=e.animation_data.action;fc=[f for l in A.layers for s in l.strips for b in s.channelbags for f in b.fcurves][0] if hasattr(A,'layers') and len(A.layers) else A.fcurves[0]
    for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type=ease
    fc.update();t0=keys[0][0]
    if not loop:return lambda p:fc.evaluate(p*100)
    def f(p):
        n=math.floor(p-t0);return fc.evaluate((p-n)*100)+n*off
    return f
def limb(a,b,y,T,x,z,lift,arc=0,axis='y'):
    """in the wall's space: still, except between phase a and b, when it leaves the wall and lands T further on"""
    m=(a+b)/2;P=curve([(a,0),(a+(b-a)*.25,T*.10),(m,T*.58),(a+(b-a)*.82,T*1.03),(b,T),(a+1,T)],T);L=curve([(a,0),(a+(b-a)*.22,.8),(m,1),(a+(b-a)*.80,.45),(b,0),(a+1,0)])
    if axis=='y':return lambda p:Vector((x+arc*L(p),y+P(p),z-lift*L(p)))
    return lambda p:Vector((x+P(p),y+arc*L(p),z-lift*L(p)))
SH=Vector((.25,.37,0));HP=Vector((.10,.92,0));UA,FA,TH,SN=.30,.31,.43,.44
def solve(o,tg):
    """o: body px py pz tRX.. ; tg: lh rh lf rf in the body's own space (before px..)"""
    p=dict(o);B=Matrix.Translation((o['px'],o['py'],o['pz']));Bi=B.inverted();To=Matrix.Translation((0,1,0))@Euler((o['tRX'],o['tRY'],o['tRZ']),'ZYX').to_matrix().to_4x4()
    To=Matrix.Translation((0,1,0))@Matrix.Rotation(o['tRX'],4,'X')@Matrix.Rotation(o['tRY'],4,'Y')@Matrix.Rotation(o['tRZ'],4,'Z');Ti=To.inverted()
    for s,q,h in((1,'l','lh'),(-1,'r','rh')):
        S=Vector((SH.x*s,SH.y,0));W=Ti@(Bi@tg[h]);d=W-S;l=min(d.length,(UA+FA)*.985);n=d.normalized();a=math.acos(max(-1,min(1,(UA*UA+l*l-FA*FA)/(2*UA*l))))
        pole=Vector((s*.75,-.62,-.55));k=(pole-n*pole.dot(n)).normalized();E=n*math.cos(a)*UA+k*math.sin(a)*UA;F=(n*l-E);ly=-E.normalized();lz=(F-ly*F.dot(ly)).normalized();lx=ly.cross(lz)
        R=Matrix((lx,ly,lz)).transposed()                                                      # three.js 'XYZ' = Rx Ry Rz
        y=math.asin(max(-1,min(1,R[0][2])));p[q+'sX']=math.atan2(-R[1][2],R[2][2]);p[q+'sY']=y;p[q+'sZ']=math.atan2(-R[0][1],R[0][0])
        p[q+'eX']=-math.acos(max(-1,min(1,-ly.dot(F.normalized()))))
    for s,q,h in((1,'l','lf'),(-1,'r','rf')):
        d=(Bi@tg[h])-Vector((HP.x*s,HP.y,0));l=max(.30,min(d.length,(TH+SN)*.985));k=math.pi-math.acos((TH*TH+SN*SN-l*l)/(2*TH*SN));A=TH+SN*math.cos(k);C=SN*math.sin(k);z=math.asin(max(-1,min(1,d.x/A)))
        a=math.atan2(-C,-A*math.cos(z));b=math.atan2(d.z,d.y);x=a-b;x=(-x+math.pi)%tau-math.pi
        # Rx turns (y,z): (−Acosz, −C) must land on (d.y, d.z)
        v=(-A*math.cos(z),-C);x=math.atan2(v[0]*d.z-v[1]*d.y,v[0]*d.y+v[1]*d.z)
        p[q+'hX']=x;p[q+'hZ']=z;p[q+'kX']=k;p[q+'aX']=max(-.75,min(.65,-.12-(x+k)))
    return p
def bake(name,body,limbs,prog,D,axis='y'):
    out={}
    for i in range(N+1):
        ph=i/N;o=body(ph);g=prog(ph);off=Vector((0,g,0)) if axis=='y' else Vector((g,0,0));p=solve(o,{k:f(ph)-off for k,f in limbs.items()});p['py' if axis=='y' else 'px']+=0
        for c,v in p.items():out.setdefault(c,[]).append(v)
    for c,v in out.items():                                                                   # no jump of a whole turn
        for i in range(1,len(v)):
            while v[i]-v[i-1]>math.pi:v[i]-=tau
            while v[i]-v[i-1]<-math.pi:v[i]+=tau
        out[c]=[round(x*1000) for x in v]
    return out
G={}
w=lambda p,a=1,f=0:a*math.sin(tau*(p+f))
# ---- up. progress of the body itself is even; what it does on top of that (the push, the wait) is py
D=.34
def b_up(p):
    push=curve_push(p);return dict(px=w(p,.050,-.30),py=push,pz=.030*math.cos(2*tau*(p-.02)),tRX=-.03+.05*math.cos(2*tau*(p-.10)),tRY=w(p,.17,-.10),tRZ=w(p,.12,-.08),hRX=-.36+.10*math.cos(2*tau*(p-.05)),hRY=w(p,-.24,-.05),hRZ=w(p,-.07,-.05))
curve_push=curve([(0,-.035),(.14,-.05),(.36,.045),(.5,-.035),(.64,-.05),(.86,.045),(1,-.035)])
G['up']=bake('up',b_up,dict(rh=limb(.12,.50,1.39,1.0,-.24,D-.045,.13,-.05),lh=limb(.62,1.0,1.89,1.0,.24,D-.045,.13,.05),lf=limb(.04,.42,-.02,1.0,.17,D-.115,.12,.10),rf=limb(.54,.92,.48,1.0,-.17,D-.115,.12,-.10)),lambda p:p,D)
# ---- side, to his right (x goes down: his right is -x)
S=-.70
def b_side(p):return dict(px=w(p,-.045,.05),py=-.04+.025*math.cos(2*tau*p),pz=.012*math.cos(2*tau*p),tRX=-.03,tRY=w(p,.12,.02),tRZ=w(p,.08,.05),hRX=-.12,hRY=-.42+w(p,.10,0),hRZ=0)
G['side']=bake('side',b_side,dict(rh=limb(.06,.42,1.66,S,-.10,D-.045,.11,.07,'x'),rf=limb(.12,.48,.20,S,-.02,D-.115,.10,.05,'x'),lh=limb(.56,.92,1.62,S,.52,D-.045,.11,.07,'x'),lf=limb(.62,.98,.14,S,.44,D-.115,.10,.05,'x')),lambda p:p*S,D,'x')
# ---- ladder: rungs at y = 0, .5, 1 ...
DL=.40
push2=curve([(0,-.02),(.20,-.03),(.42,.03),(.5,-.02),(.70,-.03),(.92,.03),(1,-.02)])
def b_lad(p):return dict(px=w(p,.035,-.32),py=push2(p),pz=.02,tRX=.02+.03*math.cos(2*tau*(p-.1)),tRY=w(p,.13,-.22),tRZ=w(p,.085,-.20),hRX=-.30+.05*math.cos(2*tau*p),hRY=w(p,-.10,-.1),hRZ=w(p,-.04,-.1))
G['lad']=bake('lad',b_lad,dict(rh=limb(.26,.66,1.5,1.0,-.22,DL-.02,.12,-.04),lh=limb(.76,1.16,2.0,1.0,.22,DL-.02,.12,.04),lf=limb(.06,.46,.075,1.0,.115,DL-.09,.15,.03),rf=limb(.56,.96,.575,1.0,-.115,DL-.09,.15,-.03)),lambda p:p,DL)
# ---- over the edge
K=[(0,{c:G['up'][c][1]/1000 for c in G['up']}),
 (.26,dict(px=0,py=-.16,pz=0,tRX=.62,tRY=.10,tRZ=0,hRX=-.42,hRY=0,hRZ=0,lsX=-.62,lsY=0,lsZ=.30,leX=-.55,rsX=-.55,rsY=0,rsZ=-.30,reX=-.65,lhX=-1.75,lhZ=.16,lkX=2.05,laX=-.25,rhX=.10,rhZ=-.06,rkX=.55,raX=.45)),
 (.52,dict(px=0,py=-.12,pz=0,tRX=.50,tRY=-.06,tRZ=0,hRX=-.35,hRY=0,hRZ=0,lsX=-.20,lsY=0,lsZ=.32,leX=-.50,rsX=-.35,rsY=0,rsZ=-.32,reX=-.60,lhX=-.98,lhZ=.08,lkX=1.25,laX=-.25,rhX=-.55,rhZ=-.06,rkX=1.30,raX=.10)),
 (.80,dict(px=0,py=0,pz=0,tRX=0,tRY=0,tRZ=0,hRX=0,hRY=0,hRZ=0,lsX=.03,lsY=0,lsZ=.17,leX=-.35,rsX=-.10,rsY=0,rsZ=-.25,reX=-.55,lhX=0,lhZ=.05,lkX=0,laX=0,rhX=0,rhZ=-.05,rkX=0,raX=0))]
G['top']={}
for c in K[0][1]:
    f=curve([(t,k[c]) for t,k in K],0,False);G['top'][c]=[round(f(i/30)*1000) for i in range(25)]
json.dump(G,open(ROOT+'/tools/climb.json','w'),separators=(',',':'))
# ---- proof: how far a carrying hand or foot moves on the wall, by running the joints forward again
def fk(p):
    B=Matrix.Translation((p['px'],p['py'],p['pz']));X=lambda a:Matrix.Rotation(a,4,'X');Y=lambda a:Matrix.Rotation(a,4,'Y');Z=lambda a:Matrix.Rotation(a,4,'Z');T=Matrix.Translation;to=B@T((0,1,0))@X(p['tRX'])@Y(p['tRY'])@Z(p['tRZ']);r={}
    J=[(to@T((0,.05,0))).translation,(to@T((0,.55,0))).translation,(to@T((0,.80,.02))).translation];r['sp']=J
    for s,q in((1,'l'),(-1,'r')):
        a=to@T((.25*s,.37,0));e=a@X(p[q+'sX'])@Y(p[q+'sY'])@Z(p[q+'sZ'])@T((0,-.30,0));h=e@X(p[q+'eX'])@T((0,-.31,0));r[q+'h']=[a.translation,e.translation,h.translation]
        a=B@T((.1*s,.92,0));k=a@X(p[q+'hX'])@Z(p[q+'hZ'])@T((0,-.43,0));f=k@X(p[q+'kX'])@T((0,-.44,0));t=f@X(p[q+'aX'])@T((0,-.05,.15));r[q+'f']=[a.translation,k.translation,f.translation,t.translation]
    return r
for n,ax,T in(('up',1,1.),('side',0,S),('lad',1,1.)):
    R=[fk({c:v[i]/1000 for c,v in G[n].items()}) for i in range(N+1)];M={}
    for l in('lh','rh','lf','rf'):
        P=[r[l][2].copy() for r in R]
        for i,v in enumerate(P):v[ax]+=T*i/N
        st=[i for i in range(N) if (P[i+1]-P[i]).length<.022];M[l]=(len(st),round(max((P[i+1]-P[i]).length for i in st),4) if st else None)
    print(n,'frames held still, worst slip per frame:',M)
print(os.path.getsize(ROOT+'/tools/climb.json')//1024,'KB')
if len(sys.argv)>1:
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(1680,1040),(236,238,240));d=ImageDraw.Draw(im)
    for row,(n,ax,T,dd) in enumerate((('up',1,1.,D),('lad',1,1.,DL),('side',0,S,D),('top',1,0,9))):
        for i in range(8):
            fr=round(i*(24 if n=='top' else N)/(7 if n=='top' else 8));r=fk({c:v[fr]/1000 for c,v in G[n].items()});prog=T*fr/N
            for view in(0,1):
                ox=20+i*208+view*100+50;oy=row*260+240;m=lambda v:(ox+(v.x if view==0 else v.z)*95,oy-v.y*95)
                if view and dd<5:d.line([(ox+dd*95,oy-225),(ox+dd*95,oy+15)],fill=(150,120,90),width=3)
                if n=='lad':
                    for k in range(-1,6):
                        y=k*.5-(prog%.5);d.line([(ox-30,oy-y*95),(ox+30,oy-y*95)] if not view else [(ox+dd*95-3,oy-y*95),(ox+dd*95+3,oy-y*95)],fill=(170,130,90),width=4)
                d.line([m(v) for v in r['sp']],fill=(40,60,150),width=9)
                for l,c in(('lh',(200,60,50)),('lf',(200,60,50)),('rh',(40,130,70)),('rf',(40,130,70))):d.line([m(v) for v in r[l]],fill=c,width=5);x,y=m(r[l][2]);d.ellipse([x-4,y-4,x+4,y+4],fill=c)
            d.text((20+i*208,row*260+8),'%s %.2f'%(n,fr/N),fill=(0,0,0))
    im.save(sys.argv[1],quality=85)
