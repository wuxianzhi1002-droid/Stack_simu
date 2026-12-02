"""Correct the failed spectral surrogate: analytic dispersive TMM factors.

Retains the failed result unchanged. Uses existing independent direct-field
holdouts; no fit optimizer, nuisance bounds or threshold changes.
"""
import argparse
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from spatial import remove_central_factors,restore_central_factors,reconstruct
from run_tests import save

def main(out):
    a=np.load(out/'gram_knots.npz');test=np.load(out/'spectral_holdout.npz')
    geom=remove_central_factors(a['grams'],a['knots_nm'])
    spline=CubicSpline(a['knots_nm'],geom,axis=0)
    grams=restore_central_factors(spline(test['w_nm']),test['w_nm'])
    pred=np.array([reconstruct(grams[:,j],test['w_nm']) for j in range(grams.shape[1])]).T
    err=pred-test['exact'];maxerr=np.max(abs(err),axis=0);names=list(a['case_names'])
    report={'cases':names,'wavelengths_nm':test['w_nm'],'errors':err,
       'max_abs_R_per_case':maxerr,'criterion_max_abs_R':2e-5,
       'nominal_pass':bool(maxerr[names.index('nominal')]<2e-5),
       'method':'Analytic complex TMM coefficient for every path and wavelength; interpolate geometry-only Gram, restore exact cavity carrier.',
       'why_previous_failed':'Film reflection phase is not slow enough on a 5 nm grid, especially at 200-210 nm. Prior spectral_gate.json remains failed.',
       'scope':'40 direct-field withheld wavelengths; finite grid/box uncertainty remains; not uniform-error proof.'}
    save(out/'spectral_gate_factored.json',report)
    np.savez_compressed(out/'geometry_gram.npz',knots_nm=a['knots_nm'],geometry=geom,case_names=names)
    print(report['nominal_pass'],maxerr,flush=True)
    if not report['nominal_pass']:raise RuntimeError('Factored surrogate gate failed')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args();main(Path(args.out))
