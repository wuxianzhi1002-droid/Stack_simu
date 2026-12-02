"""Independent conservative convex-envelope audit of all selected native CCD footprints.
Positive same-u hull gaps imply separation of all sampled points. This is not a
continuous-wavelength guarantee or a diffraction/stray-light crosstalk analysis.
"""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
from scipy.spatial import ConvexHull
p=Path(__file__).resolve().parent;s=p.parent/'stage2'
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as q:
  for b in iter(lambda:q.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def cache(m):
 return s/(f'order_{m:03d}_native_'+('merged_v1' if m==44 else 'v2p3' if m==45 else 'v4p3')+'.npz')
def envelope(poly,x):
 # Intersections of a vertical line with every polygon segment.
 a=poly;b=np.roll(poly,-1,axis=0);lo=[];hi=[]
 for xx in x:
  dx=b[:,0]-a[:,0];t=np.divide(xx-a[:,0],dx,out=np.full(len(a),np.nan),where=abs(dx)>1e-14)
  hit=(t>=-1e-10)&(t<=1+1e-10);vv=a[hit,1]+t[hit]*(b[hit,1]-a[hit,1])
  vertical=(abs(dx)<=1e-14)&(abs(a[:,0]-xx)<1e-10)
  if vertical.any():vv=np.r_[vv,a[vertical,1],b[vertical,1]]
  if not len(vv):raise ValueError('empty vertical polygon intersection')
  lo.append(vv.min());hi.append(vv.max())
 return np.array(lo),np.array(hi)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args()
 out=p/args.output
 if out.parent!=p or out.exists():raise ValueError('new scoped output required')
 hulls={};orders=[];checks={}
 for m in range(44,132):
  f=cache(m)
  with np.load(f,allow_pickle=False) as z:
   xy=np.concatenate([z['coords_mm'].reshape(-1,2),z['holdout_coords_mm']],axis=0)
   good=np.r_[z['valid'].reshape(-1),z['holdout_valid']]
   weights=z['ray_weights'];all_good=bool(good.all() and np.isfinite(xy).all())
   checks[f'm{m}:18x4704_good']=all_good and xy.shape==(84672,2)
   checks[f'm{m}:fixed_weights']=len(weights)==4704 and abs(weights.sum()-1)<1e-12 and (weights>0).all()
   margin=float(np.min(13.824-np.max(abs(xy),axis=1)))
   checks[f'm{m}:CCD_bounds']=margin>=-1e-9
   pp=xy[good];h=ConvexHull(pp);hulls[m]=pp[h.vertices]
   orders.append({'order':m,'cache':f.name,'sha256':sha(f),'sampled_points':len(xy),'margin_mm':margin,'hull_vertices':len(h.vertices),'holdout_max_mm':float(np.max(z['holdout_error_mm']))})
 pairs=[]
 for m in range(44,131):
  a,b=hulls[m],hulls[m+1];left=max(a[:,0].min(),b[:,0].min());right=min(a[:,0].max(),b[:,0].max())
  rec={'order':m,'next_order':m+1,'common_u_width_mm':float(max(right-left,0))}
  if right>left:
   xx=np.unique(np.r_[left,right,a[(a[:,0]>=left)&(a[:,0]<=right),0],b[(b[:,0]>=left)&(b[:,0]<=right),0]])
   al,ah=envelope(a,xx);bl,bh=envelope(b,xx)
   # Pick one global below/above relationship; a changing relationship fails.
   ab=bl-ah;ba=al-bh;gap=ab if ab.min()>=ba.min() else ba;j=int(gap.argmin())
   rec.update({'minimum_hull_cross_gap_mm':float(gap[j]),'minimum_u_mm':float(xx[j]),'piecewise_envelope_knots':len(xx),'first_below_second':bool(ab.min()>=ba.min())})
   checks[f'pair{m}_{m+1}:sampled_hulls_disjoint']=bool(gap.min()>0)
  else:
   rec['minimum_hull_cross_gap_mm']=None
   checks[f'pair{m}_{m+1}:sampled_hulls_disjoint']=True
  pairs.append(rec)
 checks={k:bool(v) for k,v in checks.items()};ok=all(checks.values())
 report={'status':'PASS_SAMPLED_CONVEX_ENVELOPES' if ok else 'REQUIRES_LOCAL_ENVELOPE_REVIEW','checks':checks,'failed':[k for k,v in checks.items() if not v],'orders':orders,'pairs':pairs,'minimum_sampled_native_edge_margin_mm':min(x['margin_mm'] for x in orders),'minimum_hull_cross_gap_mm':min(x['minimum_hull_cross_gap_mm'] for x in pairs if x['minimum_hull_cross_gap_mm'] is not None),'limitations':['Native 17 nodes plus independent holdout only; not a continuous proof.','A positive convex-hull gap is conservative for all included sampled rays; a nonpositive gap can be convexification rather than actual overlap.','Geometric footprints only, no diffraction wings/scatter/extraction crosstalk.']}
 out.write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:report[k] for k in ['status','failed','minimum_sampled_native_edge_margin_mm','minimum_hull_cross_gap_mm']},indent=2))
if __name__=='__main__':main()
