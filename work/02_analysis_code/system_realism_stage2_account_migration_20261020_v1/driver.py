"""GPU cross-account semantic controls, then the relocated unchanged mode run."""
from pathlib import Path
import gc
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
import numpy as np

ROOT=Path(os.environ['PROJECT_ROOT']).resolve()
JOB=os.environ['SLURM_JOB_ID']


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,indent=2,allow_nan=False)


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
    return module


def main():
    started=time.monotonic();out=ROOT/'output';plan=json.loads((ROOT/'migration_plan.json').read_text())
    try:
        assert JOB.isdigit()
        mode=load('relocated_modes',ROOT/'modes/code/mode_run.py')
        config=json.loads((ROOT/'modes/code/config.json').read_text())
        assert hashlib.sha256((ROOT/'modes/code/config.json').read_bytes()).hexdigest()==plan['unchanged_config_sha256']
        base=json.loads((mode.PILOT/'config.json').read_text())
        sys.path.insert(0,str(mode.PILOT))
        pilot=load('relocated_pilot_control',mode.PILOT/'pilot.py')
        b,_,transform,runtime=pilot.initialize(base)
        assert b.xp.cuda.runtime.getDeviceCount()==1, 'Exactly one Slurm-visible GPU required'
        fresh=out/('migration_control_work_'+JOB);fresh.mkdir(exist_ok=False)
        mode.control(b,pilot,transform,config,base,fresh)
        rows=[]
        for item in plan['additional_mode_controls']:
            directory=out/'mode_cache'/item['cache_key']
            inputs=json.loads((directory/'inputs.json').read_text())
            point=dict(source_xy_m=inputs['source_xy_m'])
            actual,arrays=mode.evaluate(b,pilot,transform,config,base,inputs['case'],inputs['design'],
                                       inputs['wavelength_nm'],point,inputs['polarization'])
            assert mode.cache_key(actual)==item['cache_key'] and mode.canonical(actual)==mode.canonical(inputs)
            differences={}
            with np.load(directory/'response.npz',allow_pickle=False) as expected:
                assert set(arrays)==set(expected.files)
                for name,value in arrays.items():
                    assert value.shape==expected[name].shape and value.dtype==expected[name].dtype
                    assert np.isfinite(value).all()
                    scale=max(float(np.max(np.abs(expected[name]))),np.finfo(float).tiny)
                    differences[name]=float(np.max(np.abs(value-expected[name])))/scale
            assert max(differences.values())<=plan['closure_max_relative'], differences
            rows.append(dict(group=item['group'],cache_key=item['cache_key'],relative_errors=differences))
        device=runtime['availability']
        result=dict(passed=True,job_id=JOB,device=device,original_pilot_control=json.loads((fresh/'frozen_pilot_control.json').read_text()),
                    original_cache_controls=rows,closure_threshold=plan['closure_max_relative'],
                    seed_groups=plan['seed_groups'],seed_cache=plan['seed_cache'],elapsed_seconds=time.monotonic()-started,
                    unchanged_scientific_inputs=True,fullband_qualified=False,real_OAP_validated=False)
        save(out/('migration_control_'+JOB+'.json'),result)
        print('MIGRATION_CONTROL_PASSED '+json.dumps(result),flush=True)
        del b,pilot,transform,runtime,arrays
        gc.collect()
        import cupy as cp
        cp.get_default_memory_pool().free_all_blocks()
        sys.argv=[str(ROOT/'modes/code/mode_run.py'),'--output',str(out)]
        mode.main()
        summary=json.loads((out/'continuation.json').read_text())
        assert summary['job_id']==JOB and summary['completed_groups']>=plan['seed_groups']
        save(out/('migration_job_finished_'+JOB+'.json'),dict(job_id=JOB,passed=True,continuation=summary,
                                                            total_wall_seconds=time.monotonic()-started))
    except Exception as error:
        save(out/('migration_failure_'+JOB+'.json'),dict(job_id=JOB,type=type(error).__name__,message=str(error),
                                                       elapsed_seconds=time.monotonic()-started))
        raise


if __name__=='__main__':main()
