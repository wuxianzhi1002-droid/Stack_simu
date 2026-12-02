"""Early method check on completed native footprints; not a full-stage geometry pass."""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.spatial import ConvexHull
from audit_stage2_envelopes_v1 import cache,envelope,sha
p=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--first',type=int,required=True);ap.add_argument('--last',type=int,required=True);ap.add_argument('--output',required=True);a=ap.parse_args();out=p/a.output
if out.parent!=p or out.exists() or not 44<=a.first<a.last<=131:raise ValueError('Use new scoped output and valid orders')
hulls={};records=[];checks={}
for m in range(a.first,a.last+1):
 f=cache(m)
 with np.load(f) as z:
  pp=np.r_[z['coords_mm'].reshape(-1,2),z['holdout_coords_mm']];valid=np.r_[z['valid'].ravel(),z['holdout_valid']]
  checks[f'm{m}:all_good']=bool(valid.all() and np.isfinite(pp).all());checks[f'm{m}:CCD_bounds']=np.max(abs(pp))<=13.824
  hulls[m]=pp[ConvexHull(pp).vertices];records.append({'order':m,'cache':f.name,'sha256':sha(f)})
pairs=[]
for m in range(a.first,a.last):
 A=hulls[m];B=hulls[m+1];lo=max(A[:,0].min(),B[:,0].min());hi=min(A[:,0].max(),B[:,0].max())
 if hi<=lo:pairs.append({'order':m,'next_order':m+1,'gap_mm':None});continue
 xx=np.unique(np.r_[lo,hi,A[(A[:,0]>=lo)&(A[:,0]<=hi),0],B[(B[:,0]>=lo)&(B[:,0]<=hi),0]])
 al,ah=envelope(A,xx);bl,bh=envelope(B,xx);gap=float(max(np.min(bl-ah),np.min(al-bh)));checks[f'pair{m}_{m+1}:hulls_separate']=gap>0;pairs.append({'order':m,'next_order':m+1,'gap_mm':gap})
checks={k:bool(v) for k,v in checks.items()};r={'status':'EARLY_SELECTED_ENVELOPE_CHECK','checks':checks,'failed':[k for k,v in checks.items() if not v],'orders':records,'pairs':pairs,'minimum_sampled_hull_gap_mm':min(x['gap_mm'] for x in pairs if x['gap_mm'] is not None),'scope':'Early convex-envelope algorithm check on completed native17+heldout point clouds only, not full88/continuous/diffraction acceptance. A nonpositive hull gap may be convexification, so requires local envelope review.'}
out.write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps({k:r[k] for k in ['status','failed','minimum_sampled_hull_gap_mm']},indent=2))
