"""Independent raw spatial holdouts for the exact pilot configuration."""
import hashlib
import json
import numpy as np
from scipy.interpolate import CubicSpline
from run import OUT, WINDOWS, Window, config, direct_grams, central_factors, reconstruct_current

def main():
    truth = np.array(json.loads((OUT/'generation.json').read_text(encoding='utf-8'))['truth_parameters'])
    rows = []
    for start, stop in WINDOWS:
        window = Window(start, stop)
        p = config(truth, start, stop)
        key = hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()[:20]
        with np.load(OUT/('spatial_'+key+'.npz')) as cache:
            interpolation = CubicSpline(cache['knots'], cache['geometry'], axis=0)
        for wave in [start+.26, start+1.13]:
            _, actual = direct_grams(wave, p)
            predicted = reconstruct_current(interpolation([wave])*central_factors([wave],p)[:,None],np.array([wave]),p)[0]
            rows.append(dict(wavelength_nm=wave,per_roi_difference_R=abs(actual-predicted).tolist(),max_abs_R=float(np.max(abs(actual-predicted)))))
            print(rows[-1], flush=True)
    result = dict(checks=rows, threshold_R=2e-5, max_abs_R=max(r['max_abs_R'] for r in rows),
                  scope='Six direct monochromatic spatial holdouts, not exhaustive interpolation certification and not an instrument-output noise threshold')
    result['pass'] = result['max_abs_R'] < result['threshold_R']
    (OUT/'spectral_node_gate.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__ == '__main__': main()
