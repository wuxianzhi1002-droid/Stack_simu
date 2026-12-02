"""Conservative local Bezier envelopes for entire PCHIP geometric ray ribbons.
Every parametric cubic lies in the convex hull of its four Bezier control points.
We use all4704 rays in each of16 native-node intervals and include held-out native
points in their containing interval. This certifies separation within the
interpolation model, not unsampled native optics or diffraction/stray light.
"""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import ConvexHull
from audit_stage2_envelopes_v1 import cache,envelope,sha
p=Path(__file__).resolve().parent

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--first',type=int,default=44);ap.add_argument('--last',type=int,default=131);ap.add_argument('--output',required=True);a=ap.parse_args();out=p/a.output
 if out.parent!=p or out.exists() or not 44<=a.first<a.last<=131:raise ValueError('new scoped output and valid range required')
 polygons={};orders=[];checks={}
 for m in range(a.first,a.last+1):
  f=cache(m)
  with np.load(f,allow_pickle=False) as z:
   w=z['wavelength_nm'];xy=z['coords_mm'];hold=z['holdout_coords_mm'];lh=float(z['holdout_lambda_nm']);pc=PchipInterpolator(w,xy,axis=0);c=pc.c
   checks[f'm{m}:source_complete']=xy.shape==(17,4704,2) and z['valid'].all() and z['holdout_valid'].all() and np.isfinite(xy).all() and np.isfinite(hold).all()
   polys=[];vertices=[];edge_margin=float('inf');max_endpoint_residual=0.;held_interval=int(np.searchsorted(w,lh,side='right')-1)
   for k,h in enumerate(np.diff(w)):
    P0=c[3,k];P3=xy[k+1];P1=P0+h*c[2,k]/3;P2=P3-h*(3*c[0,k]*h*h+2*c[1,k]*h+c[2,k])/3
    # Retain all source-ray curves; no weighting-based trimming.
    points=np.concatenate([P0,P1,P2,P3]+([hold] if k==held_interval else []),axis=0)
    poly=points[ConvexHull(points).vertices];polys.append(poly);vertices.append(len(poly));edge_margin=min(edge_margin,float(np.min(13.824-np.max(abs(poly),axis=1))))
    max_endpoint_residual=max(max_endpoint_residual,float(np.max(abs(P0-xy[k]))),float(np.max(abs((c[0,k]*h**3+c[1,k]*h**2+c[2,k]*h+c[3,k])-P3))))
   polygons[m]=polys;checks[f'm{m}:Bezier_endpoints']=max_endpoint_residual<1e-10;checks[f'm{m}:complete_interpolated_CCD_bounds']=edge_margin>=-1e-9
   orders.append({'order':m,'cache':f.name,'sha256':sha(f),'intervals':16,'source_rays':4704,'Bezier_control_points_per_interval':18816,'heldout_interval':held_interval,'local_hull_vertex_counts':vertices,'conservative_interpolation_edge_margin_mm':edge_margin,'Bezier_endpoint_residual_mm':max_endpoint_residual})
  print('LOCAL_ENVELOPES_BUILT',m,flush=True)
 pairs=[]
 for m in range(a.first,a.last):
  min_ab=float('inf');min_ba=float('inf');candidate_count=0;worst_ab=None;worst_ba=None
  for ka,A in enumerate(polygons[m]):
   for kb,B in enumerate(polygons[m+1]):
    lo=max(A[:,0].min(),B[:,0].min());hi=min(A[:,0].max(),B[:,0].max())
    if hi<lo:continue
    xx=np.unique(np.r_[lo,hi,A[(A[:,0]>=lo)&(A[:,0]<=hi),0],B[(B[:,0]>=lo)&(B[:,0]<=hi),0]])
    al,ah=envelope(A,xx);bl,bh=envelope(B,xx);ab=bl-ah;ba=al-bh;candidate_count+=1
    if ab.min()<min_ab:
     j=int(ab.argmin());min_ab=float(ab[j]);worst_ab={'first_interval':ka,'next_interval':kb,'u_mm':float(xx[j])}
    if ba.min()<min_ba:
     j=int(ba.argmin());min_ba=float(ba[j]);worst_ba={'first_interval':ka,'next_interval':kb,'u_mm':float(xx[j])}
  below=min_ab>=min_ba;gap=max(min_ab,min_ba) if candidate_count else None
  checks[f'pair{m}_{m+1}:local_envelopes_separate']=candidate_count==0 or gap>0
  pairs.append({'order':m,'next_order':m+1,'overlapping_u_interval_pairs':candidate_count,'conservative_minimum_cross_gap_mm':gap,'first_below_second':below,'worst':worst_ab if below else worst_ba})
 checks={k:bool(v) for k,v in checks.items()};ok=all(checks.values());r={'status':'PASS_LOCAL_PCHIP_BEZIER_ENVELOPES' if ok else 'REQUIRES_LOCAL_ENVELOPE_REVIEW','checks':checks,'failed':[k for k,v in checks.items() if not v],'orders':orders,'pairs':pairs,'order_count':len(orders),'adjacent_pair_count':len(pairs),'minimum_conservative_cross_gap_mm':min(x['conservative_minimum_cross_gap_mm'] for x in pairs if x['conservative_minimum_cross_gap_mm'] is not None),'minimum_conservative_CCD_edge_margin_mm':min(x['conservative_interpolation_edge_margin_mm'] for x in orders),'limitations':['Conservative envelopes of all4704 parametric PCHIP ray curves between the17 native nodes, plus heldout native points.','Native optical agreement between wavelengths remains validated at selected nodes/one holdout only; no certified native interpolation-error bound.','No diffraction wings, scatter, physical order leakage or extracted crosstalk claim.','Nonpositive envelope gaps would require refinement; they alone would not prove physical ray overlap.']}
 out.write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps({k:r[k] for k in ['status','failed','order_count','adjacent_pair_count','minimum_conservative_cross_gap_mm','minimum_conservative_CCD_edge_margin_mm']},indent=2));raise SystemExit(0 if ok else 1)
if __name__=='__main__':main()
