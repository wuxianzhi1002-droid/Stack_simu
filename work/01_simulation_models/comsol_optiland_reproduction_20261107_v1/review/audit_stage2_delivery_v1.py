"""Bind final stage2 inventory, prior independent order reviews and assembly provenance."""
from pathlib import Path
import json,hashlib,argparse
import numpy as np
p=Path(__file__).resolve().parent;stage=p.parent/'stage2';root=p.parents[3]
def load(f):return json.loads(f.read_text(encoding='utf8'))
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as q:
  for b in iter(lambda:q.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def blocks(f):
 out={};case=None;buf=[]
 with f.open(encoding='utf8',errors='replace') as stream:
  for line in stream:
   if line.startswith('CASE_BEGIN,'):case=int(line.split(',')[2]);buf=[line]
   elif case is not None and line.startswith('RAY,'):buf.append(line)
   elif case is not None and line.startswith('CASE_COMPLETE '):
    if int(line.split()[2])==case:buf.append(line);out[case]=''.join(buf)
    case=None;buf=[]
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);a=ap.parse_args();out=p/a.output
 if out.parent!=p or out.exists():raise ValueError('new scoped output required')
 man=load(stage/'stage2_manifest_v1.json');checks={};digests={};size=0
 for rec in man['files']:
  f=stage/rec['name']
  if f.resolve().parent!=stage.resolve():raise ValueError('out of stage2')
  digests[f.name]=sha(f);size+=f.stat().st_size
  checks['inventory:'+f.name]=f.stat().st_size==rec['bytes'] and digests[f.name]==rec['sha256']
 checks['task_id']=man['task_id']=='TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01'
 previous=load(p.parent/'stage1/stage1_manifest.json')
 for name,rec in previous['frozen_inputs'].items():checks['frozen:'+name]=sha(root/rec['path'])==rec['expected_sha256']
 checks['prescription']=sha(p.parent/'frozen_prescription.json')==previous['parent_frozen_prescription_sha256']
 reviews={};reviewfiles=[]
 for f in sorted(p.glob('stage2_*audit_v*.json')):
  r=load(f)
  if r.get('status')!='PASS_SELECTED_STAGE2_NATIVE_ORDERS':continue
  if not all(r['checks'].values()):raise ValueError('PASS with failed checks')
  reviewfiles.append({'name':f.name,'sha256':sha(f)})
  for x in r['orders']:
   if x['order'] in reviews:raise ValueError('duplicate audited order; resolve review list explicitly')
   reviews[x['order']]=x
 checks['all88_independently_reviewed']=set(reviews)==set(range(44,132))
 for m,r in reviews.items():
  name=f"order_{m:03d}_native_{r['cache_version']}.npz";raw=f"order_{m:03d}_{r['raw_version']}_stdout.log"
  checks[f'm{m}:previous_audit_cache_identity']=digests.get(name)==r['cache_sha256']
  checks[f'm{m}:previous_audit_raw_identity']=digests.get(raw)==r['raw_sha256']
  af=stage/f'order_{m:03d}_assembly_v1.json'
  if af.exists():
   mapping=load(af)['case_to_attempt_log'];checks[f'm{m}:18_assembled_cases']=set(map(int,mapping))==set(range(18))
   assembled=blocks(stage/raw);attempts={v:blocks(stage/v) for v in set(mapping.values())}
   checks[f'm{m}:actual_attempt_case_identity']=all(assembled.get(int(k))==attempts[v].get(int(k)) and bool(assembled.get(int(k))) for k,v in mapping.items())
   for v in attempts:
    # Every attempt log used for a successful block retains its own source and run record.
    attempt=int(v.split('_attempt')[1].split('_')[0]);cls=f'Stage2Order{m:03d}A{attempt:02d}V4'
    checks[f'm{m}:{attempt}:saved_native_source']=cls+'.java' in digests and cls+'.class' in digests
    rr=load(stage/v.replace('_stdout.log','_run.json'))
    checks[f'm{m}:{attempt}:native_np4']=rr['argv'][1:3]==['-np','4'] and cls+'.class' in rr['argv'] and rr['compile_exit_code']==0
 # Bind 44 merge and 45 status-only extension to already reviewed native coordinates.
 meta=load(stage/'order_044_merge_provenance_v1.json')
 for key,hashkey in [('primary_cache','primary_sha256'),('supplemental_path_diagnostics','diagnostics_sha256'),('merged_cache','merged_sha256')]:checks['44merge:'+key]=digests[meta[key]]==meta[hashkey]
 with np.load(stage/meta['primary_cache']) as old,np.load(stage/meta['supplemental_path_diagnostics']) as diag,np.load(stage/meta['merged_cache']) as merged:
  for key in old.files:
   target=diag if key in ['path_status','holdout_path_status','ccd_hit','loss_status'] else old
   checks['44merge:array:'+key]=np.array_equal(merged[key],target[key],equal_nan=True)
  for key in ['coords_mm','calibration_coords_mm','holdout_coords_mm','wavelength_nm','ray_weights']:
   checks['44merge:reviewed_native:'+key]=np.array_equal(merged[key],diag[key],equal_nan=True)
 with np.load(stage/'order_045_native_v2p2.npz') as old,np.load(stage/'order_045_native_v2p3.npz') as new:
  for key in old.files:checks['45extension:'+key]=np.array_equal(old[key],new[key],equal_nan=True)
 checks={k:bool(v) for k,v in checks.items()};ok=all(checks.values())
 report={'status':'PASS_STAGE2_DELIVERY_BINDING' if ok else 'FAIL_STAGE2_DELIVERY_BINDING','checks':checks,'failed':[k for k,v in checks.items() if not v],'manifest_sha256':sha(stage/'stage2_manifest_v1.json'),'inventory_files':len(man['files']),'inventory_bytes':size,'independent_order_review_files':reviewfiles,'scope':'Identity/provenance check. Numerical checks are in bound independent reports; actual native reload and calibration/envelopes reviewed separately.'}
 out.write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:report[k] for k in ['status','failed','inventory_files','inventory_bytes']},indent=2));raise SystemExit(0 if ok else 1)
if __name__=='__main__':main()
