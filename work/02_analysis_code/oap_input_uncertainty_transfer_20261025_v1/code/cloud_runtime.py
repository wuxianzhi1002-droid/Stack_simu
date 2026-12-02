"""Location-only v3 adapter: unchanged pinned scientific snapshot, new account.

Only SNAPSHOT changes versus v2; build.py verifies the remaining AST exactly.
The new environment and device still require an actual CPU/GPU smoke closure.
"""
from pathlib import Path
import hashlib,json,os,sys
SNAPSHOT=Path(__file__).resolve().parent.parent/'frozen_snapshot/work/02_analysis_code'

def initialize():
    if not os.environ.get('CLOUD_RUN_ID') or Path(os.environ.get('CLOUD_PROJECT_ROOT','')).resolve()!=Path(__file__).resolve().parent.parent:raise RuntimeError('Explicit direct-cloud run context required')
    sys.path.insert(0,str(SNAPSHOT/'multi_roi_gpu_20261010'));sys.path.insert(0,str(SNAPSHOT/'multi_roi_stage3_stable_sampling_20261012'))
    import cupy as xp
    import cufinufft
    from source_bridge import build_equations,availability
    status=availability()
    if not status.get('available') or status['visible_devices']!=1:raise RuntimeError('Exactly one allocated GPU required: '+str(status))
    eq=build_equations(xp,cufinufft,True)
    from receiver_port import raw_receiver
    from power_contract import FixedReceiver,raw_sample_power
    from stable_backend import NotAKnotSpline
    return xp,eq,eq.disk.__globals__['finufft'],raw_receiver,FixedReceiver,raw_sample_power,NotAKnotSpline,status

class Detector:
    def __init__(self,xp,folder):
        import numpy as np
        from cupyx.scipy.ndimage import gaussian_filter1d
        self.xp=xp;self.filter=gaussian_filter1d
        self.meta=json.loads((folder/'instrument.json').read_text(encoding='utf-8'))
        with np.load(folder/'instrument.npz') as data:
            self.axis=xp.asarray(data['axis_nm']);self.internal=xp.asarray(data['internal_nm']);self.weight=xp.asarray(data['electron_weight'])
            self.left=xp.asarray(data['left']);self.alpha=xp.asarray(data['alpha']);self.old_unit=xp.asarray(data['unit_response'])
            synthetic=xp.asarray(data['synthetic']);expected=xp.asarray(data['synthetic_expected'])
        predicted=self.meta['exposure_ratio']*self.apply(synthetic)/self.apply(xp.ones_like(synthetic))
        self.closure=float(xp.max(xp.abs(predicted-expected)))
        if self.closure>1e-9:raise ValueError('Retained strict detector CPU/GPU closure failed')
    def apply(self,power):
        xp=self.xp
        if power.dtype!=xp.float64 or not bool(xp.all(xp.isfinite(power))) or bool(xp.any(power<0)):raise ValueError('Invalid raw detector power')
        m=self.meta;filtered=self.filter(power*self.weight,sigma=m['sigma_nm']/m['internal_step_nm'],axis=-1,mode='nearest',truncate=m['truncate_sigma'])
        return filtered[...,self.left]+self.alpha*(filtered[...,self.left+1]-filtered[...,self.left])

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def save(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)

def state(p,v):
    q=Path(p).with_suffix('.tmp');q.write_text(json.dumps(v,indent=2,allow_nan=False),encoding='utf-8');q.replace(p)
