"""Fast TMM/local-gap ROI inverse ONLY. Never calls spatial propagation.

This is the qualified analytic proxy promoted to an explicitly approximate
inverse model, not the full model renamed. Shared films known, local gap
L0+x*tan(beta_x)+y*tan(beta_y), uniform circular ROI average, original ILS.
"""
import argparse
import hashlib
import json
from pathlib import Path
import time
import numpy as np
from backend import SpatialBackend
from inverse import search
from source_bridge import verify_sources,gpu_source_hashes,availability
from run_gpu import fingerprint

def execute(config,observations,output,backend='cuda',qualification=None):
    output=Path(output)
    if output.exists():raise ValueError('Preserve previous result: choose fresh output')
    output.mkdir(parents=True)
    begin=time.perf_counter(); b=SpatialBackend(config,backend=backend)
    if backend=='cuda':
        gate=json.loads(Path(qualification).read_text())
        if not (gate.get('inverse_qualified') and gate['sources']==verify_sources() and
                gate['gpu_sources']==gpu_source_hashes() and gate['config_sha256']==fingerprint(b.p) and gate['runtime']==availability()):
            raise RuntimeError('GPU TMM callback qualification mismatch')
    with np.load(observations,allow_pickle=False) as a:
        if not np.array_equal(a['wavelength_nm'],b.axis):raise ValueError('Wavelength axis mismatch')
        b.set_observations(a['spectra'])
    def forbidden(*args,**kwargs):raise RuntimeError('TMM-only inverse MUST NOT call full spatial model')
    b.node=forbidden; b.predict_device=forbidden
    b.synchronize(); setup=time.perf_counter()-begin
    began=time.perf_counter(); stages={}
    def notify(stage,*values):
        elapsed=time.perf_counter()-began
        if stage=='proxy_fit' and 'profile_seconds' not in stages:stages['profile_seconds']=elapsed
        row=dict(stage=stage,values=list(values),elapsed_seconds=elapsed)
        (output/'progress.json').write_text(json.dumps(row),encoding='utf-8');print(json.dumps(row),flush=True)
    candidates,rows,grid,cost=search(b,notify)
    b.synchronize(); search_seconds=time.perf_counter()-began
    u=candidates[0]
    start=time.perf_counter(); predicted=b.proxy_device(u); residual=predicted-b.observed;b.synchronize()
    final_seconds=time.perf_counter()-start
    joint=dict(parameters=u.tolist(),RMSE=float(b.xp.sqrt(b.xp.mean(residual**2))),max_abs_R=float(b.xp.max(abs(residual))),
               optimizer_success=rows[0]['success'],nfev=rows[0]['nfev'],
               method='TMM+local wedge circular ROI analytic averaging, strict ILS; NO full spatial correction')
    np.savez_compressed(output/'joint_spectra.npz',wavelength_nm=b.axis,observed=b.host(b.observed),predicted=b.host(predicted),residual=b.host(residual))
    np.savez_compressed(output/'global_profile.npz',L_um=grid,proxy_MSE=cost)
    (output/'search.json').write_text(json.dumps(dict(rows=rows,candidates=[c.tolist() for c in candidates]),indent=2))
    summary=dict(joint=joint,elapsed_seconds=search_seconds+final_seconds,setup_seconds=setup,search_seconds=search_seconds,
                 final_response_seconds=final_seconds,total_seconds=time.perf_counter()-begin,backend=backend,spatial_forward_calls=0,
                 candidate_starts=14,profile_points=501,scope='Approximate inverse: ignores finite beam/pupil/angular-spatial mixing; model mismatch must be audited',
                 prediction_model='TMM/multipath coefficients + local gap + uniform ROI average + source/QE/ILS')
    manifest=dict(configuration=b.p,sources=verify_sources(),gpu_sources=gpu_source_hashes(),runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  observation_sha256=hashlib.sha256(Path(observations).read_bytes()).hexdigest(),precision='float64/complex128')
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2))
    (output/'summary.json').write_text(json.dumps(summary,indent=2))
    notify('completed');return summary

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--config',type=Path);parser.add_argument('--observations',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True);parser.add_argument('--qualification',type=Path)
    parser.add_argument('--checkpoint-dir',type=Path,help='Ignored compatibility option: TMM inverse has no spatial checkpoints')
    parser.add_argument('--backend',choices=['cuda','numpy-diagnostic'],default='cuda');args=parser.parse_args()
    cfg=json.loads(args.config.read_text()) if args.config else {}
    print(json.dumps(execute(cfg,args.observations,args.output,args.backend,args.qualification),indent=2))
