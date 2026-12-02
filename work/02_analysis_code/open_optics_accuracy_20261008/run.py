"""Isolated accuracy-first receiver and wavelength convergence experiment."""
from pathlib import Path
import sys, json, time, hashlib, argparse
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.interpolate import CubicSpline
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT/'work/02_analysis_code/open_optics_tilt_relay_20261002'
sys.path.insert(0, str(OLD))
from spatial import Cavity, remove_central_factors, restore_central_factors, reconstruct
from receiver import gram, value, transform_unit_test
threadpool_limits(2)

OUT = ROOT/'work/04_results_and_datasets/open_optics_accuracy_20261008_run01'
OUT.mkdir(parents=True, exist_ok=True)
START = time.perf_counter()
THRESHOLD = 2e-5


def save(name, data):
    (OUT/name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def cavity(w, n=512, side=1.6e-3, profile='hard'):
    return Cavity(w, n=n, side_m=side, beta_deg=(.0008, .0006), beam_profile=profile)


def cached(w, n=512, side=1.6e-3, na=.0125, radial=64, azimuthal=256,
           roi_radial=12, roi_azimuthal=48, profile='hard'):
    key = f'{w:.12f}_{n}_{side:.8f}_{na:.7f}_{radial}_{azimuthal}_{roi_radial}_{roi_azimuthal}_{profile}'
    path = OUT/('gram_'+key+'.npz')
    if path.exists():
        a = np.load(path)
        return a['gram'], float(a['R'])
    tick = time.perf_counter()
    c = cavity(w, n, side, profile)
    paths = c.paths()
    g = gram(c, paths, na, radial, azimuthal, roi_radial, roi_azimuthal)
    r = value(c, g)
    np.savez_compressed(path, gram=g, R=r, elapsed_seconds=time.perf_counter()-tick)
    print('DIRECT', key, 'R', r, 'seconds', round(time.perf_counter()-tick, 2), flush=True)
    return g, r


def pupil_tests():
    tests = []
    for w in [200., 251.55311764705883, 300.137, 400., 500.231, 600.]:
        for na in [.0003, .002]:
            rows = []
            for radial, azimuthal in [(16,64), (32,128), (64,256)]:
                _, r = cached(w, na=na, radial=radial, azimuthal=azimuthal)
                rows.append(dict(radial=radial, azimuthal=azimuthal, R=r))
            error = abs(rows[-1]['R']-rows[-2]['R'])
            tests.append(dict(wavelength_nm=w, NA=na, values=rows,
                              quadrature_difference_R=error, passed=error<THRESHOLD))
            save('pupil_quadrature.json', dict(rows=tests, criterion=THRESHOLD))
    spatial = []
    for w in [200.,251.55311764705883,400.,600.]:
        for na in [.0003,.002,.0125]:
            rows = []
            for n, side in [(512,.0016),(1024,.0016),(768,.0024),(1024,.0032)]:
                _, r = cached(w,n=n,side=side,na=na)
                rows.append(dict(N=n,W_mm=side*1000,R=r))
            differences = dict(N512_to1024=abs(rows[1]['R']-rows[0]['R']),
                               W1p6_to2p4=abs(rows[2]['R']-rows[0]['R']),
                               W2p4_to3p2=abs(rows[3]['R']-rows[2]['R']))
            spatial.append(dict(wavelength_nm=w, NA=na, values=rows,
                                differences_R=differences,
                                passed=max(differences.values())<THRESHOLD))
            save('space_window.json', dict(rows=spatial, criterion=THRESHOLD,
                scope='Window comparisons maintain dx=3.125 um; N refinement separate.'))
    roi = []
    for na in [.0003,.002,.0125]:
        _, r1 = cached(400.,na=na)
        _, r2 = cached(400.,na=na,roi_radial=24,roi_azimuthal=96)
        roi.append(dict(NA=na,difference_R=abs(r2-r1),passed=abs(r2-r1)<THRESHOLD))
    save('roi.json',dict(rows=roi,criterion=THRESHOLD))


def spectral_tests():
    # Fullband nested nodes; no changed physical illumination or larger NA.
    # Identical withheld wavelengths are used for all four spacings.
    waves = np.unique(np.r_[200.,201.137,202.519,251.55311764705883,
        np.linspace(205.731,595.219,35),203.377,249.819,252.227,
        278.163,341.793,388.713,463.113,543.973,598.213,599.347,600.])
    with ThreadPoolExecutor(max_workers=4) as pool:
        exact = np.array([v[1] for v in pool.map(cached,waves)])
    results = []
    for step in [5.,2.5,1.25,.625]:
        knots = np.arange(199.,601.+1e-8,step)
        knots = np.unique(np.r_[knots,601.])
        with ThreadPoolExecutor(max_workers=4) as pool:
            gg = np.array([v[0] for v in pool.map(cached,knots)])[:,None,:,:]
        geometry = remove_central_factors(gg,knots)
        spline = CubicSpline(knots,geometry,axis=0)
        predicted = reconstruct(restore_central_factors(spline(waves),waves)[:,0],waves)
        errors = predicted-exact
        results.append(dict(step_nm=step,knots=len(knots),
            max_abs_R=float(np.max(abs(errors))),rms_R=float(np.sqrt(np.mean(errors**2))),
            worst_wavelength_nm=float(waves[np.argmax(abs(errors))]),
            passed=bool(np.max(abs(errors))<THRESHOLD),errors_R=errors.tolist()))
        save('spectral_convergence.json',dict(wavelengths_nm=waves.tolist(),results=results,
             criterion=THRESHOLD,grid=512,W_mm=1.6,NA=.0125,
             scope='Direct-field holdouts on same finite window; independent spatial gate required.'))
        np.savez_compressed(OUT/f'spectral_{step}.npz',knots_nm=knots,geometry=geometry,
                            holdout_nm=waves,exact_R=exact,predicted_R=predicted)
        print('SPECTRAL',results[-1]['step_nm'],results[-1]['max_abs_R'],flush=True)
    # Preserve original strict ILS and generate spectrum only as numerical output.
    sys.path.insert(0,str(ROOT/'work/02_analysis_code/optical_spectrum_web_20261008'))
    from simulator import instrument,DEFAULT
    axis, model, response = instrument(DEFAULT)
    fine_nm = model.internal_nm
    spectrum = reconstruct(restore_central_factors(spline(fine_nm),fine_nm)[:,0],fine_nm)
    observed = response(spectrum)
    np.savez_compressed(OUT/'fullband_spectrum.npz',wavelength_nm=axis,R=observed,
                        fine_wavelength_nm=fine_nm,fine_R=spectrum)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--stage',choices=['smoke','pupil','spectral'],required=True)
    args=parser.parse_args()
    if args.stage=='smoke':
        error=transform_unit_test()
        save('transform_check.json',dict(relative_complex_error=error,passed=error<1e-10))
        assert error<1e-10
        cached(400.,na=.0003)
        cached(400.,na=.0125)
    elif args.stage=='pupil':pupil_tests()
    else:spectral_tests()
    print('FINISHED',args.stage,'seconds',time.perf_counter()-START,flush=True)
