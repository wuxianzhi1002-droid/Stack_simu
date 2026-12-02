from pathlib import Path
import json,hashlib,time
from collections import Counter
B=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');O=B/'review'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def check(root,items,key='sha256'):
 rs=[]
 for i in items:
  p=root/i['path'];rs.append({'path':str(p),'exists':p.is_file(),'bytes_ok':p.is_file() and ('bytes' not in i or p.stat().st_size==i['bytes']),'sha_ok':p.is_file() and sha(p)==i[key]})
 return rs
out={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','client_date':'2026-11-16','scope':'Independent actual A/B final artifact and complete formal input-hash readback, not scientific gate qualification','routes':{}}
for route,root,mp in [('A',B/'route_A/executor',B/'route_A/executor/results/routeA_manifest_v1.json'),('B',B/'route_B',B/'route_B/results/manifest_routeB_v1.json')]:
 d=json.loads(mp.read_text(encoding='utf-8'));a=check(root,d['artifact_files'] if route=='A' else d['files']);r={'manifest':str(mp),'manifest_sha256':sha(mp),'artifact_count':len(a),'artifact_checks':a,'all_artifacts_match':all(x['exists'] and x['bytes_ok'] and x['sha_ok'] for x in a),'formal_raw_bad':[]};t=time.time()
 if route=='A':
  rr=d['formal_raw_hashes'];r['formal_raw_count']=len(rr);r['branch_counts']=dict(Counter(x['branch'] for x in rr));r['unique_raw_paths']=len({x['path'] for x in rr})
  for j,x in enumerate(rr,1):
   p=root/x['path']
   if not p.is_file() or sha(p)!=x['sha256_verified_from_raw_and_checkpoint']:r['formal_raw_bad'].append(str(p))
   if j%1000==0:print(json.dumps({'route':route,'checked_raw':j,'total':len(rr),'elapsed_s':time.time()-t}),flush=True)
 else:
  p=root/'results/global_path_audit_summary_v2.json';dd=json.loads(p.read_text(encoding='utf-8'));r['raw_hash_index_sha256']=sha(p);rr=dd['raw_condition_hashes'];r['formal_raw_count']=len(rr);r['unique_raw_paths']=len({x['file'] for x in rr})
  for j,x in enumerate(rr,1):
   p=root/'raw'/x['file']
   if not p.is_file() or sha(p)!=x['sha256']:r['formal_raw_bad'].append(str(p))
   if j%1000==0:print(json.dumps({'route':route,'checked_raw':j,'total':len(rr),'elapsed_s':time.time()-t}),flush=True)
 r['elapsed_s']=time.time()-t;r['all_formal_raw_hashes_match']=not r['formal_raw_bad'];out['routes'][route]=r
out['all_artifact_and_raw_hashes_match']=all(r['all_artifacts_match'] and r['all_formal_raw_hashes_match'] for r in out['routes'].values());out['image_QA']='Coordinator independently viewed A six-panel sparse deposition PNG and B three-panel pre-overlay centroid PNG. Text explicitly distinguishes sparse geometry from pixel PSF and B blocked output; labels/axes/legends legible. Interactive HTML exists in artifact hash list, not browser-tested here.'
(O/'route_AB_final_manifest_independent_audit_20261116_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'all_match':out['all_artifact_and_raw_hashes_match'],'routes':{k:{x:r[x] for x in ['artifact_count','formal_raw_count','unique_raw_paths','all_artifacts_match','all_formal_raw_hashes_match','elapsed_s']} for k,r in out['routes'].items()}},indent=2),flush=True)
