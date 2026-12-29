#!/usr/bin/env python3
"""How Corin draws and looses (Tim, 29 Dec 2026). Blender (bpy): one curve per part of the body, eased by Blender, then sampled. python3 tools/bow_corin.py -> tools/bow_corin.json, pasted into index.html as CBK.
He is quicker and rougher than Elin (tools/bow_draw.py): hand back to the quiver, arrow over the string, up and back in one pull, elbow a little too high; after the shot the bow kicks and he catches it.
0..40 = the draw (k 0..1), 40..62 = after the release."""
import bpy,json,os
bpy.ops.wm.read_factory_settings(use_empty=True)
N,M=40,22
K={
 'yaw' :[(0,.25),(8,.62),(18,.98),(30,1.12),(40,1.14),(46,1.10),(62,.55)],
 'lean':[(0,.05),(8,.10),(18,.03),(32,-.05),(40,-.05),(43,-.11),(50,-.02),(62,.05)],
 'side':[(0,0),(12,.03),(30,-.05),(40,-.06),(43,-.10),(52,-.02),(62,0)],
 'look':[(0,.05),(6,.24),(13,.16),(20,.02),(40,.03),(62,.03)],
 'tilt':[(0,0),(20,.03),(34,.14),(40,.14),(48,.05),(62,0)],
 'ext' :[(0,.34),(10,.44),(20,.565),(30,.585),(40,.585),(42,.595),(50,.55),(62,.36)],
 'elev':[(0,-1.05),(8,-.70),(19,.10),(28,.02),(34,0),(40,0),(43,.09),(49,-.10),(62,-.95)],
 'cant':[(0,.65),(10,.70),(20,.80),(32,.80),(40,.80),(50,.75),(62,.65)],        # tipped well over: the lens is behind him, and he must see past it
 'roll':[(0,0),(40,0),(43,.30),(48,.70),(55,.30),(62,.05)],
 'quiv':[(0,0),(6,1),(9,1),(17,0),(40,0),(62,0)],          # hand behind the hip, at the feathers
 'nock':[(0,0),(9,.10),(17,1),(40,1),(41,1),(62,1)],
 'draw':[(0,0),(17,0),(24,.34),(32,.88),(37,.99),(40,1),(41,0),(62,0)],
 'back':[(0,0),(40,0),(42,.65),(45,1),(53,.5),(62,0)],
 'elb' :[(0,-.30),(10,-.15),(22,.30),(34,.36),(40,.33),(46,.12),(62,-.3)],
 'kneF':[(0,.10),(12,.14),(26,.07),(40,.06),(43,.11),(62,.08)],
}
out={}
for n,keys in K.items():
    e=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(e)
    for f,v in keys:e.location.x=v;e.keyframe_insert('location',index=0,frame=f)
    a=e.animation_data.action;c=[c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves][0] if hasattr(a,'layers') and len(a.layers) else a.fcurves[0]
    for p in c.keyframe_points:
        p.interpolation='BEZIER';p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
        if n=='draw' and p.co.x==40:p.interpolation='LINEAR'   # the string snaps home
    c.update();out[n]=[round(c.evaluate(f)*1000) for f in range(0,N+M+1,2)]
json.dump({'n':N//2,'m':M//2,'c':out},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bow_corin.json'),'w'),separators=(',',':'));print({k:len(v) for k,v in out.items()})
