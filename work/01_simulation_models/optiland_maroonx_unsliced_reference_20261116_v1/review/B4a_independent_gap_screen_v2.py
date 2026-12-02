from pathlib import Path
import numpy as np,json,importlib.util
from scipy.spatial import ConvexHull
T=Path(__file__).resolve().parents[1];s=importlib.util.spec_from_file_location('kernel',T/'review/angular_reference_kernel_v2.py');K=importlib.util.module_from_spec(s);s.loader.exec_module(K);CAT=json.loads((T/'review/B3b_final_case_q_catalog_v1.json').read_text(encoding='utf-8'))['rows'];G=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));pixel=G['pixel_um']/1000

def boxdist(a,b):return float(np.linalg.norm(np.maximum(np.maximum(a[0]-b[1],b[0]-a[1]),0)))
results=[]
for arm in G['arms']:
 name=arm['name'];z=np.array(arm['nominal_axis_global']);uv=np.column_stack([arm['x_axis_global'],arm['y_axis_global']]);buckets={}
 for r in CAT:
  if r['arm']!=name or r['q']!=-1:continue
  with np.load(T/r['raw']) as d:
   m=int(d['echelle_order'][0]);lam=float(d['source_lambda_nm'][0]);alive=d['valid'][:,-1].astype(bool);dr=d['directions'][:,-1];xy=G['f_mm']*(dr@uv)/(dr@z)[:,None]
   for f in range(1,6):
    points=xy[alive&(d['fiber_id']==f)];hull=points[ConvexHull(points).vertices];buckets.setdefault((m,f),[]).append((lam,hull))
 groups=[]
 for (m,f),nodes in buckets.items():
  nodes.sort(key=lambda r:r[0]);blocks=[]
  if len(nodes)==1:blocks=[nodes[0][1]]
  else:
   for j in range(len(nodes)-1):
    pts=np.vstack([nodes[j][1],nodes[j+1][1]]);blocks.append(pts[ConvexHull(pts).vertices])
  allpts=np.vstack(blocks);groups.append(dict(m=m,fiber=f,nodes=[n[0] for n in nodes],hulls=[(p,np.array([p.min(0),p.max(0)])) for p in blocks],bbox=np.array([allpts.min(0),allpts.max(0)])))
 pair_reports=[]
 mins={k:10. for k in ['same_order','adjacent_order','nonadjacent_order']};witness={};counts={k:0 for k in mins};pairs=set()
 for i,A in enumerate(groups):
  for B in groups[i+1:]:
   kind='same_order' if A['m']==B['m'] else ('adjacent_order' if abs(A['m']-B['m'])==1 else 'nonadjacent_order')
   if kind=='adjacent_order':pairs.add(tuple(sorted([A['m'],B['m']])))
   pair_min=10.
   if boxdist(A['bbox'],B['bbox'])>pair_min*pixel:continue
   for h,bb in A['hulls']:
    for h2,bb2 in B['hulls']:
     if boxdist(bb,bb2)>pair_min*pixel:continue
     counts[kind]+=1;gap=K.hull_gap(h,h2)/pixel;pair_min=min(pair_min,float(gap))
     if gap<mins[kind]:mins[kind]=float(gap);witness[kind]=dict(first=[A['m'],A['fiber']],second=[B['m'],B['fiber']],first_nodes=A['nodes'],second_nodes=B['nodes'])
    if pair_min<2:pair_reports.append(dict(kind=kind,first=[A['m'],A['fiber']],second=[B['m'],B['fiber']],conservative_min_gap_px=pair_min))
 results.append(dict(arm=name,orders=sorted(set(k[0] for k in buckets)),tested_adjacent_order_pairs=sorted(pairs),conservative_pilot_local_union_gap_px_capped10=mins,witness=witness,computed_hull_pairs=counts,uncertified_pairs=pair_reports,orders_needing_local_refinement=sorted(set(x for r in pair_reports for x in [r['first'][0],r['second'][0]])),scope='Positive local convex-union separation certifies finite piecewise-linear pilot only. Zero is conservative noncertification, not proof real continuous spectra overlap; whole-source and wavelength convergence absent. Single-node order groups do not cover full FSR.'))
(T/'review/B4a_independent_gap_screen_v2.json').write_text(json.dumps(dict(task_id=G['task_id'],arms=results),ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(results,ensure_ascii=False))
