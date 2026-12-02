"""Actual v8 entry guard exercise without opening native application."""
import json,subprocess,sys
from native_common import *
entry=CODE/'run_p0_native.py'; config=CODE/'config_p0.json'
good=subprocess.run([sys.executable,str(entry),'--identity-check-only'],capture_output=True,text=True)
bad=json.loads(config.read_text()); bad['task_id']='TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01'
path=OUT/'wrong_task_identity_only.json'; dump(path,bad)
before=sorted(x.name for x in OUT.glob('p0_*'))
wrong=subprocess.run([sys.executable,str(entry),'--config',str(path),'--identity-check-only'],capture_output=True,text=True)
after=sorted(x.name for x in OUT.glob('p0_*'))
report={'task_id':TASK,'report_id':REPORT,'entry_sha256':sha(entry),'helper_sha256':sha(CODE/'native_common.py'),
 'config_sha256':sha(config),'good':{'code':good.returncode,'stdout':good.stdout,'stderr':good.stderr},
 'wrong_b1':{'code':wrong.returncode,'stdout':wrong.stdout,'stderr':wrong.stderr},
 'no_science_output_created':before==after,
 'pass':good.returncode==0 and wrong.returncode==2 and 'task_id mismatch' in wrong.stdout and before==after}
dump(OUT/'identity_guard_test.json',report); print(json.dumps(report)); raise SystemExit(0 if report['pass'] else 1)
