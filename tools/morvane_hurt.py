#!/usr/bin/env python3
"""Morvane's clips for the memory of the battle: clash wound flung land. Writes glb/morvane_hurt.glb = clips only, no meshes (played on dark_knight.glb).
git show 611a287:glb/dark_knight.glb > /tmp/dk_src.glb;  DK_SRC=/tmp/dk_src.glb python3 tools/morvane_hurt.py
Uses the poser and the cloak of morvane_legend.py. clash: the blades meet at 1.50 s, CLASHP (printed) in front of him. land: his back hits the stone at 0.33 s."""
import os
HERE=os.path.dirname(os.path.abspath(__file__));src=open(HERE+'/morvane_legend.py').read();__file__=HERE+'/morvane_legend.py'
exec(compile(src[:src.index("ONLY=set(")],'legend','exec'))
OUT=os.path.join(os.path.dirname(HERE),'glb','morvane_hurt.glb')
def c_clash(t):return mixk(t,[(0,dict(h=(0,.10,-.06),r=(D(-2),D(-16),0),c=(D(-6),D(-16),0),hd=(D(2),D(20),0),fl=(.05,-.14,0),fr=(-.10,.30,0),sw=((-.34,-.02,1.62),(-.10,.92,.05),(.6,.1,.6)))),
  (.20,dict(h=(0,.14,.01),r=(D(-8),D(-4),0),c=(D(-16),D(-4),0),hd=(D(8),D(4),0),fl=(.05,-.14,0),fr=(-.10,.30,0),sw=((-.04,-.12,2.02),(0,.72,.42),(1,0,0)))),(.375,dict(h=(0,.15,.02),r=(D(-9),0,0),c=(D(-19),0,0),hd=(D(10),0,0),fl=(.05,-.22,.10),fr=(-.10,.30,0),sw=((-.02,-.08,2.05),(0,.80,.30),(1,0,0)))),
  (.402,dict(h=(0,-.12,-.06),r=(D(4),0,0),c=(D(-6),0,0),hd=(D(-2),0,0),fl=(.06,-.60,.10),fr=(-.10,.30,0,D(8)),sw=((-.01,-.62,1.98),(0,-.12,1),(1,0,0)))),
  (.4286,dict(h=(0,-.38,-.24),r=(D(18),0,0),c=(D(18),0,0),hd=(D(-12),0,0),fl=(.07,-.76,0),fr=(-.10,.30,0,D(24)),sw=((0,-1.0,1.21),(0,-.97,-.24),(1,0,0)))),(.452,dict(h=(0,-.36,-.21),r=(D(16),0,0),c=(D(13),0,0),hd=(D(-10),0,0),fl=(.07,-.76,0),fr=(-.10,.30,0,D(24)),sw=((0,-.98,1.28),(0,-.985,-.20),(1,0,0)))),
  (.52,dict(h=(0,-.41,-.26),r=(D(20),0,0),c=(D(20),D(-3),0),hd=(D(-16),0,0),fl=(.07,-.76,0),fr=(-.10,.30,0,D(28)),sw=((0,-1.0,1.20),(0,-.97,-.24),(1,0,0)))),(.74,dict(h=(0,-.44,-.28),r=(D(22),D(3),0),c=(D(23),D(3),0),hd=(D(-20),0,D(4)),fl=(.07,-.76,0),fr=(-.10,.30,0,D(30)),sw=((0,-1.01,1.18),(.02,-.97,-.24),(1,0,0)))),
  (1,dict(h=(0,-.46,-.30),r=(D(23),0,0),c=(D(25),0,0),hd=(D(-21),0,D(-3)),fl=(.07,-.76,0),fr=(-.10,.30,0,D(31)),sw=((0,-1.02,1.17),(0,-.97,-.24),(1,0,0))))])
WS1=((-.20,-.50,1.12),(.10,.10,-1),(.95,.25,0))         # the sword he leans on, point in the ground
HANG=(.40,-.16,.46)                                      # the arm that no longer answers
def c_wound(t):
    b=br(t);k=max(0,b);return dict(h=(-.10,-.16,-.15-.012*b),r=(D(9)+D(1)*b,D(8),D(-5)),c=(D(19)-D(5)*b,D(10),D(-6)),hd=(D(-2)-D(4)*k,D(-14),D(5)),fl=(.10,-.20,0),fr=(-.12,.20,0,D(4)),sw=WS1,lh=(HANG[0],HANG[1]+.012*b,HANG[2]+.012*b))
def c_flung(t):                                          # struck in the chest: folds round the blow, feet leave the ground, then hangs on his back in the air
    return mixk(t,[(0,c_wound(0)),(.07,dict(h=(-.04,.10,-.04),r=(D(-4),D(4),0),c=(D(30),0,0),hd=(D(24),0,0),fl=(.10,-.24,.03),fr=(-.12,.06,.03,D(20)),sw=((-.44,-.62,1.22),(.05,-.45,-.9),(.95,.2,0)),lh=(.42,-.66,1.10))),
     (.20,dict(h=(0,.14,.10),r=(D(-34),0,D(4)),c=(D(22),0,0),hd=(D(20),0,0),fl=(.12,-.66,.42,D(-20)),fr=(-.14,-.50,.30,D(-10)),sw=((-.62,-.62,1.30),(-.20,-.85,-.35),(.8,-.2,.4)),lh=(.62,-.68,1.34))),
     (.45,dict(h=(0,.16,.14),r=(D(-62),D(6),D(8)),c=(D(-6),0,D(5)),hd=(D(-16),0,D(8)),fl=(.20,-.80,.80,D(-24)),fr=(-.20,-.66,.58,D(-6)),sw=((-.82,-.20,1.46),(-.50,-.75,.10),(.6,-.6,.4)),lh=(.86,-.10,1.52))),
     (1,dict(h=(0,.16,.14),r=(D(-74),D(-8),D(-10)),c=(D(-14),0,D(-6)),hd=(D(-26),0,D(-10)),fl=(.24,-.78,.98,D(-20)),fr=(-.22,-.72,.66,D(-10)),sw=((-.88,.06,1.44),(-.62,-.66,.20),(.6,-.6,.4)),lh=(.90,.10,1.44)))])
def c_land(t):                                           # out of the light, onto his back on the stone
    F=dict(h=(0,.10,-.76),r=(D(-86),0,D(3)),c=(D(6),0,0),hd=(D(16),D(6),0),fl=(.16,-.52,0),fr=(-.18,-.72,0),sw=((-.72,.42,.12),(-.45,-.88,-.03),(.88,-.45,0)),lh=(.78,.44,.12))
    G=lambda **k:dict(F,**k)
    return mixk(t,[(0,G(h=(0,-.20,.10),r=(D(-64),0,D(8)),c=(D(-8),0,0),hd=(D(-20),0,0),fl=(.20,-1.10,.70,D(-20)),fr=(-.20,-.95,.55),sw=((-.84,.05,1.50),(-.55,-.7,.3),(.6,-.6,.4)),lh=(.88,.05,1.50))),(.15,G(h=(0,.10,-.78),c=(D(-6),0,0),hd=(D(-24),0,0),fl=(.18,-.80,.30,D(-10)),fr=(-.18,-.86,.18),sw=((-.76,.42,.30),(-.45,-.85,.20),(.88,-.45,0)),lh=(.80,.44,.30))),
     (.22,G(h=(0,.13,-.70),c=(D(12),0,0),hd=(D(24),0,0),fl=(.17,-.62,.05),fr=(-.18,-.78,.04))),(.32,G()),(.62,G(c=(D(9),0,0),hd=(D(22),D(4),0))),(1,G(c=(D(5),0,0),hd=(D(4),D(18),0)))])
acts=[]
for n,fn,nf,lp,vy,w in(('clash',c_clash,84,0,0,.7),('wound',c_wound,96,1,0,.5),('flung',c_flung,48,0,-3.5,1.0),('land',c_land,56,0,0,.3)):
    Ms=[body(**fn(i/nf)) for i in range(nf+1)]
    if n=='clash':M=Ms[36];g=M['sword']@rest['sword'].inverted();print('CLASHP',[round(x,3) for x in (g@(GRIP+Vector((0,0,-1.38))))],'tip',[round(x,3) for x in (g@(GRIP+Vector((0,0,-1.49))))])
    ck=cloak(Ms,lp,vy,w)
    if n=='land':ck=cloak(Ms,lp,vy,w)
    acts.append(bake(n,Ms,ck));print(n,len(Ms),'hips z',round(min(M['hips'].translation.z for M in Ms),2),flush=True)
for o in list(bpy.data.objects):
    if o.type=='MESH':bpy.data.objects.remove(o)
for a in list(bpy.data.actions):
    if not a.name.startswith('NEW_'):bpy.data.actions.remove(a)
ad=arm.animation_data;ad.action=None
for t in list(ad.nla_tracks):ad.nla_tracks.remove(t)
for a in acts:
    a.name=a.name[4:];a.use_fake_user=True;tr=ad.nla_tracks.new();tr.name=a.name;st=tr.strips.new(a.name,1,a);st.action_slot=a.slots[0];st.name=a.name
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_animation_mode='NLA_TRACKS',export_optimize_animation_size=True,export_yup=True,export_force_sampling=True)
print('wrote',OUT,os.path.getsize(OUT)//1024,'KB')
