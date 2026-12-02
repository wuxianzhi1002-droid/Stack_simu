"""Independent source sidecar and immutable original archive audit, without tracing."""
from pathlib import Path
import os,sys,json,csv,hashlib
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='4'
sys.dont_write_bytecode=True
import numpy as np
P=Path(__file__).resolve().parent;D=P.parent;ROOT=P.parents[3];checks={};results=[]
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for c in iter(lambda:x.read(1048576),b''):h.update(c)
 return h.hexdigest()
def jr(f):return json.loads(f.read_text(encoding='utf-8'))
def pack(f):
 with np.load(f) as z:return {k:z[k] for k in z.files}
old=jr(D/'run_manifest.json');checks['original_manifest_unchanged']=sha(D/'run_manifest.json')=='91be73f1a7189db4750ce1e183e70a53145a266471d96a35c2db923e29dfbe79'
for r in old['files']:
 f=ROOT/r['path']
 if r['path'].startswith('wiki/01_Projects/Optiland_Five_Fiber_Adaptation_20261109/'):
  b=f.read_bytes();checks['wiki_original_prefix_preserved:'+r['path']]=len(b)>=r['size_bytes'] and hashlib.sha256(b[:r['size_bytes']]).hexdigest()==r['sha256']
 else:checks['immutable:'+r['path']]=f.stat().st_size==r['size_bytes'] and sha(f)==r['sha256']
manifest=D/'source_index_v3_manifest.json';m=jr(manifest);checks['ninety_source_sidecars']=len(m['parents'])==90
ints={int(x['order']):x for x in csv.DictReader((ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv').open(encoding='utf-8-sig'))}
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'));import build_camera_model as cm
pars,dp,mat,mapping,iv=cm.upstream.load_inputs();F=cm.upstream.build_frames(mapping,dp);H=np.asarray(F['H']);si=np.asarray(F['si']);ai=np.array([-np.cos(np.deg2rad(46)),0,np.sin(np.deg2rad(46))]);ai/=np.linalg.norm(ai);ci=np.cross(si,ai);ci/=np.linalg.norm(ci);theta=np.deg2rad(-15);rows=0;maxerr=0.;precision_recovered=0
for r in m['parents']:
 parent=ROOT/r['parent_npz'];side=ROOT/r['v3_sidecar'];q=pack(parent);z=pack(side);name=side.name;nc=len(z['core_xy_unique_duv_mm']);npup=len(z['pupil_xy_unique_mm']);n=len(z['ray_id']);wi=z['wavelength_index'];co=z['core_index'];pi=z['pupil_index'];ix=np.arange(n);nl=len(z['wavelengths_nm']);core=z['core_xy_unique_duv_mm'];pupil=z['pupil_xy_unique_mm']
 checks[name+':sha']=sha(parent)==r['parent_npz_sha256']==str(z['parent_npz_sha256']) and sha(side)==r['v3_sidecar_sha256'];checks[name+':ray_order']=np.array_equal(z['ray_id'],ix) and np.array_equal(wi,ix//(nc*npup)) and np.array_equal(co,(ix//npup)%nc) and np.array_equal(pi,ix%npup);checks[name+':central_array_fiber3']='array_fiber_id' in z and np.all(z['array_fiber_id']==3);checks[name+':full200core25pupil']=np.max(np.linalg.norm(core,axis=1))<=.1+1e-12 and np.max(np.linalg.norm(core,axis=1))>.09 and np.max(np.linalg.norm(pupil,axis=1))<=12.5+1e-12
 u=core[:,0]*np.cos(theta)-core[:,1]*np.sin(theta);v=core[:,0]*np.sin(theta)+core[:,1]*np.cos(theta);des=si[None,:]+u[:,None]/300*ai[None,:]+v[:,None]/300*ci[None,:];des/=np.linalg.norm(des,axis=1)[:,None];local=des@H;err=float(np.max(abs(local[co]-q['source_lmn'])));maxerr=max(maxerr,err);checks[name+':source_direction_one_rotation']=err<1e-7;checks[name+':pupil_rows']=np.max(abs(pupil[pi]-q['pupil_xy_mm']))<1e-6
 order=int(q['order']);expected=np.linspace(float(ints[order]['lambda_min_nm']),float(ints[order]['lambda_max_nm']),9) if nl==9 else np.array([float(q['wavelength_nm'])]);checks[name+':exact_float64_wavelengths']=z['wavelengths_nm'].dtype==np.float64 and np.array_equal(z['wavelengths_nm'],expected)
 if nl==9:precision_recovered+=int(np.sum(expected!=q['wavelengths_nm'].astype(np.float64)))
 rows+=n;results.append({'sidecar':str(side.relative_to(ROOT)),'rays':n,'source_direction_max_error':err,'exact_lambda_min_nm':float(expected.min()),'exact_lambda_max_nm':float(expected.max())})
checks['all_parent_ray_rows']=rows==7299072+2*262144;geom=jr(D/'geometry_convergence_supplement.json');checks['gap_not_false_pass']=geom['signed_SAT_gap']['criterion_met'] is False and abs(geom['signed_SAT_gap']['absolute_change_pixels']-.12636880598556652)<1e-9 and geom['signed_SAT_gap']['criterion_pixels']==.1;checks['width_pass_distinct']=geom['width_stability']['criterion_met'] is True;checks['old_false_status_preserved']=geom['original_json_status_retained'] is False

for a in m.get('artifact_hashes',[]):
 f=ROOT/a['path'];checks['supplement:'+a['path']]=f.stat().st_size==a['size_bytes'] and sha(f)==a['sha256']
checks['supplement_artifacts_bound']=len(m.get('artifact_hashes',[]))>=15
checks['full_gap_limit_retained']=m['convergence_claims']['full_signed_gap_converged'] is False
checks={k:bool(v) for k,v in checks.items()};out={'task_id':'TASK_OPTILAND_FIVE_FIBER_ADAPTATION_20261109_01','status':'PASS_SOURCE_METADATA_V3_AND_SCOPE_CORRECTION' if all(checks.values()) else 'FAIL_METADATA_V3_AUDIT','checks':checks,'failed':[k for k,v in checks.items() if not v],'source_manifest_sha256':sha(manifest),'original_manifest_sha256':sha(D/'run_manifest.json'),'sidecar_count':len(results),'total_reindexed_rays':rows,'max_source_direction_difference':maxerr,'float32_labels_with_recovered_precision':precision_recovered,'sidecars':results,'scope':'All90 source/index bindings, actual float64 FSR lambda reconstruction, array-fiber3 semantics, original scientific archive immutable and authorized wiki append-only prefixes preserved, no surface trace. Signed-gap nonconvergence explicitly retained.'};f=P/'metadata_v3_audit_final.json';assert not f.exists();f.write_text(json.dumps(out,indent=2,allow_nan=False),encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k not in ['checks','sidecars']},indent=2));raise SystemExit(0 if all(checks.values()) else 1)
