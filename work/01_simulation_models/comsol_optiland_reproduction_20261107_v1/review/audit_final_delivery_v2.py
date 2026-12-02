"""Resolve two provenance-format issues without repeating unchanged8GB hash work or native solves."""
from pathlib import Path
import json,hashlib,csv
P=Path(__file__).resolve().parent;T=P.parent;ROOT=P.parents[3]
def jr(f):return json.loads(f.read_text(encoding='utf-8'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
base=jr(P/'final_delivery_audit_v1.json');checks=base['checks'].copy();native=jr(P/'review_final_native_result.json');current=jr(T/'final_manifest.json');priorfile=T/'final_manifest_before_valley_figure_v1.json';prior=jr(priorfile)
checks['base_full_hash_snapshot_unchanged']=sha(T/'final_manifest.json')==base['final_manifest_sha256'] and not base['hash_errors'] and not base['unlisted_files'] and not base['listed_missing'];checks['native_prior_snapshot_retained']=sha(priorfile)==native['manifest_sha256']
a={x['path']:x for x in prior['project_files']};b={x['path']:x for x in current['project_files']};changed={k for k in a.keys()&b.keys() if a[k]['sha256']!=b[k]['sha256']};added=set(b)-set(a);prefix=str(T.relative_to(ROOT)).replace(chr(92),'/')+'/'
expected_changed={prefix+'build_final_manifest_v1.py',prefix+'README_FINAL.md'};expected_added={prefix+q for q in ['final_manifest_before_valley_figure_v1.json','build_final_manifest_before_valley_v1.py','doublet_peak_valley_v1.png','build_doublet_figure_v1.py']}
checks['snapshot_delta_only_documentation_figure']=changed==expected_changed and added==expected_added and not set(a)-set(b)
checks['native_models_identical_current_archive']=all(b[prefix+path.replace(chr(92),'/')]['sha256']==h==sha(T/path) for path,h in native['model_hashes'].items())
checks['actual_native_reopen']=native['status']=='PASS_FINAL_NATIVE_RELOAD' and native['model_unchanged'] and checks['native_prior_snapshot_retained'] and checks['native_models_identical_current_archive'] and checks['snapshot_delta_only_documentation_figure']
rows=list(csv.DictReader((T/'native_representatives_index_v1.csv').open(encoding='utf-8')))
for r in rows[:4]:
 o=int(r['order']);text=(T/r['raw_stdout']).read_text(errors='replace');java=(T/r['java']).read_text(encoding='utf-8');expected='m.save("'+Path(r['representative_mph']).name+'")';checks[f'm{o}:raw_case8']=f'CASE_BEGIN,{o},8,' in text and f'CASE_COMPLETE {o} 8 count=5184' in text and 'REPRESENTATIVE_SAVED' in text and expected in java and 'if(ci==8)' in java
checks['all_original_hash_checks_pass']=all(v for k,v in base['checks'].items() if k.startswith('hash:'))
checks={k:bool(v) for k,v in checks.items()};out={k:v for k,v in base.items() if k not in ['status','checks','failed']};out.update({'status':'PASS_FINAL_DELIVERY_L1_QUALIFIED_L2' if all(checks.values()) else 'FAIL_FINAL_DELIVERY_V2','checks':checks,'failed':[k for k,v in checks.items() if not v],'full_hash_audit_sha256':sha(P/'final_delivery_audit_v1.json'),'native_reloaded_snapshot_sha256':native['manifest_sha256'],'snapshot_changes':sorted(changed),'snapshot_additions':sorted(added),'correction_note':'First delivery audit found four early logs do not print model filename; actual Java saves the indexed filename at ci8 and logs the completion marker. Also executor added final figure/documentation after native reload, retaining prior manifest. All native models/data/source hashes are identical. This is provenance normalization; no scientific threshold changed and no solve repeated.'})
f=P/'final_delivery_audit_v2.json';assert not f.exists();f.write_text(json.dumps(out,indent=2,allow_nan=False),encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k!='checks'},indent=2));raise SystemExit(0 if all(checks.values()) else 1)
