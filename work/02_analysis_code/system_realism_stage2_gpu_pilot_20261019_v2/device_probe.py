"""Slurm-only allocation/device metadata; no numerical forward or GPU benchmark."""
from pathlib import Path
import argparse
import json
import os
import platform
import subprocess
import sys


def probe(mode):
    assert os.environ.get('SLURM_JOB_ID'), 'Device check is compute-job only'
    result = dict(mode=mode, job_id=os.environ['SLURM_JOB_ID'], hostname=platform.node(),
                  executable=sys.executable, python=sys.version,
                  environment={key: os.environ.get(key) for key in
                    ['CUDA_VISIBLE_DEVICES', 'CUDA_DEVICE_ORDER', 'SLURM_JOB_GPUS', 'SLURM_STEP_GPUS',
                     'SLURM_GPUS_ON_NODE', 'SLURM_JOB_NODELIST', 'SLURM_JOB_PARTITION']},
                  device_files=[str(path) for path in Path('/dev').glob('nvidia*')],
                  overrides_device_visibility=False, physical_model_executed=False)
    if mode == 'gpu':
        try:
            run = subprocess.run(['nvidia-smi', '--query-gpu=index,name,uuid,driver_version',
                                  '--format=csv,noheader'], capture_output=True, timeout=15)
            result['nvidia_smi'] = dict(returncode=run.returncode, stdout=run.stdout.decode(errors='replace'),
                                        stderr=run.stderr.decode(errors='replace'))
        except Exception as exc:
            result['nvidia_smi'] = dict(error=repr(exc))
        try:
            import cupy as cp
            count = cp.cuda.runtime.getDeviceCount()
            result.update(cupy=cp.__version__, visible_devices=count)
            result['passed'] = count == 1
            if count == 1:
                properties = cp.cuda.runtime.getDeviceProperties(cp.cuda.runtime.getDevice())
                name = properties['name']
                result['gpu_name'] = name.decode() if isinstance(name, bytes) else name
        except Exception as exc:
            result.update(passed=False, error=repr(exc))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['metadata', 'gpu'], required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = probe(args.mode)
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
    print(json.dumps(result), flush=True)
    if args.mode == 'gpu' and not result['passed']:
        raise SystemExit('Allocated GPU not visible; no CPU fallback, physical model not started')


if __name__ == '__main__':
    main()
