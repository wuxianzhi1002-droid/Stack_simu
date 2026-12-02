"""Run local metadata controls and save immutable tables/provenance, no optics."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import numpy as np
from mode_tables import build_tables, design_cases

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DESIGN = ROOT / 'work/02_analysis_code/system_realism_stage2_design_20261019_v1/design.json'
PREFLIGHT = ROOT / 'work/04_results_and_datasets/system_realism_stage2_design_20261019_v1/preflight_20261019_v1/design_manifest.json'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    c = json.loads(DESIGN.read_text(encoding='utf-8'))
    plan = json.loads(PREFLIGHT.read_text(encoding='utf-8'))
    design_hash = hashlib.sha256(DESIGN.read_bytes()).hexdigest()
    if plan['source_files']['design.json'] != design_hash or plan['design_cases'] != design_cases(c):
        raise ValueError('Frozen design/preflight differs; review before table generation')
    args.output.mkdir(parents=True, exist_ok=False)
    command = [sys.executable, '-m', 'unittest', '-v', 'test_modes']
    p = subprocess.run(command, cwd=HERE, capture_output=True, timeout=60)
    (args.output/'tests.stdout').write_bytes(p.stdout)
    (args.output/'tests.stderr').write_bytes(p.stderr)
    tables = build_tables(c) if p.returncode == 0 else []
    table_file = args.output/'mode_tables.json'
    if tables:
        table_file.write_text(json.dumps(tables, indent=2, allow_nan=False), encoding='utf-8')
        restored = json.loads(table_file.read_text(encoding='utf-8'))
        if restored != tables:
            raise ValueError('Local mode-table JSON roundtrip failed')
    names = ['mode_tables.py', 'test_modes.py', 'prepare_mode_tables.py']
    manifest = dict(version=HERE.name, status='MODE_TABLE_METADATA_ONLY', returncode=p.returncode,
                    command=command, cwd=str(HERE), python=sys.version, numpy=np.__version__,
                    platform=platform.platform(), random_seed=None, design_sha256=design_hash,
                    preflight_path=str(PREFLIGHT.relative_to(ROOT)),
                    preflight_sha256=hashlib.sha256(PREFLIGHT.read_bytes()).hexdigest(),
                    source_files={name: hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in names},
                    table_file_sha256=hashlib.sha256(table_file.read_bytes()).hexdigest() if tables else None,
                    table_count=len(tables), total_mode_rows=sum(t['polarization_modes'] for t in tables),
                    source_model='achromatic_elliptical_Gaussian_spatially_incoherent_assumption',
                    direction_mapping='provisional_paraxial_delta_theta_minus_source_over_fM_in_legacy_xy_angles',
                    source_angular_radiance_or_stop_throughput_calculated=False,
                    polarization_basis_and_RF_fields_provided=False,
                    GPU_executed=False, optical_mode_convergence_passed=False,
                    fullband_qualified=False, production_release=False)
    (args.output/'mode_manifest.json').write_text(json.dumps(manifest, indent=2, allow_nan=False), encoding='utf-8')
    print(p.stderr.decode(errors='replace'))
    print(json.dumps(dict(returncode=p.returncode, tables=len(tables),
                          mode_rows=manifest['total_mode_rows'], GPU_executed=False)))
    raise SystemExit(p.returncode)


if __name__ == '__main__':
    main()
