"""Small same-equation CPU/GPU closure, executed only on the approved GPU host."""
from pathlib import Path
import hashlib
import json
import os
import sys
import time

def main():
    assert os.environ.get('CLOUD_RUN_ID') and os.environ.get('CUDA_VISIBLE_DEVICES')=='0'
    root=Path(os.environ['PROJECT_ROOT'])
    frozen=root/'dependencies/system_realism_stage01_20261017_v2/frozen_snapshot'
    sys.path.insert(0,str(frozen/'work/02_analysis_code/multi_roi_gpu_20261010'))
    import numpy as np
    import cupy as cp
    import finufft,cufinufft
    from source_bridge import build_equations,verify_sources
    assert cp.cuda.runtime.getDeviceCount()==1
    values=[];started=time.monotonic()
    for xp,transform,gpu in [(np,finufft,False),(cp,cufinufft,True)]:
        eq=build_equations(xp,transform,gpu=gpu)
        cavity=eq.Cavity(400.,n=128,side_m=1.6e-3,beta_deg=(.0013,-.0009),theta_deg=(.1,0.),
                        parameters_nm=xp.asarray([100240.,23.,17.,47.,33.],dtype=xp.float64),
                        beam_diameter_m=1e-3,beam_profile='hard')
        paths=cavity.paths(returns=12)
        gram=eq.gram_many(cavity,paths,.0125,pupil_radial=16,pupil_azimuthal=64,
                          roi_radial=6,roi_azimuthal=24,roi_centers_m=[(0.,0.),(.00025,0.)])
        host=lambda a:cp.asnumpy(a) if gpu else np.asarray(a)
        values.append(dict(paths=host(paths),gram=host(gram)))
        if gpu:cp.cuda.Stream.null.synchronize()
        del eq,cavity,paths,gram
    differences={}
    for name in values[0]:
        a,b=values[0][name],values[1][name]
        assert a.dtype==b.dtype==np.complex128 and a.shape==b.shape
        assert np.isfinite(a).all() and np.isfinite(b).all()
        differences[name]=float(np.max(np.abs(a-b)))/max(float(np.max(np.abs(a))),1.)
    assert max(differences.values())<=1e-9,differences
    result=dict(passed=True,run_id=os.environ['CLOUD_RUN_ID'],maximum_relative_errors=differences,
                threshold=1e-9,frozen_CPU_sources=verify_sources(),precision='float64/complex128',
                scope='same frozen equations n128 diagnostic; full-size cached-mode controls run next',
                elapsed_seconds=time.monotonic()-started)
    with (root/'output'/('cloud_cpu_gpu_'+os.environ['CLOUD_RUN_ID']+'.json')).open('x') as stream:
        json.dump(result,stream,indent=2)
    print('CLOUD_CPU_GPU_CONTROL_PASSED '+json.dumps(result),flush=True)
    cp.get_default_memory_pool().free_all_blocks()

if __name__=='__main__':main()
