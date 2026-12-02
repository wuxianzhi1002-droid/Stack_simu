"""Local full-pilot readback from an unpacked terminal archive, no GPU."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np


def close(a, b, scale=1.):
    error = float(np.max(np.abs(a-b))) / scale
    assert error <= 1e-9, error
    return error


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--snapshot', type=Path, required=True)
    args = ap.parse_args()
    report_path = args.snapshot/'pilot_readback.json'
    assert not report_path.exists(), 'Existing verification report: do not overwrite'
    out = args.snapshot/'output'
    report = json.loads((out/'pilot_report.json').read_text(encoding='utf-8'))
    runtime = json.loads((out/'runtime.json').read_text(encoding='utf-8'))
    assert report['passed'] and len(report['rows']) == 6
    assert runtime['availability']['available'] and runtime['availability']['visible_devices'] == 1
    assert all(v <= 1e-9 for v in runtime['v5_streaming_closure'].values())
    assert all(v <= 1e-9 for v in runtime['transform_batch_closure'].values())
    assert runtime['detector_controls']['unit_reference_legacy_closure_max_abs'] <= 1e-9
    assert runtime['detector_controls']['reference_linear_operator_relative'] <= 1e-9
    assert not report['fullband_qualified'] and not report['production_release']
    expected = {(case,w) for case in ['interior_A','zero_tilt'] for w in [200.,400.,600.]}
    assert {(row['case'],row['wavelength_nm']) for row in report['rows']} == expected
    checks = []
    for row in report['rows']:
        assert row['passed'] and max(row['legacy_gram_max_abs'],row['legacy_ratio_max_abs']) <= 1e-9
        label = f"{row['case']}_{row['wavelength_nm']:g}nm"
        path = out/(label+'.npz')
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row['npz_sha256']
        assert hashlib.sha256((out/(label+'.inputs.json')).read_bytes()).hexdigest() == row['inputs_sha256']
        with np.load(path, allow_pickle=False) as z:
            assert all(np.isfinite(z[name]).all() for name in z.files)
            g = z['legacy_raw_gram']; r = z['legacy_reference_flux']; a = z['legacy_carrier']
            assert g.shape == (5,13,13) and g.dtype == np.complex128 and r.shape == (5,)
            assert np.all(r > 0)
            close(g/r[:,None,None], z['legacy_original_normalized_gram'])
            close(np.einsum('i,rij,j->r',a,g,a.conj()).real/r, z['legacy_ratio'])
            for pol in (0,1):
                gram=z[f'pol{pol}_raw_gram']; carrier=z[f'pol{pol}_carrier']
                sample=z[f'pol{pol}_raw_sample']; ref=z[f'pol{pol}_reference_flux']
                assert gram.shape == (5,13,13) and gram.dtype == np.complex128
                assert sample.shape == ref.shape == (5,) and np.all(ref > 0) and np.all(sample >= 0)
                scale=max(float(np.max(np.abs(gram))), np.finfo(float).tiny)
                close(gram,gram.conj().transpose(0,2,1),scale)
                close(np.einsum('i,rij,j->r',carrier,gram,carrier.conj()).real,sample,max(float(np.max(ref)),np.finfo(float).tiny))
            close(.5*(z['pol0_raw_sample']+z['pol1_raw_sample']),z['sample_total'],max(float(np.max(z['reference_total'])),np.finfo(float).tiny))
            close(.5*(z['pol0_reference_flux']+z['pol1_reference_flux']),z['reference_total'],max(float(np.max(z['reference_total'])),np.finfo(float).tiny))
            close(z['sample_total']/z['reference_total'],z['off_axis_ratio'])
        checks.append(dict(case=row['case'],wavelength_nm=row['wavelength_nm'],readback_passed=True,npz_sha256=row['npz_sha256']))
    result=dict(job_id=report['job_id'],rows=checks,pilot_readback_passed=True,
                scope=report['numerical_gate_scope'],fullband_qualified=False,
                mode_convergence_passed=False,real_OAP_validated=False,production_release=False)
    with report_path.open('x',encoding='utf-8') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
