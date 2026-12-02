"""Static/real-import source-schema audit of frozen root C2 runner. No optical trace."""
from pathlib import Path
import ast,json,hashlib,importlib.util,subprocess,sys,numpy as np
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def functions(p):return {x.name:x for x in ast.parse(p.read_text(encoding='utf-8-sig')).body if isinstance(x,ast.FunctionDef)}
def dump(x):return ast.dump(x,include_attributes=False)
tests={};details={}
for before,after,changed in [('executor/c1a/run_b2_c1a_v1.py','review/run_b2_c2a_v2.py',{'sample_case','run_case'}),('executor/c1a/run_b3b_c1a_v1.py','review/run_b3b_c2a_v2.py',{'run_exit_increment','run'})]:
 a,b=functions(T/before),functions(T/after);d={n:dump(a[n])==dump(b[n]) for n in a if n not in changed};tests[after+'_all_other_functions_unchanged']=all(d.values());details[after]=d
old=(T/'executor/c1a/run_b2_c1a_v1.py').read_text(encoding='utf-8');new=(T/'review/run_b2_c2a_v2.py').read_text(encoding='utf-8');tests['B2_entire_native_body_unchanged']=old[old.index(' K=2e6'):old.index(' summary=')]==new[new.index(' K=2e6'):new.index(' summary=')]
class Normalize(ast.NodeTransformer):
 def visit_Tuple(self,node):
  node=self.generic_visit(node);node.elts=[x for x in node.elts if not(isinstance(x,ast.Constant) and x.value=='sampling_config_id')];return node
 def visit_Dict(self,node):
  node=self.generic_visit(node);pairs=[(k,v) for k,v in zip(node.keys,node.values) if not(isinstance(k,ast.Constant) and k.value=='sampling_config_id')];node.keys=[x[0] for x in pairs];node.values=[x[1] for x in pairs];return node
 def visit_Name(self,node):return ast.Constant(value=23445) if node.id=='EXPECTED_COUNT' else node
a=functions(T/'executor/c1a/run_b3b_c1a_v1.py');b=functions(T/'review/run_b3b_c2a_v2.py')
for n in ['run','run_exit_increment']:tests['B3_'+n+'_only_count_identity_metadata']=dump(a[n])==dump(Normalize().visit(b[n]))
R=load('r',T/'review/run_C2a_red_native_v2.py');source,Q,B2,B3,N=R.prepare_interfaces();tests['ROOT_TASK_imports']=R.ROOT.resolve()==ROOT.resolve() and B2.ROOT.resolve()==ROOT.resolve() and B3.ROOT.resolve()==ROOT.resolve();tests['new_IO_only']=all(p.resolve().is_relative_to((T/'executor/c2a').resolve()) for p in [B2.OUT,B2.LOG,B2.CHECK,B3.RAW,B3.RES,B3.LOG,B3.MODELS])
rays,ids=B2.sample_case(591.891889820279,64,48,Q);fn=functions(T/'review/run_b2_c2a_v2.py')['run_case'];save=next(c for c in ast.walk(fn) if isinstance(c,ast.Call) and isinstance(c.func,ast.Attribute) and c.func.attr=='savez_compressed');explicit={k.arg for k in save.keywords if k.arg};tests['source_save_keyword_disjoint']=not (set(ids)&explicit);tests['source_row_added_once']='source_row_id' in explicit and 'source_row_id' not in ids;tests['dynamic_hook_count']=len(ids['ray_id'])==46645 and len(np.unique(ids['ray_id']))==46645
p=subprocess.run([sys.executable,'-B','-X','utf8',str(T/'review/run_C2a_red_native_v2.py')],cwd=ROOT,capture_output=True,text=True,encoding='utf-8');tests['default_native_guard']=p.returncode!=0 and 'PREP_ONLY' in p.stderr
out=dict(task_id='TASK_OPTILAND_MAROONX_UNSLICED_20261116_01',passed=all(tests.values()),tests=tests,unchanged_functions=details,files={rel:hashlib.sha256((T/rel).read_bytes()).hexdigest() for rel in ['review/run_b2_c2a_v2.py','review/run_b3b_c2a_v2.py','review/run_C2a_red_native_v2.py']},scope='Real import/path/schema + AST physical-body comparison and execution guard only; no native ray tracing.')
(T/'review/C2a_root_code_audit_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False));assert out['passed']
