"""Finite sampled envelope utility. Includes all native-active science and controls, no CCD clipping.
Uses exact projective propagation to ONE common plane, and complete convex-polygon distances.
No new trace; inactive source weights remain in authoritative native records for throughput accounts.
"""
from pathlib import Path
import json,hashlib,importlib.util,numpy as np
from scipy.spatial import ConvexHull,cKDTree
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
spec=importlib.util.spec_from_file_location('angular_polygon_distance',T/'review/angular_reference_kernel_v2.py');K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
def load_cache_rows(rows,include_pilot=False):
 G=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));entries={}
 if include_pilot:
  old=json.loads((T/'review/B4b_camera109_independent_audit_v1.json').read_text(encoding='utf-8'))['cases'];aud=json.loads((T/'review/B4b_native_refinement_audit_v1.json').read_text(encoding='utf-8'))['cases'];nodes={(x['arm'],x['order'],round(x['lambda_nm'],9)):x['node_index_17'] for x in aud}
  for r in old:entries[(r['arm'],r['order'],round(r['lambda_nm'],9))]=dict(arm=r['arm'],order=r['order'],lambda_nm=r['lambda_nm'],case_id=r['case_id'],raw=r['native'],sha256=r['native_sha'],node=nodes.get((r['arm'],r['order'],round(r['lambda_nm'],9))))
 for r in rows:
  L=r.get('actual_lambda_nm',r.get('lambda_nm'));raw=r.get('native_B3_raw',r.get('native_raw'));sha=r.get('native_B3_sha256',r.get('native_sha256'));cid=r.get('target_case_id',r.get('case_id'));entries[(r['arm'],r['order'],round(L,9))]=dict(arm=r['arm'],order=r['order'],lambda_nm=L,case_id=cid,raw=raw,sha256=sha,node=r.get('node_index_17'))
 cache=[]
 for r in entries.values():
  arm=next(a for a in G['arms'] if a['name']==r['arm']);basis=np.column_stack([arm['x_axis_global'],arm['y_axis_global']]);z=np.array(arm['nominal_axis_global']);C=np.array(arm['lens_center_mm']);path=Path(r['raw']);path=path if path.is_absolute() else ROOT/path;assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
  with np.load(path) as d:
   ok=d['valid'][:,-1].astype(bool);p=d['positions'][ok,-1];di=d['directions'][ok,-1];den=di@z;t=((C-p)@z)/den;P=(p+t[:,None]*di-C)@basis;V=(di@basis)/den[:,None]-P/275.;assert (t>0).all() and (den>0).all();cache.append(dict(**r,P=P,V=V,fid=d['fiber_id'][ok],rid=d['ray_id'][ok],ctrl=d['is_geometry_control'][ok],w=d['source_weight'][ok]))
 return cache

def map_xy(rec,pose):
 delta,tx,ty=pose;P,V=rec['P'],rec['V'];den=1-tx*V[:,0]-ty*V[:,1];Z=(275.+delta+tx*P[:,0]+ty*P[:,1])/den
 assert (den>1e-12).all() and (Z>0).all();ex=np.array([1.,0.,tx]);ex/=np.linalg.norm(ex);normal=np.array([-tx,-ty,1.]);normal/=np.linalg.norm(normal);ey=np.cross(normal,ex);xy=np.column_stack([P+Z[:,None]*V,Z-275.-delta])@np.column_stack([ex,ey]);assert np.isfinite(xy).all();return xy

def hull(points):return points[ConvexHull(points).vertices]
def bbox_gap(a,b):return float(np.linalg.norm(np.maximum(np.maximum(a[0]-b[1],b[0]-a[1]),0)))
def evaluate(cache,red_pose,nodes=17,with_witness=False):
 assert nodes in (3,5,9,17);step=16//(nodes-1);out=[]
 for arm in ('blue','red'):
  pose=(0.,0.,0.) if arm=='blue' else red_pose;buckets={}
  for r in cache:
   if r['arm']!=arm or (r['node'] is not None and r['node']%step):continue
   xy=map_xy(r,pose)
   for fi in range(1,6):
    sel=r['fid']==fi;p=xy[sel];buckets.setdefault((r['order'],fi),[]).append(dict(lam=r['lambda_nm'],case=r['case_id'],hull=hull(p),pts=p,rid=r['rid'][sel],ctrl=r['ctrl'][sel],w=r['w'][sel]))
  groups=[]
  for (m,fi),ns in buckets.items():
   ns.sort(key=lambda x:x['lam']);hs=[ns[0]['hull']] if len(ns)==1 else [hull(np.vstack([a['hull'],b['hull']])) for a,b in zip(ns[:-1],ns[1:])];allh=np.vstack(hs);groups.append(dict(m=m,fi=fi,nodes=ns,hs=[(h,np.array([h.min(0),h.max(0)])) for h in hs],bbox=np.array([allh.min(0),allh.max(0)])))
  best={k:10. for k in ('same_order','adjacent_order','nonadjacent_order')};wit={};bad=[]
  for i,A in enumerate(groups):
   for B in groups[i+1:]:
    kind='same_order' if A['m']==B['m'] else 'adjacent_order' if abs(A['m']-B['m'])==1 else 'nonadjacent_order';gap=10.
    if bbox_gap(A['bbox'],B['bbox'])>=.015*gap:continue
    for ha,ba in A['hs']:
     for hb,bb in B['hs']:
      if bbox_gap(ba,bb)>=.015*gap:continue
      gap=min(gap,float(K.hull_gap(ha,hb)/.015))
    if gap<best[kind]:best[kind]=gap;wit[kind]=[[A['m'],A['fi']],[B['m'],B['fi']]]
    if gap<2.:
     row=dict(kind=kind,first=[A['m'],A['fi']],second=[B['m'],B['fi']],lower_bound_px=gap)
     if with_witness:
      pa=np.vstack([n['pts'] for n in A['nodes']]);pb=np.vstack([n['pts'] for n in B['nodes']]);dist,ix=cKDTree(pa).query(pb);ib=int(dist.argmin());ia=int(ix[ib]);wa=[]
      for group,index in [(A,ia),(B,ib)]:
       lengths=np.cumsum([0]+[len(n['pts']) for n in group['nodes']]);j=int(np.searchsorted(lengths[1:],index,side='right'));n=group['nodes'][j];k=index-lengths[j];wa.append(dict(case_id=n['case'],lambda_nm=n['lam'],ray_id=int(n['rid'][k]),is_control=bool(n['ctrl'][k]),source_weight=float(n['w'][k])))
      row.update(native_pair_px=float(dist[ib]/.015),native_counterexample=bool(dist[ib]<.03),witnesses=wa)
     bad.append(row)
  out.append(dict(arm=arm,gaps_lower_px_capped10=best,witness=wit,uncertified_pairs=bad))
 return dict(nodes=nodes,minimum_lower_gap_px=min(min(a['gaps_lower_px_capped10'].values()) for a in out),arms=out)
if __name__=='__main__':
 rows=json.loads((T/'executor/b4c/results/B4c_final_mapped_index_v3.json').read_text(encoding='utf-8'))['cases'];cache=load_cache_rows(rows);p=(.20879834552588067,-.00544690576556121,.0009755993737814612);out=evaluate(cache,p,17);passed=abs(out['minimum_lower_gap_px']-2.626382818395242)<1e-7;Path(__file__).with_suffix('.controls.json').write_text(json.dumps(dict(passed=passed,cases=len(cache),minimum_lower_gap_px=out['minimum_lower_gap_px']),indent=2)+'\n',encoding='utf-8');print('generic envelope regression',passed)
