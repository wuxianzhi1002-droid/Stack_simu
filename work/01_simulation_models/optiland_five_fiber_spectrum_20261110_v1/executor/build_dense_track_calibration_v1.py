from pathlib import Path
import csv,json,hashlib,numpy as np
ROOT=Path.cwd(); E=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor'; RAW=E/'raw'; CAL=E/'calibration'; CP=E/'checkpoints'
rows=[]; track=[]; cov=[]; weights=[]; valid=[]
for m in range(44,132):
 z=np.load(RAW/f'native_kernel_m{m:03d}_v2.npz'); lam=z['wavelength_nm']; ids=z['fiber_id']; uv=z['ccd_uv_mm']; w=z['weight_by_surface'][:,:,-1]; inside=z['ccd_inside']; pre=z['preccd_obstruction']; ret=z['return_prism']
 for fi in range(1,6):
  rid=np.flatnonzero(ids==fi); points=[]; covs=[]; ws=[]; vs=[]
  for j,x in enumerate(lam):
   good=(w[j,rid]>0)&inside[j,rid]&(~pre[j,rid])&(~ret[j,rid]); ww=w[j,rid][good]; xy=uv[j,rid][good]
   if len(ww) and ww.sum()>0:
    mu=np.average(xy,axis=0,weights=ww); d=xy-mu; C=(d.T*ww)@d/ww.sum(); points.append(mu);covs.append(C);ws.append(float(ww.sum()));vs.append(True)
   else: points.append([np.nan,np.nan]);covs.append([[np.nan,np.nan],[np.nan,np.nan]]);ws.append(0.);vs.append(False)
  track.append(points);cov.append(covs);weights.append(ws);valid.append(vs)
  rows.append({'order':m,'fiber_id':fi,'lambda_lo_nm':float(lam[0]),'lambda_hi_nm':float(lam[-1]),'valid_anchor_count':int(sum(vs)),'valid_weight_min':float(min(ws)),'status':'CALIBRATION_TRACK'})
with (CAL/'dense_track_calibration_v1.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
out=CAL/'dense_track_calibration_v1.npz';np.savez_compressed(out,orders=np.repeat(np.arange(44,132),5),fiber_ids=np.tile(np.arange(1,6),88),wavelength_nodes_nm=np.stack([np.load(RAW/f'native_kernel_m{m:03d}_v2.npz')['wavelength_nm'] for m in range(44,132) for _ in range(5)]),centroid_uv_mm=np.asarray(track),covariance_uv_mm2=np.asarray(cov),accepted_weight=np.asarray(weights),valid=np.asarray(valid))
summary={'task_id':'TASK_OPTILAND_FIVE_FIBER_SPECTRUM_20261110_04','status':'DENSE_GEOMETRIC_CALIBRATION_COMPLETE','curves':len(rows),'anchors_per_curve':17,'valid_anchors':int(np.asarray(valid).sum()),'source':'native geometrical ray kernel converted to a separate calibration product before science extraction','artifacts':[str(out.relative_to(ROOT)),str((CAL/'dense_track_calibration_v1.csv').relative_to(ROOT))]}
(CP/'dense_track_calibration_v1.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary))
