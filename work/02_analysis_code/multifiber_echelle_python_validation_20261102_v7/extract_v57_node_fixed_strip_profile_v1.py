from __future__ import annotations
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def clip(poly,nx,ny,bound,greater):
 if not poly:return []
 out=[]
 def val(p):return nx*p[0]+ny*p[1]-bound
 for a,b in zip(poly,poly[1:]+poly[:1]):
  va,vb=val(a),val(b);ina=va>=-1e-12 if greater else va<=1e-12;inb=vb>=-1e-12 if greater else vb<=1e-12
  if ina and inb:out.append(b)
  elif ina and not inb:
   den=va-vb
   if abs(den)>1e-30:
    t=va/den;out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
  elif not ina and inb:
   den=va-vb
   if abs(den)>1e-30:
    t=va/den;out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
   out.append(b)
 return out
def area(poly):
 if len(poly)<3:return 0.
 return abs(sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))*.5)
def cross(x,y):
 p=int(np.argmax(y));h=float(y[p]/2);cross=[]
 for i in range(len(y)-1):
  if (y[i]-h)*(y[i+1]-h)<0:
   t=(h-y[i])/(y[i+1]-y[i]);cross.append(float(x[i]+t*(x[i+1]-x[i])))
 l=[v for v in cross if v<x[p]];r=[v for v in cross if v>x[p]];xl=max(l) if l else None;xr=min(r) if r else None
 return {'peak_um':float(x[p]),'peak_value':float(y[p]),'half_max':h,'left_um':xl,'right_um':xr,'fwhm_um':None if xl is None or xr is None else xr-xl,'all_half_level_crossings_um':cross,'n_crossings':len(cross)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--map-npz',type=Path,required=True);ap.add_argument('--metadata-checkpoint',type=Path,required=True);ap.add_argument('--w90-result',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--map-key',default='pixel_map');ap.add_argument('--runner-label',required=True);ap.add_argument('--node-id',type=int,default=1);z=ap.parse_args()
 cp=json.loads(z.metadata_checkpoint.read_text(encoding='utf-8'));m=cp['metadata'];wd=json.loads(z.w90_result.read_text(encoding='utf-8'));wr=wd['results'][0]
 img=np.asarray(np.load(z.map_npz)[z.map_key],dtype=np.float64)
 if img.ndim!=2 or not np.all(np.isfinite(img)) or np.any(img<0):raise ValueError('invalid map')
 if (int(m['fiber']),float(m['wavelength_nm']),int(m['order']))!=(int(wr['fiber']),float(wr['wavelength_nm']),int(wr['order'])):raise ValueError('W90 branch key mismatch')
 pitch=float(m['pixel_pitch_um']);h,wid=img.shape
 if pitch!=9.0:raise ValueError('expected 9um pixels')
 idx=m['pixel_center_indices'];ix0=int(idx['ix0']);iy0=int(idx['iy0']);roi_center=np.array([-36.864+(ix0+.5)*pitch/1000,-36.864+(iy0+.5)*pitch/1000]);cal_center=np.asarray(m['coarse_detector_center_local_mm'],float);off=(cal_center-roi_center)*1000
 dh=np.asarray(m['dispersion_vector_local'],float);dh/=np.linalg.norm(dh);nh=np.array([-dh[1],dh[0]])
 xx=(np.arange(wid)-(wid-1)/2)*pitch-off[0];yy=(np.arange(h)-(h-1)/2)*pitch-off[1];W=float(wr['W90_uniform_pixel_area_overlap_um']);half=W/2
 corners=[(cx*dh[0]+cy*dh[1]) for cx in [xx[0]-pitch/2,xx[-1]+pitch/2] for cy in [yy[0]-pitch/2,yy[-1]+pitch/2]]
 lo=math.floor(min(corners)/pitch-.5)*pitch+pitch/2;hi=math.ceil(max(corners)/pitch-.5)*pitch+pitch/2;edges=np.arange(lo,hi+pitch*1.001,pitch);centers=(edges[:-1]+edges[1:])/2;prof=np.zeros(len(centers));total=float(img.sum()*pitch*pitch);strip=0.
 for iy,cy in enumerate(yy):
  for ix,cx in enumerate(xx):
   v=float(img[iy,ix])
   if v<=0:continue
   p=[(cx-pitch/2,cy-pitch/2),(cx+pitch/2,cy-pitch/2),(cx+pitch/2,cy+pitch/2),(cx-pitch/2,cy+pitch/2)]
   p=clip(p,nh[0],nh[1],-half,True);p=clip(p,nh[0],nh[1],half,False)
   if not p:continue
   strip+=v*area(p);s0=min(a*dh[0]+b*dh[1] for a,b in p);s1=max(a*dh[0]+b*dh[1] for a,b in p);j0=max(0,int(np.searchsorted(edges,s0,side='right')-1));j1=min(len(centers)-1,int(np.searchsorted(edges,s1,side='left')))
   for j in range(j0,j1+1):
    q=clip(p,dh[0],dh[1],float(edges[j]),True);q=clip(q,dh[0],dh[1],float(edges[j+1]),False)
    if q:prof[j]+=v*area(q)
 fw=cross(centers,prof);edge=np.zeros_like(img,dtype=bool);edge[[0,-1],:]=1;edge[:,[0,-1]]=1
 out={'schema':'v57-node-fixed-strip-profile-v1','status':'NODE_DIAGNOSTIC_ONLY','not_acceptance':True,'runner_label':z.runner_label,'node_id':z.node_id,'branch_key':{'fiber':m['fiber'],'wavelength_nm':m['wavelength_nm'],'order':m['order']},'inputs':{'map_npz':str(z.map_npz),'map_sha256':sha(z.map_npz),'metadata_checkpoint':str(z.metadata_checkpoint),'metadata_checkpoint_sha256':sha(z.metadata_checkpoint),'w90_result':str(z.w90_result),'w90_result_sha256':sha(z.w90_result)},'roi_shape':list(img.shape),'roi_total_power':total,'roi_perimeter_power_fraction':float(img[edge].sum()/img.sum()),'calibrated_center_offset_um_from_roi_center':off.tolist(),'dispersion_unit':dh.tolist(),'fixed_cross_strip_W90_um':W,'strip_power':strip,'strip_fraction_of_roi_power':strip/total if total else None,'profile_bin_width_um':pitch,'profile_power_sum':float(prof.sum()),'profile_to_strip_power_ratio':float(prof.sum()/strip) if strip else None,'fwhm_connected_global_peak':fw,'fwhm_nm':None if fw['fwhm_um'] is None else fw['fwhm_um']/float(m['dispersion_um_per_nm']),'dispersion_um_per_nm':m['dispersion_um_per_nm'],'limits':['single source node only, not full-core noncoherent response','W90 is the truncated p201 same-branch calibration candidate, not frozen','p401 ROI convergence and pupil convergence are not implied by direct/Numba equality','no independent holdout or full instrument acceptance']}
 z.output.parent.mkdir(parents=True,exist_ok=True);z.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');np.savez_compressed(z.output.with_suffix('.npz'),profile=prof,bin_centers_um=centers);out['output_sha256']=sha(z.output);out['profile_npz_sha256']=sha(z.output.with_suffix('.npz'));z.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'runner':z.runner_label,'out':str(z.output),'sha256':sha(z.output),'roi_edge':out['roi_perimeter_power_fraction'],'strip_fraction':out['strip_fraction_of_roi_power'],'fwhm_um':fw['fwhm_um'],'fwhm_nm':out['fwhm_nm'],'n_crossings':fw['n_crossings'],'profile_closure':out['profile_to_strip_power_ratio']},separators=(',',':')))
if __name__=='__main__':main()