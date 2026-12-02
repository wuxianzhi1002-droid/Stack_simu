"""Deterministic calibration-transfer sensitivities, not a residual ensemble."""
import argparse
import json
import numpy as np
from pathlib import Path
from metrology_validation_20260914 import DiagnosticModel, P0, DATA, dump, table, digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    with np.load(sorted(DATA.glob('*.npz'))[0], allow_pickle=False) as data:
        config = json.loads(str(data['config_json']))
    model = DiagnosticModel(config)
    y, jac = model.predict(P0, jac=True)
    inverse = np.linalg.pinv(jac)
    w = model.reported
    modes = {
        'constant_offset_1pm': np.full_like(w, .001),
        'relative_scale_1ppm': w * 1e-6,
        'relative_scale_3ppm': w * 3e-6,
        'relative_scale_10ppm': w * 1e-5,
        'quadratic_zero_mean_1pm_RMS': ((w-400)/200)**2,
        'sinusoidal_period_100nm_1pm_RMS': np.sin(2*np.pi*(w-200)/100),
        'sinusoidal_period_20nm_1pm_RMS': np.sin(2*np.pi*(w-200)/20),
    }
    for name in list(modes):
        if 'RMS' in name:
            curve = modes[name] - np.mean(modes[name])
            modes[name] = curve / np.sqrt(np.mean(curve**2)) * .001
    rows = []
    for name, curve in modes.items():
        # Centered derivative along the explicitly declared deterministic mode.
        perturbation = (model.predict(P0, curve) - model.predict(P0, -curve)) / 2
        shift = inverse @ perturbation
        residual = perturbation - jac @ shift
        rows.append({'mode': name, 'wavelength_RMS_pm': float(np.sqrt(np.mean(curve**2))*1000),
                     'Air_shift_nm': float(shift[0]),
                     'HSQ_shift_nm': float(shift[1]), 'PSS_shift_nm': float(shift[2]),
                     'SOC_shift_nm': float(shift[3]), 'TiO2_shift_nm': float(shift[4]),
                     'unabsorbed_spectral_RMSE': float(np.sqrt(np.mean(residual**2)))})
    table(out/'wavelength_transfer_modes.csv', rows)
    dump(out/'manifest.json', {
        'status': 'complete', 'source_sha256': digest(__file__),
        'scope': 'Deterministic local-linear sensitivities at nominal structure; same parallel diagnostic model; not random high-order residual ensemble, not nonlinear global fits.',
        'interpretation': 'These residual modes can remain after calibration or appear as reference-to-sample drift; identical RMS does not imply identical Air or film error.'})
    print(json.dumps(rows, indent=2))


if __name__ == '__main__':
    main()
