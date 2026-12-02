"""Persist local port-control logs/tiny arrays/provenance; never runs optics."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import numpy as np
from incident_port import legacy_port, ideal_imaged_aperture_port
from test_incident import tiny_cavity

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    command = [sys.executable, '-m', 'unittest', '-v', 'test_incident']
    run = subprocess.run(command, cwd=HERE, capture_output=True, timeout=60)
    (args.output/'tests.stdout').write_bytes(run.stdout)
    (args.output/'tests.stderr').write_bytes(run.stderr)
    array_path = args.output/'tiny_control_fields.npz'
    if run.returncode == 0:
        c, mask = tiny_cavity()
        np.savez_compressed(array_path, x_m=c.x, y_m=c.y, wavelength_nm=c.w, medium_index=c.nr,
                            legacy_ex_ey=legacy_port(np, c).ex_ey,
                            ideal_pol0_ex_ey=ideal_imaged_aperture_port(np, c, 0, np.sqrt(mask), plane_wave_flux_density=1.).ex_ey,
                            ideal_pol1_ex_ey=ideal_imaged_aperture_port(np, c, 1, np.sqrt(mask), plane_wave_flux_density=1.).ex_ey)
        with np.load(array_path, allow_pickle=False) as z:
            assert z['ideal_pol0_ex_ey'].shape == (2, 8, 8)
            assert z['ideal_pol0_ex_ey'].dtype == np.complex128
            assert np.array_equal(z['legacy_ex_ey'], c.incident)
            assert all(np.isfinite(z[name]).all() for name in z.files)
    names = ['incident_port.py', 'test_incident.py', 'validate_incident.py']
    dependencies = [ROOT/'work/02_analysis_code/system_realism_stage2_design_20261019_v1/design.json',
                    ROOT/'work/02_analysis_code/open_optics_tilt_relay_20261002/spatial.py']
    manifest = dict(version=HERE.name, status='LOCAL_RF_PORT_ALGEBRA_CONTROLS_ONLY',
                    returncode=run.returncode, command=command, cwd=str(HERE),
                    python=sys.version, numpy=np.__version__, platform=platform.platform(), random_seed=None,
                    source_files={name: hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in names},
                    read_only_provenance={str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest() for f in dependencies},
                    tiny_arrays_sha256=hashlib.sha256(array_path.read_bytes()).hexdigest() if array_path.exists() else None,
                    GPU_executed=False, cavity_NUFFT_executed=False, fullband_qualified=False,
                    real_OAP_or_ZBF_validated=False, source_collection_throughput_calculated=False,
                    old_field_GPU_regression_passed=False, production_release=False,
                    normalization='new ideal control specifies relative PRE-aperture plane flux density; legacy copy unscaled',
                    geometry='RF z=0 global tangential Ex/Ey, lossless incident medium, no implicit resampling',
                    limits=['no upstream source/OAP propagation', 'no actual raw detector adapter',
                            'no actual external field importer or coordinate conversion',
                            'local tiny algebra is not GPU/space/mode/spectral qualification'])
    (args.output/'incident_manifest.json').write_text(json.dumps(manifest, indent=2, allow_nan=False), encoding='utf-8')
    print(run.stderr.decode(errors='replace'))
    print(json.dumps(dict(returncode=run.returncode, GPU_executed=False, production_release=False)))
    raise SystemExit(run.returncode)


if __name__ == '__main__':
    main()
