"""Fixed perfect angular reference camera. Not a designed lens prescription."""
import math
import numpy as np

def unit(a):
 a=np.asarray(a,dtype=float)
 return a/np.linalg.norm(a,axis=-1,keepdims=True)

def camera_frame(spec,f_mm,roll_deg,shift_uv_mm):
 z=unit(spec['nominal_axis_global']);x0=np.asarray(spec['x_axis_global'],float);x0=unit(x0-np.dot(x0,z)*z);y0=np.cross(z,x0)
 theta=math.radians(roll_deg);xd=math.cos(theta)*x0+math.sin(theta)*y0;yd=-math.sin(theta)*x0+math.cos(theta)*y0
 lens=np.asarray(spec['lens_center_mm'],float);nom=lens+f_mm*z;shift=np.asarray(shift_uv_mm,float);center=nom+shift[0]*xd+shift[1]*yd
 return dict(z=z,x0=x0,y0=y0,xd=xd,yd=yd,lens=lens,detector_nominal=nom,detector_center=center,f_mm=float(f_mm))

def map_rays(p,d,initial_valid,frame,lens_radius_mm,ccd_pixels,pixel_mm):
 p=np.asarray(p,float);d=np.asarray(d,float);initial=np.asarray(initial_valid,bool);z=frame['z'];den=d@z
 t=np.divide((frame['lens']-p)@z,den,out=np.full(len(p),np.nan),where=np.abs(den)>1e-14)
 lens=p+t[:,None]*d;rad=np.linalg.norm(lens-frame['lens'],axis=1)
 forward=initial&np.isfinite(t)&(t>0)&(den>1e-12)&np.isfinite(lens).all(1)
 within=np.ones(len(p),bool) if lens_radius_mm is None else rad<=lens_radius_mm+1e-9
 lens_valid=forward&within
 du=d@frame['x0'];dv=d@frame['y0'];base=frame['f_mm']*np.column_stack([du,dv])/np.where(np.abs(den)>1e-14,den,np.nan)[:,None]
 ccd=frame['detector_nominal']+base[:,0,None]*frame['x0']+base[:,1,None]*frame['y0']
 uv=(ccd-frame['detector_center'])@np.column_stack([frame['xd'],frame['yd']]);delta=ccd-lens;length=np.linalg.norm(delta,axis=1);post=np.divide(delta,length[:,None],out=np.full_like(delta,np.nan),where=length[:,None]>0)
 geometry=lens_valid&np.isfinite(ccd).all(1)&np.isfinite(post).all(1)&((post@z)>0)
 half=np.asarray(ccd_pixels,float)*pixel_mm/2;inside=geometry&(np.abs(uv)<=half+1e-9).all(1)
 reason=np.full(len(p),'detected',dtype='U40');reason[~initial]='upstream_invalid';reason[initial&~forward]='nonforward_or_backside_lens';reason[forward&~within]='lens_aperture';reason[lens_valid&~geometry]='ideal_camera_nonforward';reason[geometry&~inside]='outside_CCD'
 return dict(input_valid=initial,lens_forward=forward,lens_t_mm=t,lens_hit_global_mm=lens,lens_radial_mm=rad,lens_valid=lens_valid,image_xy_unrolled_mm=base,ccd_global_mm=ccd,ccd_uv_mm=uv,ideal_post_lens_direction=post,ideal_post_lens_valid=geometry,ccd_inside=inside,loss_reason=reason)

def controls():
 spec=dict(nominal_axis_global=[0,0,1],x_axis_global=[1,0,0],lens_center_mm=[0,0,0]);fr=camera_frame(spec,100,30,[2,-3]);d=unit(np.array([[0,0,1],[.1,0,1],[0,0,1],[0,0,-1],[0,0,1.]]));p=np.array([[1,0,-10],[0,0,-10],[1,0,-10],[0,0,-10],[1000,0,-10]],float);m=map_rays(p,d,[1,1,0,1,1],fr,10,[1000,1000],.015)
 expected_world=fr['detector_nominal']+np.array([10,0,0]);tests=dict(roll_orthonormal=bool(np.max(np.abs(np.column_stack([fr['xd'],fr['yd'],fr['z']]).T@np.column_stack([fr['xd'],fr['yd'],fr['z']])-np.eye(3)))<1e-12),offaxis_gnomonic=bool(np.max(np.abs(m['ccd_global_mm'][1]-expected_world))<1e-12),world_uv_consistent=bool(np.max(np.abs(m['ccd_uv_mm']-((m['ccd_global_mm']-fr['detector_center'])@np.column_stack([fr['xd'],fr['yd']]))))<1e-12),CCD_plane=bool(np.max(np.abs((m['ccd_global_mm']-fr['detector_center'])@fr['z']))<1e-12),dead_not_revived=bool(not m['lens_valid'][2]),backside_rejected=bool(not m['lens_valid'][3]),finite_aperture=bool(not m['lens_valid'][4]))
 return {k:bool(v) for k,v in tests.items()}
if __name__=='__main__':
 import json
 from pathlib import Path
 tests=controls();out=dict(tests=tests,passed=all(tests.values()),scope='Fixed camera world-frame, perfect gnomonic map, finite aperture and validity controls. Not physical lens/PSF qualification.');p=Path(__file__).with_suffix('.controls.json');p.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out))
