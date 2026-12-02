from pathlib import Path
import numpy as np,json,importlib.util
from scipy.spatial import ConvexHull,cKDTree
T=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('k',T/'review/angular_reference_kernel_v2.py');K=importlib.util.module_from_spec(s);s.loader.exec_module(K);G=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));cfg=json.loads((T/'dispatch/stage_B4B_f275_local_refinement_v1.json').read_text(encoding='utf-8'));AUD=json.loads((T/'review/B4b_native_refinement_audit_v1.json').read_text(encoding='utf-8'))['cases'];CAT=json.loads((T/'review/B3b_final_case_q_catalog_v1.json').read_text(encoding='utf-8'))['rows'];pixel=G['pixel_um']/1000;f=cfg['camera_f_mm'];cache={}
entries={}
POSE=json.loads((T/'executor/b4c/results/B4c_final_pose_v3.json').read_text(encoding='utf-8'))
for r in CAT:
 if r['q']!=-1:continue
 with np.load(T/r['raw']) as d:m=int(d['echelle_order'][0]);lam=float(d['source_lambda_nm'][0])
 entries[(r['arm'],m,round(lam,9))]=dict(arm=r['arm'],order=m,lambda_nm=lam,case_id=r['case_id'],raw=r['raw'],node=None)
for r in AUD:entries[(r['arm'],r['order'],round(r['lambda_nm'],9))]=dict(arm=r['arm'],order=r['order'],lambda_nm=r['lambda_nm'],case_id=r['case_id'],raw=r['B3_raw'],node=r['node_index_17'])
for key,r in entries.items():
 arm=next(a for a in G['arms'] if a['name']==r['arm']);uv=np.column_stack([arm['x_axis_global'],arm['y_axis_global']]);z=np.array(arm['nominal_axis_global'])
 with np.load(T/r['raw']) as d:
  good=d['valid'][:,-1].astype(bool);dr=d['directions'][:,-1];p=d['positions'][:,-1];den=dr@z;C=np.array(arm['lens_center_mm']);t=((C-p)@z)/den;P=(p+t[:,None]*dr-C)@uv;V=(dr@uv)/den[:,None]-P/f
  if r['arm']=='red':
   pr=POSE['red_pose'];delta=pr['delta_mm'];tx=pr['dz_dx'];ty=pr['dz_dy'];normal=np.array([-tx,-ty,1.]);normal/=np.linalg.norm(normal);ex=np.array([1.,0.,tx]);ex/=np.linalg.norm(ex);ey=np.cross(normal,ex);L=(f+delta+P[:,0]*tx+P[:,1]*ty)/(1-V[:,0]*tx-V[:,1]*ty);xy=np.column_stack([P+L[:,None]*V,L-(f+delta)])@np.column_stack([ex,ey])
  else:xy=f*(dr@uv)/(dr@z)[:,None]
  cache[key]=dict(xy=xy,valid=good,fid=d['fiber_id'].copy(),rid=d['ray_id'].copy())
def boxdist(a,b):return float(np.linalg.norm(np.maximum(np.maximum(a[0]-b[1],b[0]-a[1]),0)))
levels=[]
for n in [5,9,17]:
 step=16//(n-1);armout=[]
 for arm in ['blue','red']:
  buckets={}
  for key,r in entries.items():
   if r['arm']!=arm or (r['node'] is not None and r['node']%step):continue
   d=cache[key]
   for fi in range(1,6):
    mask=d['valid']&(d['fid']==fi);pts=d['xy'][mask];tags=d['rid'][mask];h=pts[ConvexHull(pts).vertices];buckets.setdefault((r['order'],fi),[]).append(dict(lam=r['lambda_nm'],hull=h,pts=pts,tags=tags,case=r['case_id']))
  groups=[]
  for (m,fi),nodes in buckets.items():
   nodes.sort(key=lambda x:x['lam']);blocks=[]
   if len(nodes)==1:blocks=[nodes[0]['hull']]
   else:
    for j in range(len(nodes)-1):
     pp=np.vstack([nodes[j]['hull'],nodes[j+1]['hull']]);blocks.append(pp[ConvexHull(pp).vertices])
   pp=np.vstack(blocks);groups.append(dict(m=m,fi=fi,nodes=nodes,hulls=[(h,np.array([h.min(0),h.max(0)])) for h in blocks],bbox=np.array([pp.min(0),pp.max(0)])))
  mins={k:10. for k in ['same_order','adjacent_order','nonadjacent_order']};witness={};bad=[]
  for i,A in enumerate(groups):
   for B in groups[i+1:]:
    kind='same_order' if A['m']==B['m'] else ('adjacent_order' if abs(A['m']-B['m'])==1 else 'nonadjacent_order');pairmin=10.
    if boxdist(A['bbox'],B['bbox'])>pairmin*pixel:continue
    for h,bb in A['hulls']:
     for h2,bb2 in B['hulls']:
      if boxdist(bb,bb2)>pairmin*pixel:continue
      gap=K.hull_gap(h,h2)/pixel;pairmin=min(pairmin,float(gap))
    if pairmin<mins[kind]:mins[kind]=pairmin;witness[kind]=[[A['m'],A['fi']],[B['m'],B['fi']]]
    if pairmin<2:
     pa=np.vstack([x['pts'] for x in A['nodes']]);pb=np.vstack([x['pts'] for x in B['nodes']]);dd,idx=cKDTree(pa).query(pb);ib=int(np.argmin(dd));ia=int(idx[ib]);offsetsA=np.cumsum([0]+[len(x['pts']) for x in A['nodes']]);offsetsB=np.cumsum([0]+[len(x['pts']) for x in B['nodes']]);ja=int(np.searchsorted(offsetsA[1:],ia,side='right'));jb=int(np.searchsorted(offsetsB[1:],ib,side='right'));na=A['nodes'][ja];nb=B['nodes'][jb];upper=float(dd[ib]/pixel);bad.append(dict(kind=kind,first=[A['m'],A['fi']],second=[B['m'],B['fi']],conservative_lower_gap_px=pairmin,nearest_native_pair_px=upper,native_counterexample=upper<2,first_witness=dict(case_id=na['case'],lambda_nm=na['lam'],ray_id=int(na['tags'][ia-offsetsA[ja]])),second_witness=dict(case_id=nb['case'],lambda_nm=nb['lam'],ray_id=int(nb['tags'][ib-offsetsB[jb]]))))
  armout.append(dict(arm=arm,conservative_local_union_min_gap_px_capped10=mins,witness=witness,uncertified_pairs=bad))
 levels.append(dict(nodes=n,arms=armout));print(json.dumps(levels[-1],ensure_ascii=False),flush=True)
out=dict(task_id=cfg['task_id'],f_mm=f,levels=levels,scope='Independent fixed-f275 native-output with one frozen red CCD plane from executor B4c final_pose_v3; independent local scalar map and source catalog, shared polygon gap helper only; separate finite CCD and body audit; local spectral envelope diagnostic. Hull lower bounds are conservative; native-point pair upper bounds are actual sampled counterexamples when <2px. No source/NA or continuous all-order qualification.')
(T/'review/B4c_final_pose_gap_levels_independent_v2.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
