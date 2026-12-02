from pathlib import Path
import ast,json,os,types
T=Path(__file__).resolve().parents[1];source=ast.parse((T/'review/run_C1b_full17_native_v2.py').read_text(encoding='utf-8'));node=next(n for n in source.body if isinstance(n,ast.FunctionDef) and n.name=='write');attempts=[];delays=[]
def replace_once(src,dst):
 attempts.append(1)
 if len(attempts)<3:raise PermissionError('deliberate transient-lock control')
 os.replace(src,dst)
ns=dict(T=T,json=json,os=types.SimpleNamespace(replace=replace_once),time=types.SimpleNamespace(sleep=lambda s:delays.append(s)));exec(compile(ast.Module(body=[node],type_ignores=[]),'writer_control','exec'),ns);dest=T/'review/C1b_writer_retry_control_payload_v1.json';ns['write'](dest,dict(control=True));out=dict(transient_failures_simulated=2,replace_calls=len(attempts),delays_seconds=delays,final_payload=json.loads(dest.read_text(encoding='utf-8')),passed=len(attempts)==3 and json.loads(dest.read_text(encoding='utf-8'))=={'control':True},scope='Only metadata writer function exercised on a new review control file. No native solver or original data mutation.')
(T/'review/C1b_writer_retry_control_v1.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out))
