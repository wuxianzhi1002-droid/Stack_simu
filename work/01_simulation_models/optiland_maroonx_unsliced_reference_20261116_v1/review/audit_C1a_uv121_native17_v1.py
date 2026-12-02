from pathlib import Path
import json,hashlib,importlib.util
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2];s=importlib.util.spec_from_file_location('N',T/'review/frozen_native_case_audit_v2.py');N=importlib.util.module_from_spec(s);s.loader.exec_module(N)
rows=json.loads((T/'executor/c1a_uv121/results/C1a_uv121_case_index_v1.json').read_text(encoding='utf-8'))['cases'];out=[]
for r in rows:
 p2=ROOT/r['native_B2_raw'];p3=ROOT/r['native_B3_raw'];tests=dict(B2_hash=hashlib.sha256(p2.read_bytes()).hexdigest()==r['native_B2_sha256'],B3_hash=hashlib.sha256(p3.read_bytes()).hexdigest()==r['native_B3_sha256']);a=None
 if r['status']=='new_native':a=N.audit_case(p2,p3,'blue',121,r['lambda_nm']);tests['native_source_body']=a['passed']
 else:tests['reuse_exact']=r['node_index_17'] in (0,8,16)
 out.append(dict(target_case_id=r['target_case_id'],status=r['status'],node_index_17=r['node_index_17'],tests=tests,native_audit=a))
res=dict(cases=out,passed=len(out)==17 and sum(r['status']=='new_native' for r in rows)==14 and all(all(r['tests'].values()) for r in out),scope='m12114 native refinements full source/reflect/phase/Snell/body independently read with shared numerical auditor;3 exact prior source hashes inherited. No native rerun.')
(T/'review/C1a_uv121_native17_audit_v1.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('UV121native',len(out),res['passed'])
