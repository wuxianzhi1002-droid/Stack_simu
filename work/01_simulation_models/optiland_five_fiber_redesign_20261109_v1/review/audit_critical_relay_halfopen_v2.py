from pathlib import Path
import json,itertools
import numpy as np
R=Path(__file__).resolve().parent
orig=json.loads((R/'critical_relay_native_v1.json').read_text());reports=[]
for report in orig['reports']:
 cached={};groups={}
 for m in [45,46]:
  z=np.load(R/f"{report['label']}_order_{m:03d}_raw.npz");li=z['lambda_index'];fi=z['fiber_id'];valid=z['inside']&z['stage_alive'][:,-1]&(li<len(z['wavelengths_nm'])-1);pix=np.where(valid,z['iy'].astype(np.int64)*2048+z['ix'],-1);cached[m]=(z,pix,valid)
  for f in range(1,6):groups[(f,m)]=np.unique(pix[(fi==f)&valid])
 pairs=[];witness=None
 for ga,gb in itertools.combinations(groups,2):
  shared=np.intersect1d(groups[ga],groups[gb])
  if len(shared):
   pairs.append({'a':list(ga),'b':list(gb),'shared_sampled_pixels':len(shared)})
   if witness is None:
    pp=int(shared[len(shared)//2]);rays=[]
    for f,m in [ga,gb]:
     z,pix,valid=cached[m];idx=int(np.flatnonzero((z['fiber_id']==f)&(pix==pp)&valid)[0]);li=int(z['lambda_index'][idx]);ci=int(z['core_index'][idx]);rays.append({'fiber_id':f,'order':m,'ray_id':idx,'lambda_index':li,'lambda_nm':float(z['wavelengths_nm'][li]),'core_index':ci,'pupil_index':int(z['pupil_index'][idx]),'source_image_duv_mm':z['source_image_duv_unique_mm'][f-1,ci].tolist(),'ccd_uv_mm':z['ccd_uv_mm'][idx].tolist(),'pixel_id':pp,'raw_npz':f"{report['label']}_order_{m:03d}_raw.npz"})
    witness={'pixel_id':pp,'ix':pp%2048,'iy':pp//2048,'rays':rays}
 reports.append({**{k:v for k,v in report.items() if k not in ['pairs','witness','group_pairs_overlapping']},'group_pairs_overlapping':len(pairs),'pairs':pairs,'witness':witness})
x={**orig,'reports':reports,'FSR_routing':'Strict half-open [lo,hi) for m45 and46: high endpoint labels excluded in this corrected occupancy analysis. Raw native rays are unchanged. v1 retained as endpoint-inclusive diagnostic only.'};(R/'critical_relay_native_v2.json').write_text(json.dumps(x,indent=2),encoding='utf8');print(json.dumps({'FSR_routing':x['FSR_routing'],'reports':[{k:v for k,v in q.items() if k not in ['pairs','raw_files']} for q in reports]},indent=2))
