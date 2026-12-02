"""Independent static audit of the stage2 report-only schema repair."""
from pathlib import Path
import ast,json,hashlib
p=Path(__file__).resolve().parent;s=p.parent/'stage2'
old=s/'write_stage2_report_v1_before_order_m_fix.py';new=s/'write_stage2_report_v1.py';record=s/'write_stage2_report_order_m_fix_v1.json'
a=old.read_text(encoding='utf8');b=new.read_text(encoding='utf8');normalize=lambda t:t.replace('\r\n','\n').replace('\r','\n').strip();checks={}
checks['backup_hash']=hashlib.sha256(old.read_bytes()).hexdigest()=='2f75bd92de72d045e5e63e55d84c732169795933cb1a5af175bf5c32cff297f3'
checks['actual_new_hash']=hashlib.sha256(new.read_bytes()).hexdigest()=='b5dfef995770a7e4e8dd5634be7c144f2a357780d339dafcd2b15941a5c975c9'
# Ignore empty-line whitespace changes caused by Windows line-ending normalization.
canon=lambda t:'\n'.join(x for x in normalize(t).splitlines() if x.strip())
checks['only_semantic_change']=canon(a.replace("maxfit['order']","maxfit['order_m']"))==canon(b)
tree=ast.parse(b);keys={x.slice.value for x in ast.walk(tree) if isinstance(x,ast.Subscript) and isinstance(x.value,ast.Name) and x.value.id=='maxfit' and isinstance(x.slice,ast.Constant)}
fit_tree=ast.parse((s/'fit_stage2_calibration_v3.py').read_text(encoding='utf8'));schema=set()
for n in ast.walk(fit_tree):
 if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='summary' and n.func.attr=='append':
  schema.update(x.value for x in n.args[0].keys if isinstance(x,ast.Constant))
checks['actual_fitter_schema_matches']=keys<=schema and 'order_m' in keys and 'order' not in keys
checks['repair_record_exists']=record.is_file()
r={'status':'PASS_STAGE2_REPORT_ONLY_REPAIR' if all(checks.values()) else 'FAIL_STAGE2_REPORT_ONLY_REPAIR','checks':checks,'new_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'report_maxfit_keys':sorted(keys),'actual_fitter_summary_keys':sorted(schema),'scope':'Static report-schema audit only; no optical/source/kernel changes and no premature final report execution.'}
f=p/'stage2_report_fix_audit_v1.json'
if f.exists():raise FileExistsError(f)
f.write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2));raise SystemExit(0 if all(checks.values()) else 1)
