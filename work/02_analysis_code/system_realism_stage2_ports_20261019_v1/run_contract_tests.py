"""Persist the exact local test output/environment/hashes; refuse overwrite."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    command = [sys.executable, '-m', 'unittest', '-v', 'test_ports']
    p = subprocess.run(command, cwd=HERE, capture_output=True, timeout=60)
    (args.output / 'tests.stdout').write_bytes(p.stdout)
    (args.output / 'tests.stderr').write_bytes(p.stderr)
    names = ['power_contract.py', 'receiver_port.py', 'test_ports.py', 'run_contract_tests.py']
    dependencies = [
        ROOT / 'work/02_analysis_code/system_realism_stage2_design_20261019_v1/design.json',
        ROOT / 'work/02_analysis_code/system_realism_nominal_qualification_20261019_v5/streaming.py',
        ROOT / 'work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/continuous_receiver.py']
    manifest = dict(version=HERE.name, status='LOCAL_CONTRACT_TESTS_ONLY',
                    returncode=p.returncode, command=command, cwd=str(HERE),
                    python=sys.version, platform=platform.platform(), numpy=np.__version__,
                    source_files={name: hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in names},
                    read_only_equation_provenance={str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                                   for path in dependencies},
                    random_seed=None, deterministic_tiny_controls=True,
                    GPU_executed=False, old_field_GPU_regression_passed=False,
                    fullband_qualified=False, production_release=False,
                    limits=['no_external_illumination_field_importer', 'no_OAP_or_ZBF_propagation',
                            'no_actual_raw_detector_adapter', 'no_Gaussian_mode_table_yet',
                            'CPU_explicit_finite_sums_are_not_GPU_or_spatial_convergence_qualification'])
    (args.output / 'contract_manifest.json').write_text(json.dumps(manifest, indent=2, allow_nan=False), encoding='utf-8')
    print(p.stderr.decode(errors='replace'))
    print(json.dumps(dict(returncode=p.returncode, GPU_executed=False, production_release=False)))
    raise SystemExit(p.returncode)


if __name__ == '__main__':
    main()
