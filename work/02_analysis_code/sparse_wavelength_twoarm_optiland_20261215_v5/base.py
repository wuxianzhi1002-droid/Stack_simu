import os,sys,json,hashlib
from pathlib import Path
for k in ['OMP','MKL','OPENBLAS']:os.environ[k+'_NUM_THREADS']='1'
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
R=D.parents[2]
A=D.parent
B=A.parent/'04_results_and_datasets'
O=B/D.name
O.mkdir(exist_ok=True)
F='external_fts_high_throughput_optiland_20261208_v2'
S='sparse_wavelength_phase_shift_20261211_v2'
V=A/F
T=B/F/'runtime/site-packages'
sys.path[:0]=list(map(str,[T,V,A/S,A/(F[:-1]+'3')]))
def dump(name,a):
 (O/name).write_text(json.dumps(a,indent=2,ensure_ascii=False,default=lambda x:x.tolist()),encoding='utf8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
guard=False
history={}
def audit(event,args):
 global guard
 if event!='open' or guard or not isinstance(args[0],str):return
 guard=True
 try:
  p=Path(os.path.abspath(args[0]))
  if '06_environment' not in p.parts and p.is_relative_to(R) and not (p.is_relative_to(O) or p.is_relative_to(D)) and p.is_file() and p.suffix!='.pyc':
   key=p.relative_to(R).as_posix()
   if key not in history:
    history[key]=sha(p)
    dump('inputs_'+Path(sys.argv[0]).stem+'.json',history)
 finally:guard=False
sys.addaudithook(audit)
import numpy as np,pandas as pd
import optiland_primitives as op,kohler_illuminator_optiland as ko
from importlib.metadata import version
assert version('optiland')=='0.6.1'
import common_baseline as cb
idx=cb.c79_refractive_index
g=read(B/F/'kohler_verification.json')['geometry']
g={k:np.array(v) for k,v in g.items()}
def walk(o):
 if isinstance(o,dict):
  if o.get('config')=='Opt250_Dopt_K10':yield o['wavelengths_nm']
  for v in o.values():yield from walk(v)
K=np.array(next(walk(read(B/S/'m1_8p_band_selection.json'))))
W=np.unique(np.r_[K,250,289,345,400,488,597,600])
if __name__=='__main__':print(K,g.keys(),op._run_unit_tests(),cb.load_frozen_bundle()['theta_opt'])
