"""Geometric monochromatic reference profile using independent calibration chief rays.
Not blind science extraction, wave PSF, or a manufactured camera. No Gaussian smoothing.
Density = weighted ray spectrum convolved with projected square-pixel response.
"""
from pathlib import Path
import json,importlib.util,numpy as np
from scipy.interpolate import PchipInterpolator
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
s=importlib.util.spec_from_file_location('world',T/'review/B4c_independent_world_plane_v1.py');W=importlib.util.module_from_spec(s);s.loader.exec_module(W)
G=read(T/'dispatch/stage_B4A_nominal_camera_v1.json');CF=read(T/'executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json')['fixed_per_arm_camera_frames'];POSE=read(T/'executor/b4c/results/B4c_final_pose_v3.json')
def mapping(arm,p,d,active):
 a=next(q for q in G['arms'] if q['name']==arm);f=CF[arm];r=POSE[arm+'_pose'];fr=W.plane_basis(a['x_axis_global'],a['y_axis_global'],a['nominal_axis_global'],r['delta_mm'],r['dz_dx'],r['dz_dy'],275.,a['lens_center_mm'],f['roll_deg'],f['translation_uv_mm']);return W.map_native(p,d,active,a,275.,f['lens_radius_mm'],fr,f['pixels'],.015)
def chief_calibration(rows,arm,m):
 rr=sorted([r for r in rows if r['arm']==arm and r['order']==m],key=lambda r:r.get('actual_lambda_nm',r.get('lambda_nm')));Ls=[];chiefs=[]
 for r in rr:
  with np.load(ROOT/r['native_B3_raw']) as d:
   ix=np.flatnonzero(d['is_geometry_control']&(d['core_id']==-1)&(d['angle_id']==-1));ix=ix[np.argsort(d['fiber_id'][ix])];assert len(ix)==5;q=mapping(arm,d['positions'][ix,-1],d['directions'][ix,-1],d['valid'][ix,-1].astype(bool));assert q['inside'].all();chiefs.append(q['uv']);Ls.append(r.get('actual_lambda_nm',r.get('lambda_nm')))
 Ls=np.array(Ls);cs=np.array(chiefs);assert len(Ls)==17 and (np.diff(Ls)>0).all();return dict(wavelength_nm=Ls,chief_uv_mm=cs,interpolator=PchipInterpolator(Ls,cs,axis=0))
def wavelength_gradient(cal,lam,fi):
 chiefs=cal['interpolator'](lam);w=cal['interpolator'].derivative()(lam)[fi-1];i=max(0,fi-2);j=min(4,fi);h=(chiefs[j]-chiefs[i])/(j-i);r=np.linalg.solve(np.vstack([w,h]),[1.,0.]);return chiefs[fi-1],r

def pixel_pdf(z,a,b):
 a,b=max(a,b),min(a,b)
 if b<1e-12:return (np.abs(z)<=a/2).astype(float)/a
 t=(a+b)/2;v=(np.maximum(z+t,0)-np.maximum(z+(a-b)/2,0)-np.maximum(z-(a-b)/2,0)+np.maximum(z-t,0))/(a*b);return np.maximum(v,0)
def profile(offsets,weights,r,step_nm):
 a,b=np.abs(r)*.015;extent=(a+b)/2;lo=float(offsets.min()-extent-4*step_nm);hi=float(offsets.max()+extent+4*step_nm);x=np.arange(np.floor(lo/step_nm),np.ceil(hi/step_nm)+1)*step_nm;y=np.zeros(len(x))
 for i in range(0,len(offsets),128):y+=pixel_pdf(x[:,None]-offsets[None,i:i+128],a,b)@weights[i:i+128]
 above=y>=y.max()/2;ix=np.flatnonzero(above);left,right=ix[0],ix[-1];assert left>0 and right+1<len(x)
 def cross(i,j):return float(x[i]+(y.max()/2-y[i])*(x[j]-x[i])/(y[j]-y[i]))
 l=cross(left-1,left);h=cross(right,right+1);components=int(np.sum(above&~np.r_[False,above[:-1]]));return dict(x_nm=x,density_per_nm=y,FWHM_nm=h-l,halfheight_components=components,profile_area=float(np.trapz(y,x)),input_weight=float(weights.sum()),pixel_projected_widths_nm=[float(a),float(b)])
def reference_case(row,cal,steps=(.00005,.000025)):
 with np.load(ROOT/row['native_B3_raw']) as d:
  active=d['valid'][:,-1].astype(bool);q=mapping(row['arm'],d['positions'][:,-1],d['directions'][:,-1],active);lam=row.get('actual_lambda_nm',row.get('lambda_nm'));out=[]
  for fi in range(1,6):
   sel=(d['fiber_id']==fi)&~d['is_geometry_control']&active;center,r=wavelength_gradient(cal,lam,fi);off=(q['uv'][sel]-center)@r;w=d['source_weight'][sel];p=[profile(off,w,r,step) for step in steps];out.append(dict(fiber=fi,gradient_nm_per_mm=r.tolist(),chief_uv_mm=center.tolist(),science_centroid_delta_nm=float(np.average(off,weights=w)),levels=[{k:v for k,v in z.items() if k not in ['x_nm','density_per_nm']} for z in p],grid_relative_change=abs(p[-1]['FWHM_nm']-p[-2]['FWHM_nm'])/p[-1]['FWHM_nm']))
  return dict(arm=row['arm'],order=row['order'],lambda_nm=lam,case_id=row['target_case_id'],fibers=out)
