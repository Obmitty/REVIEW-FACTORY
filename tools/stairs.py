#!/usr/bin/env python3
"""How everybody walks on steps, and how Sorrel gets up from the temple steps (Tim, 29 Dec 2026). Blender (bpy).
python3 tools/stairs.py -> tools/stairs.json, pasted into index.html as STEPC.
Stairs: one clip = one step, from the moment a foot leaves its tread until it stands two treads on. Every channel is a Blender curve.
  adv   the foot's way forward, 0..1 of the distance to its next tread        rise  its height, 0..1 of the height it has to gain or lose
  lift  how far it is held above that (his own size)                          pit   the foot's pitch, + = toe down
  hip   the body's height, 0..1 of what it gains or loses in this step        lean  chest forward, + = forward
  sh/sp the OTHER foot, the one he stands on: heel lift and pitch             arm   how much the arms swing (x the walk)
The end of `lift`/`pit` meets the beginning of sh/sp and the other way round, so a foot never jumps.
Up: the foot rises before it goes forward (over the nosing), lands flat, and the front leg lifts him. Down: he goes forward first (the heel clears the nosing), the toe
reaches for the tread, the standing knee gives, and the heel comes down last.
Wake: hips are the root (metres above the step she lies on, metres forward of it), pitch = the whole body, yaw 0..1 = turned round to face down the steps."""
import bpy,json,os
bpy.ops.wm.read_factory_settings(use_empty=True)
UP={'adv':[(0,0),(.18,.02),(.35,.20),(.52,.52),(.72,.88),(.86,1.01),(1,1)],'rise':[(0,0),(.10,.16),(.22,.52),(.38,.90),(.55,1.02),(.8,1.01),(1,1)],
 'lift':[(0,.060),(.15,.085),(.40,.115),(.62,.100),(.85,.030),(1,0)],'pit':[(0,.34),(.14,.58),(.36,.42),(.62,.02),(.85,-.08),(1,0)],
 'hip':[(0,0),(.16,.09),(.45,.52),(.75,.90),(1,1)],'lean':[(0,.15),(.3,.19),(.7,.13),(1,.15)],'sh':[(0,0),(.70,0),(.88,.022),(1,.060)],'sp':[(0,0),(.70,0),(.88,.13),(1,.34)],'arm':[(0,.9),(1,.9)]}
DN={'adv':[(0,0),(.14,.06),(.32,.36),(.50,.70),(.68,.93),(.82,1.0),(1,1)],'rise':[(0,0),(.25,.02),(.45,.16),(.62,.42),(.80,.78),(.93,.97),(1,1)],
 'lift':[(0,.050),(.18,.085),(.45,.070),(.75,.050),(1,.042)],'pit':[(0,.28),(.16,.36),(.45,.14),(.74,.30),(.9,.30),(1,.24)],
 'hip':[(0,0),(.22,.12),(.50,.45),(.78,.84),(1,1)],'lean':[(0,.015),(.4,-.020),(.8,.030),(1,.015)],'sh':[(0,.042),(.14,0),(.66,0),(.85,.018),(1,.050)],'sp':[(0,.24),(.14,0),(.66,0),(.85,.11),(1,.28)],'arm':[(0,.62),(1,.62)]}
# seconds. 0 lies still, .5 breath, 1.5 up on the elbow, 2.6 sits along the step, 3.9 sits on its edge, 5.1 has seen her, 6.6 stands
WK={'hy':[(0,.15),(.6,.16),(1.6,.17),(2.6,.115),(3.9,.115),(5.0,.115),(5.45,.13),(6.1,.50),(6.7,.684),(7.0,.684)],'hf':[(0,0),(2.6,0),(3.9,0),(5.0,.02),(5.45,.16),(6.1,.40),(6.7,.46),(7.0,.46)],
 'pitch':[(0,-1.571),(.6,-1.571),(1.0,-1.48),(1.7,-1.02),(2.6,-.10),(3.2,0),(7.0,0)],'yaw':[(0,0),(2.7,0),(3.2,.42),(3.9,1),(7,1)],
 'T':[(0,0),(.6,0),(1.1,.22),(1.8,.42),(2.6,.24),(3.3,.10),(3.9,.20),(4.6,.12),(5.05,.16),(5.5,.86),(6.0,.62),(6.7,.03),(7,0)],
 'tz':[(0,0),(.8,0),(1.6,.24),(2.3,.10),(2.8,0),(7,0)],
 'lh':[(0,-.06),(1,-.10),(1.8,-.72),(2.6,-1.42),(3.9,-1.45),(7,-1.45)],'lk':[(0,.10),(1,.18),(1.8,.70),(2.6,.55),(3.3,1.0),(3.9,1.45),(7,1.45)],
 'rh':[(0,-.22),(1,-.40),(1.8,-1.05),(2.6,-1.50),(3.9,-1.45),(7,-1.45)],'rk':[(0,.42),(1,.75),(1.8,1.35),(2.6,1.05),(3.3,1.15),(3.9,1.45),(7,1.45)],
 'ls':[(0,-.20),(.7,-.15),(1.5,.55),(2.4,.42),(3.2,.10),(3.9,-.35),(4.9,-.45),(5.4,-.55),(5.9,-.40),(6.7,-.06),(7,0)],'lz':[(0,.70),(1.5,.45),(2.4,.38),(3.9,.18),(5.4,.12),(6.7,.10),(7,.10)],'le':[(0,-.20),(1.2,-1.25),(2.0,-.55),(2.8,-.20),(3.9,-.75),(5.4,-.55),(6.7,-.20),(7,-.18)],
 'rs':[(0,-.35),(1.0,-.60),(1.8,-1.55),(2.5,-1.75),(3.1,-1.55),(3.9,-.40),(4.9,-.45),(5.4,-.55),(5.9,-.40),(6.7,-.06),(7,0)],'rz':[(0,.30),(1.8,.10),(2.5,.02),(3.9,.18),(6.7,.10),(7,.10)],'re':[(0,-1.10),(1.0,-1.20),(1.8,-1.70),(2.5,-1.95),(3.1,-1.80),(3.9,-.75),(5.4,-.55),(6.7,-.20),(7,-.18)],
 'hx':[(0,.04),(.7,.04),(1.3,.25),(2.0,.32),(2.6,.28),(3.3,.12),(4.0,.24),(4.5,.02),(5.0,-.08),(5.5,-.35),(6.1,-.30),(6.7,-.02),(7,0)],'hr':[(0,.35),(.8,.30),(1.4,-.10),(2.6,.10),(3.6,0),(7,0)]}
def bake(K,n,T):
    out={}
    for c,keys in K.items():
        e=bpy.data.objects.new(c,None);bpy.context.collection.objects.link(e)
        for t,v in keys:e.location.x=v;e.keyframe_insert('location',index=0,frame=t*100)
        a=e.animation_data.action;fc=[f for l in a.layers for s in l.strips for b in s.channelbags for f in b.fcurves][0] if hasattr(a,'layers') and len(a.layers) else a.fcurves[0]
        for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
        fc.update();out[c]=[round(fc.evaluate(i/n*T*100)*1000) for i in range(n+1)]
    return out
G={'n':24,'up':bake(UP,24,1),'dn':bake(DN,24,1),'wn':84,'wT':7,'wake':bake(WK,84,7)}
json.dump(G,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'stairs.json'),'w'),separators=(',',':'));print({k:len(str(v)) for k,v in G.items()})
