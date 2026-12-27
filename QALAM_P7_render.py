"""Illustrations rendered directly from nominal CAD meshes; no generated photography."""
from pathlib import Path
import json
import numpy as np
import ctypes,subprocess
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'_meshes.json').read_text())
BG=(.98,.981,.979)
subprocess.run(['g++','-O3','-shared','-fPIC',str(ROOT/'QALAM_P7_raster.cpp'),'-o',str(ROOT/'_raster.so')],check=True)
LIB=ctypes.CDLL(str(ROOT/'_raster.so'))
ptr=ctypes.c_void_p
LIB.draw_triangles.argtypes=[ptr,ptr,ptr,ctypes.c_int,ctypes.c_int,ctypes.c_int,ptr,ptr]
def render(state,name,size,position,focus,scale,clip_z=None,include=None,highlights=None,up=(0,0,1)):
    # CPU orthographic z-buffer; projected directly from the CAD surface triangles.
    w,h=size;factor=2;ww,hh=w*factor,h*factor
    image=np.tile(np.uint8(np.array(BG)*255),(hh,ww,1));depth=np.full((hh,ww),-1e20,dtype=np.float32)
    pos=np.array(position,float);foc=np.array(focus,float);view=(pos-foc)/np.linalg.norm(pos-foc)
    right=np.cross(np.array(up,float),view);right/=np.linalg.norm(right);upright=np.cross(view,right)
    forlight=np.array([.3,-.5,.82]);forlight/=np.linalg.norm(forlight)
    for m in DATA[state]:
        if include and not include(m):continue
        v=np.array(m['v'],dtype=float);f=np.array(m['f'],dtype=np.int32)
        if clip_z:
            whole=np.max(v[f,2],axis=1)<=clip_z
            mixed=(np.min(v[f,2],axis=1)<clip_z)&~whole
            kept=f[whole].tolist();extra=[]
            for face in f[mixed]:
                poly=v[face];cut=[]
                for j in range(3):
                    a,b=poly[j],poly[(j+1)%3];ia=a[2]<=clip_z;ib=b[2]<=clip_z
                    if ia:cut.append(a)
                    if ia!=ib:cut.append(a+(b-a)*(clip_z-a[2])/(b[2]-a[2]))
                start=len(v)+len(extra);extra.extend(cut)
                for j in range(1,len(cut)-1):kept.append([start,start+j,start+j+1])
            if extra:v=np.vstack((v,np.array(extra)))
            f=np.array(kept,dtype=np.int32)
        if len(f)==0:continue
        pts=v-foc
        xyz=np.column_stack((ww/2+pts@right*hh/(2*scale),hh/2-pts@upright*hh/(2*scale),pts@view)).astype(np.float32)
        n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
        # Include diffuse fill so black parts retain readable geometry.
        lighting=.50+.36*np.maximum(0,n@forlight)+.12*np.maximum(0,n@view)
        rgb=np.array((highlights or {}).get(m['n'],m['color']))
        colors=np.ascontiguousarray(np.minimum(255,255*rgb[None,:]*lighting[:,None]),dtype=np.uint8)
        xyz=np.ascontiguousarray(xyz);f=np.ascontiguousarray(f)
        LIB.draw_triangles(xyz.ctypes.data,f.ctypes.data,colors.ctypes.data,len(f),ww,hh,image.ctypes.data,depth.ctypes.data)
    Image.fromarray(image).resize((w,h),Image.Resampling.LANCZOS).save(ROOT/name)

render('deployed','view_open.png',(1050,1400),(650,-1200,550),(0,0,285),345)
render('stowed','view_closed.png',(650,1200),(200,-500,170),(0,0,-8),78)
render('stowed','view_closed_front.png',(400,1200),(0,-500,-9),(0,0,-9),76)
render('deployed','view_base.png',(1400,900),(350,-650,380),(0,0,75),215,clip_z=158)
render('deployed','view_heel.png',(1200,850),(8,-500,53),(12.4,0,54),9.5,clip_z=61,
       include=lambda q:q['n'] in ['B01_Fixed_hub_and_heel_stops','L1A_Root_lug','L1D_Permanent_pivot','L1B_Outer_leg'],
       highlights={'L1A_Root_lug':(.86,.57,.14)})
render('deployed','view_latch.png',(1200,850),(180,-250,74),(0,0,48),26,clip_z=100,
       include=lambda q: q['n'].startswith(('B','K','T01')),
       highlights={'K01_Release_leaf':(.25,.53,.57),'K02_Positive_index_pin':(.86,.57,.14),'T01_Weighted_handle':(.52,.54,.56)})
render('deployed','view_clamp.png',(1200,750),(240,-180,125),(111,0,34),13,
       include=lambda q:q['n'] in ['L1B_Outer_leg','L1E_Middle_leg','L1Q0C_Split_collet','L1Q0N_Captive_clamp_nut'],
       highlights={'L1Q0N_Captive_clamp_nut':(.69,.53,.26)})
render('deployed','view_foot.png',(900,650),(350,-160,90),(253.4,0,4),9,
       include=lambda q:q['n'] in ['L1F_Inner_leg','L1G_Swaged_shoe','L1H_Sole_pad'])
print('P7-A02 native CAD views rendered.',flush=True)
