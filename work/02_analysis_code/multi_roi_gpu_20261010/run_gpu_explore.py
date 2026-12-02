"""Unqualified configurations: forward only, pinned physical core unchanged."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import numpy as np
from explore_contract import resource_policy

# The per-job runner and safety policy are uploaded together; shared GPU
# physics/backend modules remain read-only and hash-pinned in the project tree.
GPU_CODE=Path('/vast/scxl838/multi_roi_gpu_20261010_v01/work/02_analysis_code/multi_roi_gpu_20261010')
sys.path.insert(0,str(GPU_CODE))
from source_bridge import availability,verify_sources,gpu_source_hashes
from backend import SpatialBackend,cpu_web

class ExplorationSpatialBackend(SpatialBackend):
    """Unqualified forward-only angle envelope; pinned base backend stays intact."""
    def __init__(self,config=None,backend='cuda',device_id=0):
        # The pinned validator only admits the qualified +/-0.005-degree set.
        # Validate every other field with it, while setting the two exploratory
        # geometry fields to neutral values during base initialization.
        neutral=dict(config or {})
        neutral['beta_x_deg']=0.
        neutral['beta_y_deg']=0.
        super().__init__(neutral,backend=backend,device_id=device_id)

    def configuration(self,u):
        u=np.asarray(u,dtype=np.float64)
        if u.shape!=(3,) or not np.all(np.isfinite(u)):
            raise ValueError('Expected finite [L_um, beta_x_deg, beta_y_deg]')
        if not (95<=u[0]<=105 and np.all(np.abs(u[1:])<=.2)):
            raise ValueError('Exploration parameters outside [95,105] um / +/-0.2 deg bounds')
        return {**self.p,'gap_um':float(u[0]),'beta_x_deg':float(u[1]),'beta_y_deg':float(u[2])}

def execute(config,qualification,output):
    angles=[config.get('beta_x_deg',0.),config.get('beta_y_deg',0.)]
    if not np.all(np.isfinite(angles)) or np.any(np.abs(angles)>.2):
        raise ValueError('Exploration beta_x/beta_y must be finite and within +/-0.2 degrees')
    neutral=dict(config,beta_x_deg=0.,beta_y_deg=0.)
    p=cpu_web().validate(neutral)
    p.update(beta_x_deg=float(angles[0]),beta_y_deg=float(angles[1]))
    policy=resource_policy(p)
    sources=verify_sources(); status=availability()
    gate=json.loads(Path(qualification).read_text())
    if not (gate.get('gpu_qualified') and gate['sources']==sources and
            gate['gpu_sources']==gpu_source_hashes() and gate['runtime']==status):
        raise RuntimeError('Pinned core/runtime mismatch; exploration does not bypass source checks')
    import cupy as cp
    free,total=cp.cuda.runtime.memGetInfo()
    if policy['estimated_bytes']>.8*free:raise MemoryError('Estimated GPU demand exceeds 80% of available VRAM')
    policy.update(available_bytes=int(free),total_bytes=int(total))
    output=Path(output)
    if output.exists():raise ValueError('Select fresh exploration output; preserve originals')
    output.mkdir(parents=True);begin=time.perf_counter()
    def notify(stage,*values):
        row=dict(stage=stage,values=list(values),elapsed_seconds=time.perf_counter()-begin)
        (output/'progress.json').write_text(json.dumps(row),encoding='utf-8');print(json.dumps(row),flush=True)
    validation=dict(status='unverified',configuration_qualified=False,cpu_gpu_comparison_performed=False,
        convergence_checks_performed=False,description='探索配置：未验证CPU/GPU一致性、谱/空间收敛或实验精度')
    manifest=dict(configuration=p,sources=sources,gpu_sources=gpu_source_hashes(),runtime=status,
        validation=validation,resource_policy=policy,qualification_used_for='core hashes/runtime only; NOT this configuration',
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        safety_policy_sha256=hashlib.sha256(Path(__file__).with_name('explore_contract.py').read_bytes()).hexdigest(),precision='float64/complex128')
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    try:
        notify('initializing');b=ExplorationSpatialBackend(p);b.synchronize();setup=time.perf_counter()-begin
        started=time.perf_counter();u=[p[k] for k in ('gap_um','beta_x_deg','beta_y_deg')]
        prediction=b.predict_device(u,lambda a,c,w:notify('spatial_nodes',a,c,w));b.synchronize()
        elapsed=time.perf_counter()-started
        np.savez_compressed(output/'spectrum.npz',wavelength_nm=b.axis,spectra=b.host(prediction),parameters=u,
            validation_json=json.dumps(validation))
        summary=dict(points_per_ROI=len(b.axis),ROI_count=len(prediction),elapsed_seconds=elapsed,
            setup_seconds=setup,total_seconds=time.perf_counter()-begin,validation=validation,resource_policy=policy)
        verify_sources();(output/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
        notify('completed')
    except Exception as exc:notify('failed',type(exc).__name__,str(exc));raise

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--qualification',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args();execute(json.loads(a.config.read_text(encoding='utf-8')),a.qualification,a.output)
