"""Explicit local one-wavelength CPU reference for new source-model GPU closure."""
import argparse,json,sys,time
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from common import HERE,ANALYSIS,CONFIG,save,sha
sys.path.insert(0,str(ANALYSIS/'external_beam_spectrum_bridge_20261020_v1'))
from local_runtime_v2 import runtime
from model import evaluate,base_cavity,mode_cavity,source_field

def main(packed,out,w,order):
    out=out.resolve();out.mkdir(parents=True,exist_ok=False);start=time.perf_counter()
    web,receiver,FixedReceiver,power,_,_,transform,provenance=runtime()
    metadata=json.loads((packed/f'field_{w:.6f}.json').read_text(encoding='utf-8'))
    with np.load(packed/metadata['file']) as data:envelope=data['envelope'].copy()
    eq=SimpleNamespace(Cavity=web.Cavity,disk=web.continuous_gram_many.__globals__['disk'])
    base=base_cavity(eq,np,w,metadata['carrier'],CONFIG);point=metadata['source_tables'][str(order)][-1]
    field=source_field(np,base,np.fft.fft2(envelope),point,0);shared=mode_cavity(base,np,point['carrier'],field)
    fresh=base_cavity(eq,np,w,point['carrier'],CONFIG);fresh.incident=field
    error=float(np.max(abs(shared.paths(returns=12)-fresh.paths(returns=12))))
    if error>1e-9:raise ValueError('Fresh/shared cavity equations differ')
    result=evaluate(eq,np,transform,envelope,metadata,CONFIG,order,receiver,FixedReceiver,power,
                    progress=lambda r:print(json.dumps(r),flush=True))
    np.savez_compressed(out/'reference.npz',**result)
    save(out/'reference.json',{'wavelength_nm':w,'order':order,'fresh_shared_path_max_abs':error,'config_sha256':sha(HERE/'config.json'),
                             'field_sha256':sha(packed/metadata['file']),'frozen':provenance,'seconds':time.perf_counter()-start,'ratio':result['ratio'].tolist()})
    print(json.dumps({'ratio':result['ratio'].tolist(),'seconds':time.perf_counter()-start}),flush=True)
    return 0
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--packed',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--wave',type=float,default=400.);p.add_argument('--order',type=int,default=3)
    a=p.parse_args();sys.exit(main(a.packed,a.output,a.wave,a.order))
