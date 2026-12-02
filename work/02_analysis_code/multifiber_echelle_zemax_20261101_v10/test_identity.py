"""Actual v10 entry identity tests; no trace or native application."""
import json,subprocess,sys,hashlib
from pathlib import Path
C=Path(__file__).resolve().parent; R=C.parents[2]; O=R/'work/04_results_and_datasets'/C.name; E=C/'run_relay_p0.py'
c=json.loads((C/'config_p0.json').read_text()); c['task_id']='TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01'
bad=O/'wrong_identity_config.json'; bad.write_text(json.dumps(c),encoding='utf-8')
before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in O.glob('relay*') if p.is_file()}
rows=[]
for args in [[],['--config',str(bad)]]:
 p=subprocess.run([sys.executable,str(E),'--identity-check-only']+args,capture_output=True,text=True); rows.append({'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in O.glob('relay*') if p.is_file()}
report={'task_id':'TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','report_id':'REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01',
 'entry_sha256':hashlib.sha256(E.read_bytes()).hexdigest(),'config_sha256':hashlib.sha256((C/'config_p0.json').read_bytes()).hexdigest(),
 'local_dependency_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [C.with_name('multifiber_echelle_zemax_20261101_v9')/'run_p0_native.py',C.with_name('multifiber_echelle_zemax_20261101_v8')/'native_common.py',C.with_name('multifiber_echelle_zemax_20261101_v8')/'run_p0_native.py']},
 'tests':rows,'science_outputs_unchanged':before==after,'pass':rows[0]['returncode']==0 and rows[1]['returncode']==2 and before==after}
(O/'identity_guard_test.json').write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report))
