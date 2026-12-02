from pathlib import Path
import json,math,csv,hashlib
import numpy as np
from scipy.spatial import ConvexHull,cKDTree
T=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1');B4=T/'executor/b4b';CFG=json.loads((T/'dispatch/stage_B4B_f275_local_refinement_v1.json').read_text(encoding='utf-8'));BASE=json.loads((B4/'results/B4b_fixed_camera_frame_f275_v1.json').read_text(encoding='utf-8'));IDX=json.loads((B4/'results/B4b_target_case_index_v3.json').read_text(encoding='utf-8'));pix=0.015
# group cases by order/fiber; dataset includes 39 broad anchors + 17 nodes for target orders
allrows=[]
for arm in ('blue','red'):
 files=[]
 for r in BASE['base39']:
  if r['arm']==arm: files.append({'m':int(r['order']),'lam':float(r['lambda_nm']),'case_id':r['case_id'],'path':r['final_camera_mapped_raw'],'source':'base39'})
 for r in IDX['completed']:
  if r['arm']==arm: files.append({'m':int(r['order']),'lam':float(r['lambda_nm']),'case_id':r['case_id'],'path':r['final_camera_mapped_raw'],'source':'local85','node':int(r['node_index_17'])})
 # dedup by exact m/lambda, prefer target entry
 uniq={}
 for x in files: uniq[(x['m'],round(x['lam'],10))]=x
 files=list(uniq.values()); files.sort(key=lambda x:(x['m'],x['lam']))
 groups={}; percase={}
 for x in files:
  with np.load(Path(x['path']),allow_pickle=False) as z:
   uv=z['camera_ccd_uv_mm']; ok=z['camera_lens_valid'].astype(bool); sc=~z['is_geometry_control'].astype(bool); fid=z['fiber_id'].astype(int); weight=z['source_weight'].astype(float); ccd=z['camera_ccd_inside'].astype(bool); valid=z['valid'].astype(bool); reason=z['loss_reason']
   for f in range(1,6):
    sel=ok&sc&(fid==f); pts=uv[sel]; hull=pts[ConvexHull(pts).vertices] if len(pts)>=3 else pts
    groups.setdefault((x['m'],f),[]).append({'lam':x['lam'],'case_id':x['case_id'],'points':pts,'hull':hull,'ids':z['ray_id'][sel],'core':z['core_id'][sel],'angle':z['angle_id'][sel]})
   percase[(x['m'],x['lam'])]={'arm':arm,'m':x['m'],'lambda_nm':x['lam'],'case_id':x['case_id'],'source':x['source'],'node17':x.get('node'),'records':len(weight),'fibers':{str(f):{'source_full':float(weight[(fid==f)&sc].sum()),'accepted_input':float(weight[(fid==f)&sc&valid[:,0]].sum()),'lens':float(weight[(fid==f)&sc&ok].sum()),'ccd':float(weight[(fid==f)&sc&ccd].sum()),'lens_forward_lost':float(weight[(fid==f)&sc&valid[:,0]].sum()-weight[(fid==f)&sc&ok].sum()),'ccd_out':float(weight[(fid==f)&sc&ok].sum()-weight[(fid==f)&sc&ccd].sum())} for f in range(1,6)},'controls':{'input':int((z['is_geometry_control']&valid[:,0]).sum()),'lens':int((z['is_geometry_control']&ok).sum()),'ccd':int((z['is_geometry_control']&ccd).sum())},'surface_counts':[int(a.sum()) for a in valid.T] if valid.ndim==2 else []}
 # sample 5/9/17 nested node indices for target orders, endpoints+midpoints pattern
 levels={}
 for nnode in (5,9,17):
  subset={}
  for m in CFG['refinement_orders']:
   nodeidx=set(np.linspace(0,16,nnode).round().astype(int).tolist())
   for f in range(1,6):
    seq=groups.get((m,f),[]); target=[g for g in seq if g['case_id'].startswith('fsr_m') or g['case_id'].startswith('b4b_')]
    byidx={}
    # use explicit 17 local targets; their node index is in index v3; reuse cases are keyed through node index as well.
    for r in IDX['completed']:
     if r['arm']==arm and int(r['order'])==int(m):
      found=next((g for g in seq if g['case_id']==r['case_id']),None)
      if found:byidx[int(r['node_index_17'])]=found
    # Existing selected endpoints/midpoints not present in local index are recovered from dispatch target roster.
    dispatch=json.loads((T/'dispatch/stage_B4B_f275_local_refinement_v1.json').read_text(encoding='utf-8'))
    for r in dispatch['targets_17']:
     if r['arm']==arm and int(r['order'])==int(m):
      found=next((g for g in seq if g['case_id']==r['case_id']),None)
      if found:byidx[int(r['node_index_17'])]=found
    selected=[byidx[i] for i in sorted(nodeidx) if i in byidx]
    if selected:subset[(int(m),f)]=selected
  # pairwise fiber clearance via separate local hulls at same sampled λ and adjacent λ union; preserve worst witness
  mins={'same_order':{'hull_gap_px':math.inf},'adjacent_order':{'hull_gap_px':math.inf},'nonadjacent':{'hull_gap_px':math.inf}};paircounts={k:0 for k in mins};pointmin={'distance_px':math.inf}
  keys=sorted(subset)
  def dist(A,B): return float(cKDTree(A).query(B,k=1)[0].min()/pix)
  for i,kA in enumerate(keys):
   for kB in keys[i+1:]:
    mA,fA=kA;mB,fB=kB;typ='same_order' if mA==mB else ('adjacent_order' if abs(mA-mB)==1 else 'nonadjacent')
    # both groups node sequences. local λ segment convex hulls are only adjacent segments; no global bent-track hull.
    Aseq=subset[kA];Bseq=subset[kB];segA=[];segB=[]
    for seq,out in ((Aseq,segA),(Bseq,segB)):
     if len(seq)==1:out.append(seq[0]['hull'])
     else:
      for j in range(len(seq)-1):
       P=np.vstack([seq[j]['hull'],seq[j+1]['hull']]);out.append(P[ConvexHull(P).vertices])
    box=lambda P:np.array([P.min(0),P.max(0)])
    def boxgap(a,b): return float(np.linalg.norm(np.maximum(np.maximum(a[0]-b[1],b[0]-a[1]),0))/pix)
    for hA in segA:
     for hB in segB:
      if boxgap(box(hA),box(hB))>10: continue
      # convex hull separation via SAT; if intersects, gap=0 conservative not proof of physical overlap
      gap=0.
      for poly1,poly2 in ((hA,hB),(hB,hA)):
       e=np.roll(poly1,-1,axis=0)-poly1; axes=np.column_stack([-e[:,1],e[:,0]])
       for ax in axes:
        pa=hA@ax;pb=hB@ax;sep=max(float(pb.min()-pa.max()),float(pa.min()-pb.max()))/max(float(np.linalg.norm(ax)),1e-30)
        gap=max(gap,sep)
      gap=max(gap,0.)
      paircounts[typ]+=1
      if gap<mins[typ]['hull_gap_px']:mins[typ]={'hull_gap_px':gap,'m_fiber_A':[mA,fA],'m_fiber_B':[mB,fB],'lambda_nodes_A':[g['lam'] for g in Aseq],'lambda_nodes_B':[g['lam'] for g in Bseq]}
      # Actual sampled native-point distance over compared per-node pair (not interpolated hull) retained as upper bound witness.
      for ga in Aseq:
       for gb in Bseq:
        dpx=dist(ga['points'],gb['points']) if len(ga['points']) and len(gb['points']) else math.inf
        if dpx<pointmin['distance_px']: pointmin={'distance_px':dpx,'fiber_order_A':[mA,fA],'fiber_order_B':[mB,fB],'lambda_A_nm':ga['lam'],'lambda_B_nm':gb['lam'],'case_A':ga['case_id'],'case_B':gb['case_id']}
  levels[nnode]={'selected_node_counts_per_order':nnode,'orders':sorted(set(m for m,f in subset)),'pair_counts':paircounts,'minimum_local_hull_gaps':mins,'nearest_native_point_pair':pointmin,'case_count_by_arm':len(percase)}
 allrows.append({'arm':arm,'per_case':list(percase.values()),'levels':levels})
out={'task_id':CFG['task_id'],'f_mm':275,'scope':'Native geometric ray pilot, fixed camera, complete 15360 source plus 8085 zero-weight controls. Local piecewise hulls bound only sampled intervals; zero hull gap is noncertification, point-distance is finite-ray evidence only.','source_counts':{'science_rays_per_case':15360,'controls_per_case':8085,'records_per_case':23445,'weight_per_fiber_full':1.0,'accepted_weight_per_fiber':0.4},'arms':allrows}
(B4/'results/B4b_nested_clearance_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (B4/'results/B4b_nested_clearance_summary_v1.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['arm','nodes','orders','same_hull_gap_px','adjacent_hull_gap_px','nonadj_hull_gap_px','nearest_point_distance_px','nearest_point_witness'])
 for a in allrows:
  for n,v in a['levels'].items():w.writerow([a['arm'],n,','.join(map(str,v['orders'])),v['minimum_local_hull_gaps']['same_order']['hull_gap_px'],v['minimum_local_hull_gaps']['adjacent_order']['hull_gap_px'],v['minimum_local_hull_gaps']['nonadjacent']['hull_gap_px'],v['nearest_native_point_pair']['distance_px'],json.dumps(v['nearest_native_point_pair'])])
print(json.dumps({'arms': {a['arm']: {str(n): {'same': v['minimum_local_hull_gaps']['same_order']['hull_gap_px'], 'adj': v['minimum_local_hull_gaps']['adjacent_order']['hull_gap_px'], 'near': v['nearest_native_point_pair']['distance_px']} for n,v in a['levels'].items()} for a in allrows}},ensure_ascii=False),flush=True)
