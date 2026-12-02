import sys,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import run_m1_native_v1 as K
b,fi,ctx=K.load();conds=json.loads((HERE/'checkpoints/local96_conditions_v1.json').read_text())['conditions'];rows=[]
with threadpool_limits(limits=1):
 for q in conds:
  m=q['order'];target=q['actual_lambda_nm'];lo,hi=K.order_bounds(ctx,m);nodes=np.linspace(lo,hi,17);nodes[-1]=np.nextafter(hi,lo);nearest=int(np.argmin(abs(nodes-target)));exact=bool(abs(nodes[nearest]-target)<=1e-9)
  for mode in ['formal','virtual']:
   if exact:
    path=HERE/'raw'/f'M1_m{m:03d}_{mode}_v1.npz';z=np.load(path);idx=nearest;data={'position':z['position'][idx],'direction':z['direction'][idx],'weight':z['weight'][idx],'fiber':z['fiber'],'core_id':z['core_id'],'pupil_id':z['pupil_id'],'source_position':z['source_position'],'source_direction':z['source_direction'],'ccd_uv':z['ccd_uv'][idx]};origin='existing full-band anchor'
   else:
    data=K.run_node(ctx,m,target,mode=='virtual');idx=-1;origin='new exact-wavelength coarse 32x48 trace';path=HERE/'raw'/f'M1_local32_m{m:03d}_{target:.9f}_{mode}_v1.npz';np.savez_compressed(path,**data,order=np.array(m),wavelength_nm=np.array(target),ray_weight_input=np.full(7680,1/1536,dtype=np.float64))
   if exact:path=HERE/'raw'/f'M1_m{m:03d}_{mode}_v1.npz'
   rows.append({'condition':q['tag'],'order':m,'requested_lambda_nm':q['requested_lambda_nm'],'actual_lambda_nm':target,'mode':mode,'anchor_index':idx,'exact_match':exact,'origin':origin,'raw_path':str(path.relative_to(K.ROOT)),'ray_histories':7680,'path_sha256':K.sha(path) if path.exists() else None})
   print(json.dumps(rows[-1]),flush=True)
(HERE/'checkpoints/local32_exact_support_v1.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')