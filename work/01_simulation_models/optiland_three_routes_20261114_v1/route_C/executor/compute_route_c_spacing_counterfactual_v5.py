from __future__ import annotations
import csv,json,math,os,sys,time
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
from threadpoolctl import threadpool_limits
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): os.environ[k]='1'
ROOT=Path.cwd(); BASE=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1/route_C/executor'; CK=BASE/'checkpoints/fullband_camera_fold_v2'; RAW=BASE/'raw/fullband_camera_fold_v2'; OUT=BASE/'results'
PIX=.0135; REQUIRED=2*PIX

def hull(p):
 p=np.unique(np.asarray(p,float),axis=0)
 if len(p)<3:return None
 try:return p[ConvexHull(p).vertices]
 except Exception:return None

def sat_clearance(a,b):
 if a is None or b is None:return float('nan')
 edges=np.concatenate([np.roll(a,-1,axis=0)-a,np.roll(b,-1,axis=0)-b],axis=0)
 axes=np.column_stack([-edges[:,1],edges[:,0]]);norm=np.linalg.norm(axes,axis=1);axes=axes[norm>1e-12]/norm[norm>1e-12,None]
 pa=a@axes.T;pb=b@axes.T
 sep=np.maximum(pb.min(axis=0)-pa.max(axis=0),pa.min(axis=0)-pb.max(axis=0))
 if np.any(sep>1e-10):
  # Exact convex polygon distance from vertex-to-opposite-edge projections.
  best=float('inf')
  for pts,poly in ((a,b),(b,a)):
   st=poly;en=np.roll(poly,-1,axis=0);vv=en-st;ll=np.sum(vv*vv,axis=1)
   for q in pts:
    t=np.clip(np.sum((q-st)*vv,axis=1)/np.maximum(ll,1e-30),0,1);d=np.linalg.norm(q-(st+t[:,None]*vv),axis=1);best=min(best,float(d.min()))
  return best
 overlap=np.minimum(pa.max(axis=0),pb.max(axis=0))-np.maximum(pa.min(axis=0),pb.min(axis=0))
 return -float(np.min(overlap))

track_parts={};a2_rows=[];incomplete=0;full_groups=0;tic=time.time()
with threadpool_limits(limits=1):
 for ci,ck in enumerate(sorted(CK.glob('m*_node*.json')),1):
  c=json.loads(ck.read_text(encoding='utf-8'));raw=ROOT/c['raw_file']
  with np.load(raw,allow_pickle=False) as z:
   m=int(z['order']);node=int(ck.stem.split('_node')[1]);lam=float(z['wavelength_nm']);fid=z['fiber_id'];W=z['weight_by_surface'];uv=z['ccd_uv_mm'];inside=z['ccd_inside'];full=z['full_NA_input_weight'];hit=(W[:,-1]>0)&inside
   bundle_complete=True;cloud={};counts={}
   for f in range(1,6):
    sel=fid==f;expected=int(np.sum(full[sel]>0));n_hit=int(np.sum(hit&sel));counts[str(f)]=n_hit;full_groups+=1
    if n_hit<expected:bundle_complete=False;incomplete+=1
    pts=uv[hit&sel];track_parts.setdefault((m,f),[]).append(pts)
    cloud[f]=hull(pts)
   best={'gap_mm':float('inf'),'fiber_a':None,'fiber_b':None}
   for fa in range(1,6):
    for fb in range(fa+1,6):
     gap=sat_clearance(cloud[fa],cloud[fb])
     if np.isfinite(gap) and gap<best['gap_mm']:best={'gap_mm':gap,'fiber_a':fa,'fiber_b':fb}
   a2_rows.append({'order':m,'node':node,'wavelength_nm':lam,'min_ray_hull_gap_mm':best['gap_mm'] if best['fiber_a'] else '', 'min_net_gap_after_pixel_footprint_mm':best['gap_mm']-PIX if best['fiber_a'] else '', 'fiber_a':best['fiber_a'] or '', 'fiber_b':best['fiber_b'] or '', 'full_input_bundle_complete':bundle_complete,'CCD_hit_rays_by_fiber_json':json.dumps(counts,separators=(',',':'))})

allpts=np.concatenate([np.concatenate(v) for v in track_parts.values() if any(len(x) for x in v)])
u0=float(allpts[:,0].min());u1=float(allpts[:,0].max());n_bins=int(math.ceil((u1-u0)/PIX))+1
tracks=[]
for (m,f),parts in sorted(track_parts.items()):
 p=np.concatenate([q for q in parts if len(q)]) if any(len(q) for q in parts) else np.zeros((0,2))
 if len(p)<3: continue
 b=np.floor((p[:,0]-u0)/PIX).astype(int).clip(0,n_bins-1);lo=np.full(n_bins,np.inf);hi=np.full(n_bins,-np.inf);np.minimum.at(lo,b,p[:,1]);np.maximum.at(hi,b,p[:,1]);v=lo<=hi
 # Expand by one detector pixel along u; track envelopes are only discrete ray-centre samples.
 elo=lo.copy();ehi=hi.copy();
 for shift in (-1,1):
  if shift<0: src=np.arange(1,n_bins);dst=np.arange(0,n_bins-1)
  else: src=np.arange(0,n_bins-1);dst=np.arange(1,n_bins)
  elo[dst]=np.minimum(elo[dst],lo[src]);ehi[dst]=np.maximum(ehi[dst],hi[src])
 valid=elo<=ehi
 tracks.append({'m':m,'f':f,'lo':elo,'hi':ehi,'valid':valid})

pair_rows=[];global_best={'clearance_margin_mm':float('inf')}
for i,a in enumerate(tracks):
 for b in tracks[i+1:]:
  if a['m']==b['m']:continue
  common=a['valid']&b['valid']
  if not np.any(common):continue
  alo=a['lo'][common];ahi=a['hi'][common];blo=b['lo'][common];bhi=b['hi'][common]
  gap=np.maximum(blo-ahi,alo-bhi);height=np.maximum(ahi-alo,bhi-blo);margin=gap-REQUIRED-PIX
  j=int(np.argmin(margin));val=float(margin[j]);ha=float((ahi-alo)[j]);hb=float((bhi-blo)[j]);center_sep=abs(float(((alo+ahi)/2-(blo+bhi)/2)[j]));req_center=.5*(ha+hb)+REQUIRED+PIX;row={'order_a':a['m'],'fiber_a':a['f'],'order_b':b['m'],'fiber_b':b['f'],'order_delta':abs(a['m']-b['m']),'u_bin_center_mm':u0+((np.flatnonzero(common)[j]+.5)*PIX),'v_gap_mm':float(gap[j]),'image_height_a_mm':ha,'image_height_b_mm':hb,'max_image_height_mm':float(height[j]),'center_distance_mm':center_sep,'required_center_distance_mm':req_center,'required_edge_clearance_mm':float(REQUIRED+PIX),'clearance_margin_mm':val,'criterion_met_geometric_only':val>=-1e-12}
  pair_rows.append(row)
  if val<global_best.get('clearance_margin_mm',float('inf')):global_best=row

with (OUT/'route_c_A2_fiber_spacing_counterfactual_v3.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=list(a2_rows[0]));w.writeheader();w.writerows(a2_rows)
with (OUT/'route_c_A1_cross_order_spacing_counterfactual_v3.csv').open('w',newline='',encoding='utf-8-sig') as f:
 fields=list(pair_rows[0]) if pair_rows else ['order_a','fiber_a','order_b','fiber_b','order_delta','u_bin_center_mm','v_gap_mm','max_image_height_mm','required_clearance_mm','clearance_margin_mm','criterion_met_geometric_only'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(pair_rows)
a2min=min(a2_rows,key=lambda x:float(x['min_net_gap_after_pixel_footprint_mm']) if x['min_net_gap_after_pixel_footprint_mm']!='' else float('inf'))
summary={'scope':'counterfactual spacing diagnostics from original CCD rays before the fold-body overlay; not physically valid output; 17 discrete wavelengths/order; ray hulls omit wave PSF','A2':{'conditions':len(a2_rows),'condition_groups_with_missing_full_source_rays':incomplete,'global_min':a2min,'criterion_mm':REQUIRED},'A1':{'cross_order_track_pairs_with_common_u_pixels':len(pair_rows),'global_minimum_spacing_margin':global_best,'criterion':'edge_gap >= 0.027 mm net clearance + 0.0135 mm conservative pixel-footprint allowance'},'sampling':{'u_bin_mm':PIX,'horizontal_one_bin_expansion':True,'wavelength_nodes_per_order':17,'CCD_active_u_range_mm':[u0,u1]},'elapsed_s':time.time()-tic}
(OUT/'route_c_spacing_counterfactual_summary_v3.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(summary,indent=2,ensure_ascii=False))
