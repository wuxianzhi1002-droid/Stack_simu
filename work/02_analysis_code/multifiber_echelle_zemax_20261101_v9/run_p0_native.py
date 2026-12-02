"""v9 independent coordinate repair, reusing frozen local v8 native implementation.

GetGlobalMatrix's chosen global reference is not assumed to be the source. All
positions and rotations are normalized to surface 0 before vector comparisons.
"""
from pathlib import Path
import hashlib,sys
import numpy as np
CODE=Path(__file__).resolve().parent
ROOT=CODE.parents[2]
V8=CODE.with_name('multifiber_echelle_zemax_20261101_v8')
FROZEN={'native_common.py':'df443a8bc0067b242d7daf7459626d5bf6cdce13957a69ad3b580ad405070af5',
        'run_p0_native.py':'9c8fc5df2787dc75b8208a275864002a13f5a2f4f30533919b40f69a8c4d3fad'}
for name,want in FROZEN.items():
    if hashlib.sha256((V8/name).read_bytes()).hexdigest()!=want: raise RuntimeError('frozen dependency changed: '+name)
sys.path.insert(0,str(V8))
import native_common as nc
import importlib.util
spec=importlib.util.spec_from_file_location('p0_v8_frozen',V8/'run_p0_native.py')
base=importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
raw_frame=nc.frame
def frame(system,index):
    R0,p0=raw_frame(system,0); R,p=raw_frame(system,index)
    return R0.T@R,R0.T@(p-p0)
nc.CODE=CODE; nc.VERSION=CODE.name; nc.OUT=ROOT/'work/04_results_and_datasets'/CODE.name; nc.MODELS=ROOT/'work/01_simulation_models'/CODE.name
nc.frame=frame
for k in ['CODE','VERSION','OUT','MODELS','frame']: setattr(base,k,getattr(nc,k))
if __name__=='__main__': raise SystemExit(base.main())
