"""Independent full final archive, native provenance and document-link audit."""
from pathlib import Path
import json,hashlib,csv,re
from urllib.parse import unquote
P=Path(__file__).resolve().parent;T=P.parent;ROOT=P.parents[3];checks={};errors=[]
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for c in iter(lambda:x.read(1048576),b''):h.update(c)
 return h.hexdigest()
def jr(f):return json.loads(f.read_text(encoding='utf-8'))
f=T/'final_manifest.json';m=jr(f);ms=sha(f);records=m['project_files'];inputs=m['external_inputs_and_execution_reports'];nbytes=0;listed=set()
for r in records+inputs:
 path=(ROOT/r['path']).resolve();ok=path.is_relative_to(ROOT.resolve()) and path.is_file() and path.stat().st_size==r['bytes'] and sha(path)==r['sha256'];checks['hash:'+r['path']]=ok
 if not ok:errors.append(r['path'])
for r in records:listed.add(r['path']);nbytes+=r['bytes'];checks['isolated:'+r['path']]=(ROOT/r['path']).resolve().is_relative_to(T.resolve()) and not (ROOT/r['path']).resolve().is_relative_to(P.resolve())
actual={str(x.relative_to(ROOT)).replace(chr(92),'/') for x in T.rglob('*') if x.is_file() and not x.is_relative_to(P) and x!=f};checks['all_project_files_bound']=listed==actual;checks['unique_manifest_paths']=len(listed)==len(records);checks['task_stage']=m['task_id']=='TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01' and m['stage']==5;checks['single_batch4cores']=m['environment']['max_CPU_cores']==4;checks['noise_expectation_only']=m['environment']['random_noise'] is False
for path,h in m['stage_manifest_sha256'].items():checks['stage_manifest:'+path]=sha(T/path)==h
checks['frozen_prescription']=sha(T/'frozen_prescription.json')=='f317da54cc5247a29029adabb63db090afd0bd0cebac739e00316d1500f8e28a';checks['frozen_inputs']=sha(T/'frozen_inputs_manifest.json')=='79aead5d2d28f771a9c52822f59ad9e6f5eb9ef90579d18875bccf8d88155d36';checks['stage2_current_hash']=m['stage_manifest_sha256']['stage2/stage2_manifest_v1.json']=='46b4865858539b0186270a230a19999158f207b7f1c5e27fd3603f768719559a';checks['stage3_current_hash']=m['stage_manifest_sha256']['stage3/stage3_manifest_v1.json']=='9b15efb477f3bb0733f78d4c85502304175bdb433a9ebe83494f474ee033bda2';checks['stage4_current_hash']=m['stage_manifest_sha256']['stage4/stage4_manifest_refinement_v1.json']=='4f2574b10a89c6e5717b787193781918b851795d7cf5bff9981b3200ff4d9923'
rows=list(csv.DictReader((T/m['native_representative_index']).open(encoding='utf-8-sig',newline='')));checks['88_representatives']=len(rows)==88 and sorted(int(x['order']) for x in rows)==list(range(44,132));plan={q['order']:q for q in jr(T/'stage2/stage2_case_plan_v1.json')}
for r in rows:
 o=int(r['order']);checks[f'm{o}:representative_params']=int(r['case_index'])==8 and abs(float(r['wavelength_nm'])-plan[o]['base_wavelength_nm'][8])<1e-10 and int(r['science_rays'])==4704 and int(r['calibration_rays'])==480
 for k in ['representative_mph','java','raw_stdout','run_metadata','science_cache']:checks[f'm{o}:indexed_{k}']=str((T/r[k]).relative_to(ROOT)).replace(chr(92),'/') in listed
 text=(T/r['raw_stdout']).read_text(errors='replace');checks[f'm{o}:raw_case8']=f'CASE_BEGIN,{o},8,' in text and f'CASE_COMPLETE {o} 8 count=5184' in text and Path(r['representative_mph']).name in text
native=jr(P/'review_final_native_result.json');endpoint=jr(P/'final_native_endpoints_audit_v2.json');checks['actual_native_reopen']=native['status']=='PASS_FINAL_NATIVE_RELOAD' and native['model_unchanged'] and native['manifest_sha256']==ms;checks['native_all5184_endpoints']=endpoint['status']=='PASS_FINAL_NATIVE_RELOAD_ENDPOINTS' and all(endpoint['checks'].values())
for path,h in native['model_hashes'].items():
 path=path.replace(chr(92),'/');record=next(x for x in records if x['path']==str((T/path).relative_to(ROOT)).replace(chr(92),'/'));checks['native_final_membership:'+path]=record['sha256']==h==sha(T/path)
checks['config_order65_documented']='REVIEW_FINAL_CONFIG_ORDER=65' in (P/'review_final_read_stdout.log').read_text(errors='replace')
linked=[]
for name in ['README_FINAL.md','REPRODUCE_FINAL.md','FINAL_REPORT.md']:
 text=(T/name).read_text(encoding='utf-8');checks[name+':valid_utf8_no_replacement']='\ufffd' not in text
 for target in re.findall(r'\[[^\]]*\]\(([^)\n]+)\)',text):
  target=unquote(target.strip('<>').split('#')[0])
  if not target or re.match(r'\w+://',target):continue
  file=(T/target).resolve();checks[name+':link:'+target]=file.exists();linked.append(target)
# Tie the archived statistics back to the independently accumulated raw-detector analyses.
s3=jr(P/'stage3_numerical_audit_v1.json');s4=jr(P/'stage4_numerical_audit_v2.json');c4=jr(P/'stage4_convergence_audit_v1.json');d4=jr(P/'stage4_delivery_audit_v1.json');checks['stage3_independent_pass']=s3['status'].startswith('PASS') and not s3['failed'];checks['stage4_independent_pass']=s4['status'].startswith('PASS') and not s4['failed'];checks['stage4_convergence_pass']=c4['status'].startswith('PASS') and not c4['failed'];checks['stage4_delivery_pass']=d4['status'].startswith('PASS') and d4['manifest_sha256']==m['stage_manifest_sha256']['stage4/stage4_manifest_refinement_v1.json']
for name in ['STAGE0_REVIEW.md','STAGE1_REVIEW_R2.md','STAGE2_REVIEW.md','STAGE3_REVIEW.md','STAGE4_REVIEW.md']:checks['root_review_exists:'+name]=(ROOT/'wiki/01_Projects/COMSOL_Optiland_Review_20261107'/name).is_file()
checks['no_false_resolution_claim']='0.04 nm full-band resolution not achieved.' in m['limits']
checks={k:bool(v) for k,v in checks.items()};out={'task_id':m['task_id'],'status':'PASS_FINAL_DELIVERY_L1_QUALIFIED_L2' if all(checks.values()) else 'FAIL_FINAL_DELIVERY','final_manifest_sha256':ms,'project_file_count':len(records),'external_input_report_count':len(inputs),'project_bytes':nbytes,'representative_models':len(rows),'document_links_checked':len(linked),'checks':checks,'failed':[k for k,v in checks.items() if not v],'hash_errors':errors,'unlisted_files':sorted(actual-listed),'listed_missing':sorted(listed-actual),'key_metrics':{'uniform_RMS_relative':s3['interior_rms_relative'],'uniform_max_relative':s3['interior_max_relative'],'uniform_total_relative_error':s3['total_relative_error'],'lines_total_relative_error':s4['recovered_total_relative_error'],'native_science_endpoint_mm':endpoint['science_endpoint_max_mm'],'native_calibration_endpoint_mm':endpoint['calibration_endpoint_max_mm']},'scope':'Archive and native reload provenance; fixed idealized optical/CCD assumptions and qualified numerical closure. No L3 hardware or full-band0.04nm performance.'}
path=P/'final_delivery_audit_v1.json';assert not path.exists();path.write_text(json.dumps(out,indent=2,allow_nan=False),encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k!='checks'},indent=2));raise SystemExit(0 if all(checks.values()) else 1)
