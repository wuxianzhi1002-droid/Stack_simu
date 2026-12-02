"""Independent stage4 final refinement manifest and extraction interface audit."""
from pathlib import Path
import json,hashlib,ast
P=Path(__file__).resolve().parent;D=P.parent/'stage4';ROOT=P.parents[3];checks={};errors=[]
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for c in iter(lambda:x.read(1048576),b''):h.update(c)
 return h.hexdigest()
def jr(f):return json.loads(f.read_text(encoding='utf-8'))
manifest=D/'stage4_manifest_refinement_v1.json';m=jr(manifest);names=[];nbytes=0
for r in m['files']:
 f=(D/r['name']).resolve();ok=f.parent==D.resolve() and f.is_file() and f.stat().st_size==r['bytes'] and sha(f)==r['sha256'];checks['file:'+r['name']]=ok
 if not ok:errors.append(r['name'])
 names.append(r['name']);nbytes+=r['bytes']
checks['manifest_unique']=len(names)==len(set(names));checks['manifest_complete']=set(names)=={f.name for f in D.iterdir() if f.is_file() and f!=manifest};checks['task_phase']=m['task_id']=='TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01' and m['stage']==4 and m['stage5_started'] is False
inputs=jr(D/'stage4_input_manifest_v1.json')
for q in inputs:
 f=ROOT/q['path'];checks['input:'+q['path']]=f.is_file() and f.stat().st_size==q['bytes'] and sha(f)==q['sha256']
for name in ['aggregate_stage4_v1.py','extract_fine_window_v1.py','extract_fine_window_v2_microstep.py','extract_fine_window_v3_nanostep.py']:
 f=D/name;tree=ast.parse(f.read_text(encoding='utf-8'));calls=[c for c in ast.walk(tree) if isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id=='extract_spectrum'];checks[name+':pure_four_arg_API']=len(calls)==1 and len(calls[0].args)==4 and not calls[0].keywords
 text=f.read_text(encoding='utf-8');checks[name+':no_truth_reads']=not any(s in text for s in ['truth_lines_phys','INDEPENDENT_TRUTH','S0','continuum(','center_nm'])
for name in ['extract_fine_window_v2_microstep.py','extract_fine_window_v3_nanostep.py']:
 text=(D/name).read_text(encoding='utf-8');checks[name+':fresh_transfer']=text.count('cal,stats=build_sparse_transfer(calfile,settings)')==1 and text.count('resp=extract_flat_response(flat,cal,settings)')==1 and 'old/\'wavelength_solution.json\'' in text and "T/'wavelength_solution.json' if domain=='comsol'" in text
num=jr(P/'stage4_numerical_audit_v2.json');conv=jr(P/'stage4_convergence_audit_v1.json');checks['independent_numerical']=num['status'].startswith('PASS') and not num['failed'];checks['independent_convergence']=conv['status'].startswith('PASS') and not conv['failed'];checks['final38stable']=m['adjacent_step_diagnostic_comparisons']==38 and m['diagnostic_stable']==38
checks={k:bool(v) for k,v in checks.items()};out={'task_id':m['task_id'],'status':'PASS_STAGE4_DELIVERY_AUDIT' if all(checks.values()) else 'FAIL_STAGE4_DELIVERY_AUDIT','failed':[k for k,v in checks.items() if not v],'manifest_sha256':sha(manifest),'files':len(names),'bytes':nbytes,'input_count':len(inputs),'checks':checks,'errors':errors,'scope':'Actual final refinement files and input hashes; independent inverse and convergence results. Initial manifest retained as historical snapshot; latest refinement manifest authoritative.'}
f=P/'stage4_delivery_audit_v1.json';assert not f.exists();f.write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k!='checks'},indent=2));raise SystemExit(0 if all(checks.values()) else 1)
