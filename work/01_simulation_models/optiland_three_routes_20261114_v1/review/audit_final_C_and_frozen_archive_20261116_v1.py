from pathlib import Path
import json,hashlib,time
B=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');O=B/'review'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
plans=[('C_final',B/'route_C/executor/manifest_route_C_v1.json',Path('.'),B/'route_C/executor','size_bytes','d59afdf6584b912f3751feb1b22029b91797b68645dcecae58cfcbdfc4bfe067'),('mother_frozen',B/'mother/executor/manifest_common_baseline_v1.json',B/'mother/executor',B/'mother/executor','bytes','ae7f4abdb19ea5b6699a4ca4699f6a0a4cb05afa948a117b9b5a56a24222182a')];out={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','client_date':'2026-11-16','scope':'Independent final full archive readback and frozen common source preservation; no new optical solve','archives':{}}
for name,mp,base,allowed,sizekey,expected in plans:
 d=json.loads(mp.read_text(encoding='utf-8'));mh=sha(mp);rows=[];t=time.time();expected_paths=set()
 for j,r in enumerate(d['files'],1):
  p=base/r['path'];rp=p.resolve();expected_paths.add(rp);inside=rp.is_relative_to(allowed.resolve());ok=inside and p.is_file();size_ok=ok and p.stat().st_size==r[sizekey];hash_ok=size_ok and sha(p)==r['sha256'];rows.append({'path':str(p),'inside_expected_archive':inside,'exists':ok,'size_ok':size_ok,'sha_ok':hash_ok})
  if j%1000==0:print(json.dumps({'archive':name,'checked':j,'total':len(d['files']),'elapsed_s':time.time()-t}),flush=True)
 extras=[str(p.relative_to(allowed)) for p in allowed.rglob('*') if p.is_file() and p.resolve() not in expected_paths and p.name not in {mp.name,mp.with_suffix('.sha256').name}]
 sidecar=mp.with_suffix('.sha256');side=sidecar.read_text(encoding='utf-8').split()[0] if sidecar.is_file() else None
 out['archives'][name]={'manifest':str(mp),'task_id':d['task_id'],'expected_manifest_sha256':expected,'actual_manifest_sha256':mh,'manifest_hash_matches':mh==expected,'manifest_sidecar_matches':side==mh,'manifest_unchanged_during_readback':sha(mp)==mh,'declared_file_count':d['file_count'],'listed_rows':len(rows),'unique_paths':len(expected_paths),'all_listed_files_match':all(r['sha_ok'] for r in rows),'bad_rows':[r for r in rows if not r['sha_ok']],'unlisted_extra_files':extras,'checks':rows,'elapsed_s':time.time()-t}
out['all_listed_archive_content_and_manifests_pass']=all(r['manifest_hash_matches'] and r['manifest_sidecar_matches'] and r['manifest_unchanged_during_readback'] and r['all_listed_files_match'] and r['declared_file_count']==r['listed_rows']==r['unique_paths'] for r in out['archives'].values());(O/'final_C_and_frozen_archive_independent_audit_20261116_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'all_pass':out['all_listed_archive_content_and_manifests_pass'],'archives':{k:{x:r[x] for x in ['declared_file_count','all_listed_files_match','unlisted_extra_files','elapsed_s']} for k,r in out['archives'].items()}},ensure_ascii=False,indent=2),flush=True)
