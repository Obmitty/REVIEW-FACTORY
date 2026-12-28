#!/usr/bin/env python3
"""Blender (bpy). Makes tex/water.webp for the rivers: one seamless sheet of real wave shapes from Blender's ocean solver (512 px).
R,G = slope of the surface in x and z (.5 = flat), B = where the crests break (foam). Used by riverMat.   python3 tools/water.py"""
import bpy,os,numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));N=512
def sheet(seed,size,wind,small,chop,scale,align=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.mesh.primitive_plane_add();o=bpy.context.object;m=o.modifiers.new('o','OCEAN')
    m.geometry_mode='GENERATE';m.repeat_x=m.repeat_y=1;m.resolution=m.viewport_resolution=16;m.spatial_size=size;m.size=1;m.random_seed=seed;m.wind_velocity=wind;m.wave_scale_min=small;m.choppiness=chop;m.wave_scale=scale;m.wave_alignment=align;m.time=3.7;m.use_foam=True;m.foam_layer_name='foam';m.foam_coverage=.0
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();n=int(round(len(e.vertices)**.5));V=np.empty(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',V);V=V.reshape(n,n,3)
    Z=V[:-1,:-1,2]                                  # last row repeats the first
    J=None
    dx=(np.roll(V[:-1,:-1,0],-1,1)-np.roll(V[:-1,:-1,0],1,1));dx=np.where(np.abs(dx)>size/4,np.median(dx),dx)     # how squeezed the surface is: small = about to break
    return Z,1-dx/np.median(dx)
def fit(a):return np.asarray(Image.fromarray(a.astype(np.float32)).resize((N,N),Image.BICUBIC)) if a.shape[0]!=N else a
Z1,J1=sheet(3,14,4.0,.02,1.25,1.,.25);Z2,J2=sheet(9,5,2.2,.004,1.1,1.,.1)
Z1=fit(Z1);Z2=fit(Z2);J=fit(J1);z=Z1/Z1.std()+.38*np.roll(Z2,(77,140),(0,1))/Z2.std()
sx=(np.roll(z,-1,1)-np.roll(z,1,1));sy=(np.roll(z,-1,0)-np.roll(z,1,0));k=max(np.percentile(np.abs(sx),99.5),np.percentile(np.abs(sy),99.5))
q=lambda a:np.clip(a*127/k+127.5,0,255);f=J+.35*z*J.std();f=(f-np.percentile(f,60))/(np.percentile(f,99.3)-np.percentile(f,60))
Image.fromarray(np.stack([q(sx),q(sy),np.clip(f,0,1)*255],-1).astype(np.uint8)).save(ROOT+'/tex/water.webp',quality=90,method=6);print('ok',Z1.shape,os.path.getsize(ROOT+'/tex/water.webp'))
