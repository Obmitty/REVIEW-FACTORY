#!/usr/bin/env python3
"""How Elin shoots (Tim, 28 Dec 2026: realistic, a hunter's shot). The whole shot is keyed in Blender as curves on one
empty per part of the body, eased by Blender, then sampled. python3 tools/bow_draw.py -> tools/bow_draw.json, pasted into index.html as BOWK.
Order: stand side-on, look down to nock, raise the bow above the line, draw with the back as it comes down, anchor at the
jaw, hold a breath, let go: the hand flies back past the ear, the bow rolls forward, she stays on target, then lowers."""
import bpy,json,os
bpy.ops.wm.read_factory_settings(use_empty=True)
N,M=48,24  # frames before and after the release
# channel: [(frame, value)...]; 0..48 = draw (k 0..1), 48..72 = after the release
K={
 'yaw' :[(0,.95),(12,1.22),(26,1.36),(48,1.38),(56,1.36),(72,1.05)],      # how far side-on she stands
 'lean':[(0,.07),(12,.10),(26,-.05),(40,-.07),(48,-.06),(50,-.10),(58,-.04),(72,.05)],
 'side':[(0,0),(20,.03),(40,-.05),(48,-.05),(50,-.08),(60,-.03),(72,0)],   # weight over the back foot
 'look':[(0,.10),(8,.34),(16,.30),(24,.02),(48,.05),(58,.02),(72,.04)],    # down at the string, then the target
 'tilt':[(0,0),(24,.02),(42,.13),(48,.13),(54,.08),(72,0)],                # cheek to the string
 'ext' :[(0,.36),(12,.40),(26,.55),(36,.580),(48,.580),(50,.588),(60,.56),(72,.42)],
 'elev':[(0,-.95),(12,-.62),(27,.24),(38,.03),(44,0),(48,0),(50,.045),(56,-.05),(72,-.55)],
 'cant':[(0,.55),(12,.62),(26,.28),(40,.16),(48,.16),(60,.22),(72,.5)],     # the bow leans a little, as hunters hold it
 'roll':[(0,0),(48,0),(52,.22),(58,.62),(66,.42),(72,.1)],                  # after the shot it tips forward in a loose hand
 'nock':[(0,0),(3,.05),(13,1),(48,1),(49,1),(72,1)],                        # hand: hip -> string
 'draw':[(0,0),(20,0),(28,.20),(38,.84),(43,.985),(48,1),(49,0),(72,0)],
 'back':[(0,0),(48,0),(50,.55),(54,1),(62,.7),(72,0)],                      # the hand flies back past the ear
 'elb' :[(0,-.25),(14,-.10),(28,.32),(40,.26),(48,.24),(54,.10),(72,-.2)],  # elbow high and in line with the arrow
 'kneF':[(0,.14),(26,.05),(48,.05),(72,.12)],
}
out={}
for n,keys in K.items():
    e=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(e)
    for f,v in keys:
        e.location.x=v;e.keyframe_insert('location',index=0,frame=f)
    act=e.animation_data.action
    fcs=act.fcurves if hasattr(act,'fcurves') else [c for l in act.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
    for c in fcs:
        for p in c.keyframe_points:
            p.interpolation='BEZIER';p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
        if n=='draw':
            for p in c.keyframe_points:
                if p.co.x==48:p.interpolation='LINEAR'   # the string does not ease home, it snaps
        c.update()
        out[n]=[round(c.evaluate(f),3) for f in range(0,N+M+1,2)]
json.dump({'n':N//2,'m':M//2,'c':out},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bow_draw.json'),'w'),separators=(',',':'))
print({k:len(v) for k,v in out.items()})
