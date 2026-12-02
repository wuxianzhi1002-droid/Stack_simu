"""Classify saved CPU mode checkpoints; no scientific recomputation."""
import json,hashlib,tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/reuse_candidates_01'
if O.exists():raise FileExistsError(O)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
cache={};folders=sorted(R.glob('batch_gram_*'))+[R/'pilot_200_mode00_refined_01',R/'pilot_400_mode22_01'];rows=[];selected=[]
for folder in folders:
 if not (folder/'report.json').exists():continue
 report=json.loads((folder/'report.json').read_text());mf=json.loads((folder/'manifest.json').read_text());errors=[]
 for rel,expected in mf.get('inputs',{}).items():
  f=ROOT/rel
  if not f.is_file():errors.append('missing_input:'+rel);continue
  if rel not in cache:cache[rel]=sha(f)
  if cache[rel]!=expected:errors.append('input_hash:'+rel)
 records=[]
 for pol in (0,1):
  rec=json.loads((folder/f'pol{pol}.json').read_text());ck=folder/f'pol{pol}.npz';records.append(rec)
  if sha(ck)!=rec['checkpoint_sha256']:errors.append('checkpoint_hash:'+str(pol))
  if rec['svd_sample_relative']>1e-6 or rec['svd_frobenius_relative_estimate']>1e-6:errors.append('svd:'+str(pol))
  if max(rec['slow_cross_check_errors'])>=1e-3:errors.append('sample_cross:'+str(pol))
  if 'reference_slow_cross_check_errors' not in rec:errors.append('reference_cross_unchecked:'+str(pol))
  elif max(rec['reference_slow_cross_check_errors'])>=1e-3:errors.append('reference_cross:'+str(pol))
  if rec['p0_edge_E2_fraction']>=.01:errors.append('p0_edge:'+str(pol))
 row={'wavelength_nm':report['wavelength_nm'],'mode':report['mode'],'folder':folder.name,'candidate':not errors,'reasons':errors,'pending':'independent sample/reference arm-B power interpolation audit on GPU; not yet approved for reuse','report_sha256':sha(folder/'report.json'),'manifest_sha256':sha(folder/'manifest.json'),'checkpoint_sha256':[r['checkpoint_sha256'] for r in records]};rows.append(row)
 if not errors:selected.append((folder,row))
O.mkdir(parents=True);tar=O/'reuse_candidates.tar'
with tarfile.open(tar,'x') as t:
 for folder,row in selected:
  tag=('%09.3f'%row['wavelength_nm']).replace('.','p')
  for name in ('manifest.json','report.json','pol0.json','pol1.json','pol0.npz','pol1.npz'):t.add(folder/name,arcname=f'input/reuse_cpu_01/{tag}/{row["mode"]}/{name}',recursive=False)
r={'scope':'Candidate selection only: all original manifest hashes/checkpoints, SVD, existing sample/reference cross and P0-edge gates checked; no mode accepted until NEW GPU arm-B power check. No optical recomputation.','rows':rows,'candidate_count':len(selected),'excluded_count':sum(not x['candidate'] for x in rows),'tar_sha256':sha(tar),'tar_bytes':tar.stat().st_size};(O/'manifest.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
