"""Independently compare actual stage2 native-reload endpoints with frozen cache."""
from pathlib import Path
import json,hashlib
import numpy as np
p=Path(__file__).resolve().parent;t=p.parent;s=t/'stage2'
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as q:
  for b in iter(lambda:q.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
r=json.loads((p/'review_final_native_result.json').read_text());checks={}
r['model_hashes']={k.replace(chr(92),'/'):v for k,v in r['model_hashes'].items()}
checks['native_explicit_marker']=r['status']=='PASS_FINAL_NATIVE_RELOAD' and r['model_unchanged']
manifest=json.loads((s/'stage2_manifest_v1.json').read_text());mf=t/'stage2/stage2_order_88_attempt01_representative_v4.mph';entry=next(x for x in manifest['files'] if x['name']==mf.name)
checks['native_manifest_identity']=sha(mf)==r['model_hashes']['stage2/stage2_order_88_attempt01_representative_v4.mph']==entry['sha256']
log=p/'review_final_read_stdout.log';rows=[]
with log.open(errors='replace') as stream:
 for line in stream:
  if line.startswith('REVIEW_FINAL_RAY,'):rows.append(list(map(float,line.split(',')[1:])))
a=np.array(rows);a=a[np.argsort(a[:,0])];checks['5184_ids']=a.shape==(5184,11) and np.array_equal(a[:,0],np.arange(5184))
f=json.loads((t/'frozen_prescription.json').read_text());D=f['detector']['geometry'];C=np.array(D['center_design_mm']);U=np.array(D['main_axis_design']);V=np.array(D['cross_axis_design']);N=np.array(D['normal_design'])
with np.load(s/'order_088_native_v4p3.npz') as z:
 expected=np.vstack([z['coords_mm'][8],z['calibration_coords_mm'][8]]);lam=float(z['wavelength_nm'][8])
 science=np.loadtxt(t/'stage1/stage1_source_science_v1.csv',delimiter=',',skiprows=1);cal=np.loadtxt(s/'stage2_calibration_source_v1.csv',delimiter=',',skiprows=1)
 source=np.vstack([science[:,1:4],cal[:,1:4]]);d=a[:,8:11]-C;uv=np.column_stack([d@U,d@V]);error=np.linalg.norm(uv-expected,axis=1)
 checks['actual_lambda_nm']=np.max(abs(a[:,1]-lam))<1e-8
 checks['actual_initial_source_mm']=np.max(np.linalg.norm(a[:,2:5]-source,axis=1))<1e-10
 checks['true_CCD_plane']=np.max(abs(d@N))<1e-7
 checks['true_CCD_bounds']=np.all(abs(uv)<=D['active_side_mm']/2+1e-10)
 checks['native_CCD_Freeze']=np.max(np.linalg.norm(a[:,8:11]-a[:,5:8],axis=1))<1e-8
 checks['native_science_cache']=error[:4704].max()<1e-8
 checks['native_calibration_cache']=error[4704:].max()<1e-8
checks={k:bool(v) for k,v in checks.items()};ok=all(checks.values());out=p/'final_native_endpoints_audit_v2.json'
if out.exists():raise FileExistsError(out)
report={'status':'PASS_FINAL_NATIVE_RELOAD_ENDPOINTS' if ok else 'FAIL_FINAL_NATIVE_RELOAD_ENDPOINTS','checks':checks,'order':88,'lambda_nm':lam,'science_endpoint_max_mm':float(error[:4704].max()),'calibration_endpoint_max_mm':float(error[4704:].max()),'native_log_sha256':sha(log),'model_sha256':r['model_hashes']['stage2/stage2_order_88_attempt01_representative_v4.mph'],'scope':'Actual native model re-open and endpoint verification, no re-solving; not hardware qualification.'}
out.write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2));raise SystemExit(0 if ok else 1)
