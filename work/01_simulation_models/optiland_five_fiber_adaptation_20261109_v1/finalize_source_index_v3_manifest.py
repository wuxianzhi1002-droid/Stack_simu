import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;mp=OUT/'source_index_v3_manifest.json';old=OUT/'run_manifest.json';v2=OUT/'source_index_v2_manifest.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
EXPECTED_OLD='91be73f1a7189db4750ce1e183e70a53145a266471d96a35c2db923e29dfbe79'
EXPECTED_V2='4c717ef46e0ed24fa105b550403adaedbf082714c97ad1d211a1cdd5d7304637'
if sha(old)!=EXPECTED_OLD:raise RuntimeError('original run manifest changed')
if sha(v2)!=EXPECTED_V2:raise RuntimeError('v2 manifest changed')
obj=json.loads(mp.read_text(encoding='utf8'))
paths=['create_source_index_v2.py','create_source_index_v3.py','update_review_metadata_docs.py','finalize_review_docs.py','finalize_source_index_v3_manifest.py','fix_reproduce_doc.py','REVIEW_METADATA_FIX.md','REPRODUCE_REVIEW_FIX.md','geometry_convergence_supplement.json','source_index_v2_creation.log','source_index_v3_creation.log']
art=[]
for rel in paths:
 p=OUT/rel
 if not p.is_file():raise RuntimeError('missing deliverable '+rel)
 art.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'size_bytes':p.stat().st_size})
for rel in ['REVIEW_METADATA_FIX.md','TASK_STATE.md','log.md','sources.md']:
 p=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_Adaptation_20261109'/rel
 art.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'size_bytes':p.stat().st_size})
obj['effective_source_index_version']='v3'
obj['v2_status']='preserved audit history; superseded for exact wavelength and array-fiber identity'
obj['original_manifest_sha256_verified_unchanged']=EXPECTED_OLD
obj['v2_manifest_sha256_verified_unchanged']=EXPECTED_V2
obj['artifact_hashes']=art
obj['convergence_claims']={'overlap_present_robustly':True,'support_width_delta_below_2pct':True,'signed_SAT_gap_change_pixels':0.12636880598556652,'signed_SAT_gap_threshold_pixels':0.1,'full_signed_gap_converged':False}
mp.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf8')
if sha(old)!=EXPECTED_OLD or sha(v2)!=EXPECTED_V2:raise RuntimeError('original manifest changed while finalizing')
print(json.dumps({'manifest':mp.relative_to(ROOT).as_posix(),'sha256':sha(mp),'effective_version':obj['effective_source_index_version'],'parents':len(obj['parents']),'artifacts':len(art),'original_manifest_sha256':sha(old),'v2_manifest_sha256':sha(v2)},indent=2))
