from __future__ import annotations
import datetime,hashlib,json,re
from pathlib import Path
import numpy as np
ROOT=Path.cwd();RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
BRANCHES={'p101':RES/'v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3','p201':RES/'v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3'}
OUT=RES/'v57_fixed_aperture_fwhm_crossing_audit_v1';
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def crossings_legacy(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);pk=int(np.argmax(y));h=float(y[pk]/2)
 L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 xl=None if L is None else float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]))
 xr=None if R is None else float(x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R+1]-y[R]))
 return {'peak_um':float(x[pk]),'left_um':xl,'right_um':xr,'fwhm_um':None if xl is None or xr is None or xr<=xl else xr-xl,'invalid_reason':'missing_or_reversed_half_crossing' if xl is None or xr is None or xr<=xl else None}
def crossings_correct(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float)
 if x.ndim!=1 or y.shape!=x.shape or len(x)<3 or not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):return {'fwhm_um':None,'reason':'invalid_profile'}
 d=np.diff(x)
 if np.all(d<0):x=x[::-1];y=y[::-1]
 elif not np.all(d>0):
  order=np.argsort(x);x=x[order];y=y[order]
  if np.any(np.diff(x)<=0):return {'fwhm_um':None,'reason':'nonunique_axis'}
 pk=int(np.argmax(y));peak=float(y[pk]);h=peak/2
 if peak<=0:return {'fwhm_um':None,'reason':'nonpositive_peak'}
 L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None)
 R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return {'peak_um':float(x[pk]),'left_um':None,'right_um':None,'fwhm_um':None,'reason':'missing_half_crossing'}
 xl=float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]))
 xr=float(x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]))
 if xr<=xl:return {'peak_um':float(x[pk]),'left_um':xl,'right_um':xr,'fwhm_um':None,'reason':'crossings_not_ordered_after_axis_sort'}
 return {'peak_um':float(x[pk]),'left_um':xl,'right_um':xr,'fwhm_um':xr-xl,'reason':None}
def load_branch(name,folder):
 cp=folder/'checkpoint.json'; cp_hash_before=sha(cp) if cp.exists() else None
 cpdata=json.loads(cp.read_text(encoding='utf-8')) if cp.exists() else {}
 files=sorted(folder.glob('node_*.npz'));records={};bad=[]
 for f in files:
  try:
   with np.load(f) as z:
    x=np.asarray(z['profile_x_um'],float);prof=np.asarray(z['profile'],float);pix=np.asarray(z['pixel_map'],float);weight=float(np.asarray(z['area_weight']))
   m=re.search(r'node_(\d+)\.npz$',f.name);nid=int(m.group(1))
   if not (np.all(np.isfinite(x)) and np.all(np.isfinite(prof)) and np.all(np.isfinite(pix)) and weight>0):raise ValueError('nonfinite arrays or invalid weight')
   edge=float((pix[0].sum()+pix[-1].sum()+pix[1:-1,0].sum()+pix[1:-1,-1].sum())/max(pix.sum(),1e-300))
   records[nid]={'x':x,'profile':prof,'weight':weight,'edge_fraction':edge,'legacy':crossings_legacy(x,prof),'corrected':crossings_correct(x,prof),'sha256':sha(f),'profile_shape':list(prof.shape),'pixel_map_shape':list(pix.shape)}
  except Exception as e:bad.append({'file':f.name,'error':repr(e)})
 cp_hash_after=sha(cp) if cp.exists() else None;files_after=sorted(folder.glob('node_*.npz'))
 return {'name':name,'folder':folder,'records':records,'metadata':cpdata.get('metadata',{}),'checkpoint_completed_nodes':cpdata.get('completed_nodes',[]),'checkpoint_hash_before':cp_hash_before,'checkpoint_hash_after':cp_hash_after,'files_stable':[p.name for p in files]==[p.name for p in files_after],'checkpoint_stable':cp_hash_before==cp_hash_after,'bad_files':bad}
def weighted(data,ids):
 rec=data['records'];ids=sorted(i for i in ids if i in rec)
 if not ids:return {'nodes':[],'fwhm':None,'edge_fraction':None,'axis_mode':None,'weight_sum':0.}
 xref=rec[ids[0]]['x'];sump=np.zeros_like(xref);wtotal=0.;edges=0.;total_power=0.;modes=set()
 for i in ids:
  r=rec[i];x=r['x'];pr=r['profile'];mode='direct'
  if x.shape!=xref.shape or not np.allclose(x,xref,rtol=0,atol=1e-10):
   pr=np.interp(xref,x,pr,left=0.,right=0.);mode='linear_interpolation_to_first_axis'
  modes.add(mode);w=r['weight'];sump+=w*pr;wtotal+=w
  # Recover ROI edge power fraction using stored pixel maps only for raw-node totals below; weighted profile is not enough for 2D edge accounting.
  total_power+=w*float(np.sum(pr))
 fwhm=crossings_correct(xref,sump)
 # Combined edge fraction from per-node edge ratios is a diagnostic weighted by each node's captured in-ROI power.
 for i in ids:
  r=rec[i];edges+=r['weight']*float(np.sum(r['profile']))*r['edge_fraction']
 edge=edges/total_power if total_power else None
 return {'nodes':ids,'n_nodes':len(ids),'weight_sum':wtotal,'x_um':xref.tolist(),'profile':sump.tolist(),'fwhm':fwhm,'roi_edge_fraction_power_weighted':edge,'axis_mode':sorted(modes)}
def main():
 OUT.mkdir(parents=True,exist_ok=True); branches={k:load_branch(k,v) for k,v in BRANCHES.items()}
 profiles={};per_node={}
 for k,d in branches.items():
  ids=set(d['records']);per_node[k]=[]
  for i in sorted(ids):
   r=d['records'][i];per_node[k].append({'node':i,'weight':r['weight'],'legacy':r['legacy'],'corrected':r['corrected'],'roi_edge_fraction':r['edge_fraction'],'npz_sha256':r['sha256']})
  profiles[k]={'n_nodes':len(ids),'node_ids':sorted(ids),'checkpoint_completed_nodes':d['checkpoint_completed_nodes'],'snapshot_stable':d['files_stable'] and d['checkpoint_stable'],'bad_files':d['bad_files'],'all_available_nodes':weighted(d,ids)}
 common=set(branches['p101']['records'])&set(branches['p201']['records'])
 profiles['common_nodes_p101_p201']={k:weighted(d,common) for k,d in branches.items()}
 metadata={k:{'checkpoint_metadata':v['metadata'],'checkpoint_sha256_before':v['checkpoint_hash_before'],'checkpoint_sha256_after':v['checkpoint_hash_after']} for k,v in branches.items()}
 result={'identity':'independent correction audit for v1/v2 fixed-aperture projection FWHM crossing interpolation; 400nm,m56,fiber5; diagnostic only, not final fixed extraction qualification',
  'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'metadata':metadata,'per_node':per_node,'profiles':profiles,
  'dispersion_um_per_nm':4575.055345041979,'target_fwhm_nm':0.020,'target_spatial_width_um_at_anchor':0.020*4575.055345041979,
  'finding':'legacy right-half interpolation used (y[R+1]-y[R]) in the denominator with (y[R]-h) in the numerator. On an increasing x axis this places the crossing to the left of x[R]. Correct interpolation uses (h-y[R])/(y[R+1]-y[R]) or (y[R]-h)/(y[R]-y[R+1]); this audit preserves the legacy value and recomputes corrected crossings from saved pixel-integrated profiles.',
  'limits':['The 9um projected binning and finite 101/201 pixel square windows remain sampling/window diagnostics.','Current node sets are incomplete (partial 37-node integration); only same node IDs are compared across windows.','Does not define/freeze the taskbook W90 extraction operator or test holdout lines.','No wavelength-band or all-fiber conclusion; no continuous-domain bound, coatings, QE, FRD, or physical solids.']}
 out=OUT/f'crossing_audit_{datetime.datetime.now().strftime("%Y%m%dT%H%M%S")}.json';out.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({'output':str(out.relative_to(ROOT)),'sha256':sha(out),'nodes_p101':profiles['p101']['n_nodes'],'nodes_p201':profiles['p201']['n_nodes'],'common_nodes':sorted(common),'legacy_null_p101':sum(x['legacy']['fwhm_um'] is None for x in per_node['p101']),'corrected_null_p101':sum(x['corrected']['fwhm_um'] is None for x in per_node['p101']),'legacy_null_p201':sum(x['legacy']['fwhm_um'] is None for x in per_node['p201']),'corrected_null_p201':sum(x['corrected']['fwhm_um'] is None for x in per_node['p201']),'common_weighted_fwhm_p101_um':profiles['common_nodes_p101_p201']['p101']['fwhm']['fwhm_um'],'common_weighted_fwhm_p201_um':profiles['common_nodes_p101_p201']['p201']['fwhm']['fwhm_um']},indent=2))
if __name__=='__main__':main()
