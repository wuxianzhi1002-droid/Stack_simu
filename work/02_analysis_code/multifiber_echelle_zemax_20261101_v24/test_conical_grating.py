"""v24 retains v23 native fixture and converts numpy scalar diagnostics to JSON."""
from pathlib import Path
import importlib.util,json,hashlib
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];P=C.with_name('multifiber_echelle_zemax_20261101_v23')/'test_conical_grating.py'
sp=importlib.util.spec_from_file_location('conical_fixture_v23',P);v23=importlib.util.module_from_spec(sp);sp.loader.exec_module(v23)
v23.OUT=ROOT/'work/04_results_and_datasets'/C.name;v23.MODELS=ROOT/'work/01_simulation_models'/C.name
def serial(x):
 if isinstance(x,np.generic):return x.item()
 if isinstance(x,dict):return {k:serial(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [serial(v) for v in x]
 return x
def dump(p,x):
 x=serial(x);x['wrapper_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();x['native_fixture_dependency_sha256']=hashlib.sha256(P.read_bytes()).hexdigest()
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,allow_nan=False),encoding='utf-8')
v23.b.dump=dump
if __name__=='__main__':raise SystemExit(v23.main())
