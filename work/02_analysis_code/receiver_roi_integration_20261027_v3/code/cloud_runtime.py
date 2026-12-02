"""Runtime adapters for the frozen forward model and strict GPU detector."""
from pathlib import Path
import hashlib, importlib.util, json, os, sys
SNAPSHOT=Path(__file__).resolve().parent.parent/'frozen_snapshot/work/02_analysis_code'
FORWARD_BRIDGE=None

def _load_forward_bridge():
    global FORWARD_BRIDGE
    path=SNAPSHOT/'multi_roi_gpu_20261010/source_bridge.py'
    spec=importlib.util.spec_from_file_location('_stack_frozen_forward_bridge',path)
    if spec is None or spec.loader is None: raise ImportError(f'Cannot load frozen forward bridge: {path}')
    module=importlib.util.module_from_spec(spec)
    sys.modules['_stack_frozen_forward_bridge']=module
    spec.loader.exec_module(module)
    # stable_backend.py imports this historical module name. Bind it explicitly to
    # the frozen forward API; M0 provenance code runs in a separate process under
    # m0_provenance_bridge.py and cannot shadow this implementation.
    sys.modules['source_bridge']=module
    FORWARD_BRIDGE=module
    return module

def initialize():
    project=Path(os.environ.get('CLOUD_PROJECT_ROOT','')).resolve()
    if not os.environ.get('CLOUD_RUN_ID') or project!=Path(__file__).resolve().parent.parent.resolve():
        raise RuntimeError('Explicit direct-cloud run context required')
    bridge=_load_forward_bridge()
    sys.path.insert(0,str(SNAPSHOT/'multi_roi_gpu_20261010'))
    sys.path.insert(0,str(SNAPSHOT/'multi_roi_stage3_stable_sampling_20261012'))
    import cupy as xp
    import cufinufft
    status=bridge.availability()
    if not status.get('available') or status.get('visible_devices')!=1:
        raise RuntimeError('Exactly one allocated GPU required: '+str(status))
    eq=bridge.build_equations(xp,cufinufft,True)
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
        with np.load(folder/'instrument.npz',allow_pickle=False) as data:
            self.axis=xp.asarray(data['axis_nm']);self.internal=xp.asarray(data['internal_nm']);self.weight=xp.asarray(data['electron_weight'])
            self.left=xp.asarray(data['left']);self.alpha=xp.asarray(data['alpha'])
            synthetic=xp.asarray(data['synthetic']);expected=xp.asarray(data['synthetic_expected'])
        predicted=self.meta['exposure_ratio']*self.apply(synthetic)/self.apply(xp.ones_like(synthetic))
        self.closure=float(xp.max(xp.abs(predicted-expected)))
        if self.closure>1e-9:raise ValueError('Retained strict detector CPU/GPU closure failed')
    def apply(self,power):
        xp=self.xp
        if power.dtype!=xp.float64 or not bool(xp.all(xp.isfinite(power))) or bool(xp.any(power<0)):
            raise ValueError('Invalid raw detector power')
        m=self.meta
        filtered=self.filter(power*self.weight,sigma=m['sigma_nm']/m['internal_step_nm'],axis=-1,mode='nearest',truncate=m['truncate_sigma'])
        return filtered[...,self.left]+self.alpha*(filtered[...,self.left+1]-filtered[...,self.left])

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)
def state(p,v):
    q=Path(p).with_suffix(Path(p).suffix+'.tmp')
    q.write_text(json.dumps(v,indent=2,allow_nan=False),encoding='utf-8');q.replace(p)
