"""Slurm-only direct spatial closure + original failing case full-band smoke."""
import argparse
import hashlib
import json
from pathlib import Path
import time
import numpy as np
from run_batch import HERE, SpatialBackend, capture_wavelength, cubic_sample, run_inverse, save
from source_bridge import verify_sources, gpu_source_hashes, availability

def main(out):
    if out.exists():raise ValueError('Fresh output required')
    out.mkdir(parents=True);started=time.perf_counter()
    def notify(stage,**kw):
        save(out/'progress.json',dict(stage=stage,elapsed_seconds=time.perf_counter()-started,**kw))
        print(stage,kw,flush=True)
    try:
        base=json.loads((HERE/'baseline_manifest.json').read_text())['configuration']
        p={**base,'gap_um':99.87,'beta_x_deg':-.002,'beta_y_deg':.003,'hsq_nm':37.,'pss_nm':4.,'soc_nm':32.,'tio2_nm':48.}
        u=np.array([99.87,-.002,.003])
        notify('initialize_original_failure_case')
        b=SpatialBackend(p)
        samples=[200.,218.80602712798847,251.553117647,400.,600.]
        closures=[]
        for w in samples:
            direct=b.node(w,u,normalized=False)
            normalized=b.node(w,u)
            restored=normalized*b.normalization_factors(b.xp.asarray([w]))[0,None]
            err=float(b.host(b.xp.max(abs(restored-direct))))
            closures.append(dict(wavelength_nm=w,direct_Gram_max_abs=err))
        if max(r['direct_Gram_max_abs'] for r in closures)>1e-9:
            raise RuntimeError('Normalized path/direct spatial closure failed')
        save(out/'path_closure.json',dict(passed=True,closures=closures))
        # CPU/GPU independent scalar closure on reduced grid, five wavelengths.
        small={**p,'grid':256,'pupil_radial':32,'pupil_azimuthal':128,'roi_radial':12,'roi_azimuthal':48}
        gpu=SpatialBackend(small);cpu=SpatialBackend(small,backend='numpy-diagnostic')
        parity=[]
        for w in samples:
            gg=gpu.host(gpu.node(w,u)*gpu.normalization_factors(gpu.xp.asarray([w]))[0,None])
            cc=cpu.node(w,u,normalized=False)
            parity.append(float(np.max(abs(gg-cc))))
        if max(parity)>1e-9:raise RuntimeError('Stable CPU/GPU direct closure failed')
        save(out/'CPU_GPU_closure.json',dict(passed=True,errors=parity))
        del gpu,cpu
        b.sampling_diagnostics_path=out/'wavelength_sampling_diagnostics.json';capture_wavelength(b)
        notify('failure_case_fullband_generation')
        spectrum=b.host(b.predict_device(u,lambda i,n,w:notify('spatial_nodes',node=i,total=n)))
        np.savez_compressed(out/'observations.npz',wavelength_nm=b.axis,spectra=spectrum)
        # Same-grid holdouts across entire band + formerly smallest factor.
        waves=np.unique(np.r_[np.linspace(200.137,599.731,49),218.80602712798847])
        direct_checks=[]
        for w in waves:
            direct=b.eq.reconstruct_current(b.node(w,u,normalized=False)[None],b.xp.asarray([w]),p)
            interpolated=b.raw_at([w],u)
            direct_checks.append(float(b.host(b.xp.max(abs(direct-interpolated)))))
        if max(direct_checks)>2e-5:raise RuntimeError('Direct spatial spectral holdout gate failed')
        # Old successful fullband observation has independent truth/config.
        pa={**base,'gap_um':100.24,'beta_x_deg':.0013,'beta_y_deg':-.0009,'hsq_nm':23.,'pss_nm':17.,'soc_nm':47.,'tio2_nm':33.}
        old=HERE.parents[2]/'work/04_results_and_datasets/multi_roi_stage3_1689638/interior_A/observations.npz'
        a=SpatialBackend(pa)
        nominal=a.host(a.predict_device([100.24,.0013,-.0009],lambda i,n,w:notify('old_success_closure_nodes',node=i,total=n)))
        with np.load(old,allow_pickle=False) as archive:legacy_error=float(abs(nominal-archive['spectra']).max())
        if legacy_error>1e-9:raise RuntimeError('Old-success fullband closure failed')
        del a
        # Verify cubic evaluator polynomial reproduction without optics.
        grid=np.linspace(0,1,101);loc=np.linspace(.1,.9,99)
        cubic_error=float(abs(cubic_sample(np,grid,grid**3,loc)-loc**3).max())
        if cubic_error>1e-12:raise RuntimeError('Cubic pixel sampler unit test failed')
        notify('blind_inverse_smoke')
        inverse=run_inverse(out/'observations.npz',out/'inverse',20261012)
        if not inverse['best']['success']:raise RuntimeError('Smoke blind inverse did not converge')
        result=dict(passed=True,closures=closures,CPU_GPU_direct_max_abs=parity,
            spectral_holdout_max_abs=max(direct_checks),old_success_fullband_max_abs=legacy_error,
            wavelength_sampling_checks=b.wavelength_sampling_checks,cubic_polynomial_error=cubic_error,
            inverse_summary=inverse,sources=verify_sources(),gpu_sources=gpu_source_hashes(),runtime=availability(),
            stable_backend_sha256=hashlib.sha256((HERE/'stable_backend.py').read_bytes()).hexdigest(),
            elapsed_seconds=time.perf_counter()-started,limits='Smoke and sampled closure, not full bounds physical/precision certification')
        save(out/'qualification.json',result);save(HERE/'smoke_gate.json',result)
        notify('completed')
    except Exception as exc:notify('failed',error=str(exc));raise

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True)
    main(ap.parse_args().output)
