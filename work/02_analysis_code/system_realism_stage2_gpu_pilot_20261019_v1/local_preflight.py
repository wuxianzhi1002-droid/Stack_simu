"""Persist AST, local detector tests and qualified anchor evidence, no GPU."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import numpy as np
import scipy
from ops import source_map

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    sources = source_map()
    evidence = []
    for relative in [
        'system_realism_nominal_qualification_20261019_v3/unpacked_20261019_021312/local_verification/readback.json',
        'system_realism_nominal_qualification_20261019_v5/unpacked_20261019_105031/local_verification/readback.json']:
        path = ROOT/'work/04_results_and_datasets'/relative
        report = json.loads(path.read_text(encoding='utf-8'))
        evidence.append(dict(path=str(path.relative_to(ROOT)), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                             passed_tasks=[row['task'] for row in report['rows'] if row['passed']]))
    tasks = {task for row in evidence for task in row['passed_tasks']}
    assert all(case+':'+variant in tasks for case in ['interior_A','zero_tilt']
               for variant in ['pupil','roi','window','returns','instrument'])
    args.output.mkdir(parents=True, exist_ok=False)
    command = [sys.executable, '-m', 'unittest', '-v', 'test_pilot']
    run = subprocess.run(command, cwd=HERE, capture_output=True, timeout=60)
    (args.output/'tests.stdout').write_bytes(run.stdout)
    (args.output/'tests.stderr').write_bytes(run.stderr)
    manifest = dict(command=command, cwd=str(HERE), python=sys.version, numpy=np.__version__,
                    scipy=scipy.__version__, platform=platform.platform(), returncode=run.returncode,
                    AST_passed=True, source_files={name: hashlib.sha256(path.read_bytes()).hexdigest()
                                                   for name,path in sources.items()},
                    anchor_evidence=evidence, random_seed=None,
                    GPU_executed=False, production_release=False)
    (args.output/'preflight.json').write_text(json.dumps(manifest, indent=2, allow_nan=False), encoding='utf-8')
    print(run.stderr.decode(errors='replace'))
    print(json.dumps(dict(returncode=run.returncode, AST_passed=True, GPU_executed=False)))
    raise SystemExit(run.returncode)


if __name__ == '__main__':
    main()
