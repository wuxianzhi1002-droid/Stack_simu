"""One new-model CPU/GPU mode-sum and strict-detector closure, not production."""
from pathlib import Path
import argparse,json,time
import numpy as np
from cloud_runtime import initialize,Detector,sha,save
from model import evaluate
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    out=a.output;out.mkdir(parents=True,exist_ok=True);xp,eq,transform,receiver,FixedReceiver,power,Spline,status=initialize()
    config=json.loads((Path(__file__).parent/'config.json').read_text());metadata=json.loads((a.data/'field_400.000000.json').read_text())
    with np.load(a.data/metadata['file']) as d:envelope=d['envelope'].copy()
    start=time.perf_counter();r=evaluate(eq,xp,transform,envelope,metadata,config,3,receiver,FixedReceiver,power,synchronize=lambda:xp.cuda.get_current_stream().synchronize())
    arrays={k:xp.asnumpy(v) if hasattr(v,'get') else v for k,v in r.items()}
    np.savez_compressed(out/'GPU_reference.npz',**arrays)
    with np.load(a.data/'CPU_reference.npz') as d:
        error=float(np.max(abs(arrays['ratio']-d['ratio'])));gram=float(np.max(abs(arrays['gram']/arrays['reference'][:,None,None]-d['gram']/d['reference'][:,None,None])))
    detector=Detector(xp,a.data)
    report={'device':status,'CPU_GPU_ratio_max_abs':error,'CPU_GPU_normalized_Gram_max_abs':gram,
            'detector_unit_closure':detector.closure,'seconds':time.perf_counter()-start,'pass':max(error,gram)<1e-8}
    save(out/'smoke.json',report);print(json.dumps(report),flush=True)
    if not report['pass']:raise SystemExit('New engineering model GPU closure failed')
