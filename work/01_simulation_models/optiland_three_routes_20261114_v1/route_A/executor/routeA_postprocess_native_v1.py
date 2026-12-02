from __future__ import annotations
from pathlib import Path
import json,hashlib,csv,math
import numpy as np
from scipy.spatial import cKDTree
from threadpoolctl import threadpool_limits

HERE=Path(__file__).resolve().parent
RESULTS=HERE/'results'; LOGS=HERE/'logs'
FIBERS=range(1,6)
STAGES=['after_front_obstruction','after_echelle','after_prism_entry','after_prism_exit','after_cross_grating_q','after_camera_OAP','at_CCD']

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def stage_sums(z):
 w=np.asarray(z['weight_by_surface'],float);fid=np.asarray(z['fiber_id'])
 return np.asarray([[w[fid==f,k].sum() for k in range(7)] for f in FIBERS],float)

def main():
 branch_specs=[(25,0),(25,1),(25,2),(50,1)]
 summaries={};integrated={};node_counts={};hash_checks=[];first_loss={};a2={}
 # Shared 7680-ray full-NA source population and its entrance terms.
 sc=np.load(HERE/'raw'/'routeA_source_population_fullNA_v1.npz',allow_pickle=False)
 src={}
 for label,key in [('full_source','source_weight_fullNA'),('after_entrance_OAP','weight_after_entrance'),('after_front_obstructions','weight_after_front_obstruction')]:
  src[label]={str(f):float(sc[key][sc['fiber_id']==f].sum()) for f in FIBERS}
 # Main branch A2: compare full sampled positive CCD ray clouds between each fiber pair at same m/lambda.
 pair_stats={(a,b):{'min_mm':float('inf'),'witness':None,'same_pixel_condition_pairs':0,'same_pixel_count':0} for a in FIBERS for b in FIBERS if a<b}
 q25layout=json.loads((HERE/'models'/'routeA_candidate_d25_v6.json').read_text(encoding='utf-8'))
 n=np.asarray(q25layout['normal_design'],float);n/=np.linalg.norm(n);g=np.asarray(q25layout['grating_vector_design'],float);g-=np.dot(g,n)*n;g/=np.linalg.norm(g)
 qdiff=None;qmin=None;qmax=None;possible_summary=None
 for density,q in branch_specs:
  tag=f'd{density}_q{q:+d}';sfile=RESULTS/f'routeA_full_summary_v6_d{density}_q{q:+d}_v6.json'
  records=json.loads(sfile.read_text(encoding='utf-8'));summaries[tag]=records
  if len(records)!=1496:raise RuntimeError(f'{tag}: expected 1496 summary records, got {len(records)}')
  byorder={};zeros={str(f):0 for f in FIBERS};condition_min={str(f):{'weight':float('inf'),'order':None,'lambda_nm':None} for f in FIBERS}
  reason_hist={};stage_incident={};branch_qcounts={'nonprop':0,'early_CCD':0,'return_prism':0,'entrance_OAP_return':0,'upstream_grating':0};min_forward=float('inf');max_resid=0.;received_conditions=0
  for rec in records:
   raw=HERE/'raw'/rec['raw_file'];cp=HERE/'checkpoints'/(Path(rec['raw_file']).stem+'.json')
   if not raw.is_file():raise FileNotFoundError(raw)
   actual=sha(raw);hash_ok=actual==rec['sha256']
   if cp.is_file():
    ck=json.loads(cp.read_text(encoding='utf-8'));cp_ok=ck.get('sha256')==actual
   else:cp_ok=False
   hash_checks.append({'tag':tag,'raw_file':raw.name,'raw_sha256_ok':hash_ok,'checkpoint_sha256_ok':cp_ok})
   if not hash_ok or not cp_ok:raise RuntimeError(f'hash mismatch {raw.name}')
   z=np.load(raw,allow_pickle=False);lam=float(z['wavelength_nm']);m=int(z['echelle_order'])
   sums=stage_sums(z);byorder.setdefault(m,[]).append((lam,sums))
   for f in FIBERS:
    val=float(rec['inside_CCD'][str(f)])
    if val<=0:zeros[str(f)]+=1
    if val<condition_min[str(f)]['weight']:condition_min[str(f)]={'weight':val,'order':m,'lambda_nm':lam}
   if any(float(rec['inside_CCD'][str(f)])>0 for f in FIBERS):received_conditions+=1
   branch_qcounts['nonprop']+=int(rec.get('nonprop_rays',0));branch_qcounts['early_CCD']+=int(rec.get('early_CCD_intercept_count',0));branch_qcounts['return_prism']+=int(rec.get('return_prism_block_count',0));branch_qcounts['entrance_OAP_return']+=int(rec.get('entrance_OAP_return_count',0));branch_qcounts['upstream_grating']+=int(rec.get('cross_grating_upstream_obstruction_count',0))
   if rec.get('minimum_forward_segment_mm_among_transmitted') is not None:min_forward=min(min_forward,float(rec['minimum_forward_segment_mm_among_transmitted']))
   max_resid=max(max_resid,float(rec.get('native_cross_grating_direction_residual',0.)))
   w=np.asarray(z['weight_by_surface'],float);rs=np.asarray(z['loss_reason']).astype(str)
   for name in np.unique(rs):reason_hist[name]=reason_hist.get(name,0)+int(np.sum(rs==name))
   # Collect exact geometry-only same-order cross-fiber point/envelope screening for full d25 q=+1.
   if density==25 and q==1:
    uv=np.asarray(z['ccd_uv_mm'],float);pix=np.asarray(z['pixel_index']);alive=np.asarray(z['ccd_active'],bool)&(w[:,-1]>0);fid=np.asarray(z['fiber_id'])
    ids={f:np.flatnonzero(alive&(fid==f)) for f in FIBERS}
    for a in FIBERS:
     if not len(ids[a]):continue
     for b in FIBERS:
      if b<=a or not len(ids[b]):continue
      xa=uv[ids[a]];xb=uv[ids[b]]
      dd,ii=cKDTree(xb).query(xa,k=1);j=int(np.argmin(dd));dmin=float(dd[j]);st=pair_stats[(a,b)]
      if dmin<st['min_mm']:
       st['min_mm']=dmin;st['witness']={'order':m,'lambda_nm':lam,'fiber_a':a,'fiber_b':b,'ray_a':int(ids[a][j]),'ray_b':int(ids[b][ii[j]]),'uv_a_mm':xa[j].tolist(),'uv_b_mm':xb[int(ii[j])].tolist()}
      pxa=set(map(tuple,pix[ids[a]]));pxb=set(map(tuple,pix[ids[b]]));inter=pxa&pxb
      if inter:st['same_pixel_condition_pairs']+=1;st['same_pixel_count']+=len(inter)
   # Actual propagated order interval at cross grating for d25: grating equation has a real normal component for q integers in the ray interval.
   if density==25 and q==1:
    dvec=np.asarray(z['direction_design'][:,3,:],float);valid=(w[:,3]>0)&np.isfinite(dvec).all(axis=1);s=dvec[valid]
    kt=s-(s@n)[:,None]*n;dot=kt@g;rad=np.sqrt(np.maximum(dot*dot+1.-np.sum(kt*kt,axis=1),0.));a_um=float(lam)/1000.;period_um=40.
    lo=(dot-rad)/(a_um/period_um);hi=(dot+rad)/(a_um/period_um)
    if len(lo):
     qmin=float(np.min(lo)) if qmin is None else min(qmin,float(np.min(lo)))
     qmax=float(np.max(hi)) if qmax is None else max(qmax,float(np.max(hi)))
  integ=np.zeros((5,7),float);band_nm=0.
  for m,items in byorder.items():
   items=sorted(items,key=lambda x:x[0]);waves=np.asarray([x[0] for x in items],float);vals=np.stack([x[1] for x in items])
   if len(waves)!=17:raise RuntimeError(f'{tag} m{m} has {len(waves)} nodes')
   integ+=np.trapezoid(vals,waves,axis=0);band_nm+=float(waves[-1]-waves[0])
  integrated[tag]=integ/400.
  node_counts[tag]={'summary_records':len(records),'orders':len(byorder),'nodes_per_order_min':min(len(x) for x in byorder.values()),'nodes_per_order_max':max(len(x) for x in byorder.values()),'band_span_nm_sum_of_half_open_interiors':band_nm,'fiber_zero_CCD_conditions':zeros,'fiber_min_CCD_weight_node':condition_min,'conditions_with_any_fiber_CCD_receipt':received_conditions,'conditions_total':len(records),'path_obstruction_counts':branch_qcounts,'minimum_forward_transmitted_segment_mm':min_forward if np.isfinite(min_forward) else None,'max_reflective_grating_direction_residual':max_resid,'first_loss_reason_node_counts':reason_hist}
  with (RESULTS/'routeA_band_power_ledger_v1.csv').open('a' if (RESULTS/'routeA_band_power_ledger_v1.csv').exists() else 'w',newline='',encoding='utf-8') as f:
   pass
 # Write deterministic branch ledger.
 rows=[]
 for tag,integ in integrated.items():
  for fi,fiber in enumerate(FIBERS):
   for si,stage in enumerate(STAGES):
    rows.append({'density_lines_mm':int(tag.split('_')[0][1:]),'cross_order':int(tag.split('_q')[1]),'fiber':fiber,'stage':stage,'band_average_fraction_of_full_NA_source':float(integ[fi,si]),'conditional_after_entrance':float(integ[fi,si]/integ[fi,0]) if integ[fi,0]>0 else None})
 with (RESULTS/'routeA_band_power_ledger_v1.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 # Build allowed integer-q union from full d25 q1 incoming sample rays. Use intervals' integer endpoints.
 # q propagation bound is for samples arriving at the grating, not CCD landing or order efficiency.
 if qmin is not None:
  iqlo=math.ceil(qmin);iqhi=math.floor(qmax);diff=np.zeros(iqhi-iqlo+2,np.int64)
  for rec in summaries['d25_q+1']:
   z=np.load(HERE/'raw'/rec['raw_file'],allow_pickle=False);lam=float(z['wavelength_nm']);w=np.asarray(z['weight_by_surface']);s=np.asarray(z['direction_design'][:,3,:]);valid=(w[:,3]>0)&np.isfinite(s).all(axis=1);s=s[valid]
   kt=s-(s@n)[:,None]*n;dot=kt@g;rad=np.sqrt(np.maximum(dot*dot+1.-np.sum(kt*kt,axis=1),0.));a_um=lam/1000.;lo=(dot-rad)/(a_um/40.);hi=(dot+rad)/(a_um/40.)
   starts=np.maximum(np.ceil(lo).astype(np.int64),iqlo);ends=np.minimum(np.floor(hi).astype(np.int64),iqhi)
   ok=ends>=starts;np.add.at(diff,starts[ok]-iqlo,1);np.add.at(diff,ends[ok]-iqlo+1,-1)
  poss=np.flatnonzero(np.cumsum(diff[:-1])>0)+iqlo
  possible_summary={'density_lines_mm':25,'input_conditions':1496,'ray_nodes_used':int(sum(np.sum(np.load(HERE/'raw'/r['raw_file'],allow_pickle=False)['weight_by_surface'][:,3]>0) for r in summaries['d25_q+1'])),'q_integer_min_possible':int(poss.min()) if len(poss) else None,'q_integer_max_possible':int(poss.max()) if len(poss) else None,'propagating_q_integers':poss.tolist(),'q_orders_formally_full_traced':[0,1,2],'q_orders_only_pilot_or_untraced':'negative orders and all integers outside {0,+1,+2} do not have full-band CCD evaluation'}
 # Save tables and quality summary.
 a2rows=[]
 for (a,b),st in pair_stats.items():
  a2rows.append({'fiber_a':a,'fiber_b':b,'min_same_order_positive_point_distance_mm':st['min_mm'] if np.isfinite(st['min_mm']) else None,'required_A2_clearance_mm':0.027,'point_distance_below_A2_threshold':bool(st['min_mm']<0.027),'same_pixel_condition_pairs':st['same_pixel_condition_pairs'],'same_pixel_count_sum_over_conditions':st['same_pixel_count'],'witness':st['witness']})
 with (RESULTS/'routeA_same_order_fiber_spacing_v1.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(a2rows[0]));w.writeheader();w.writerows(a2rows)
 audit={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01_A','branch_counts':{tag:{'raw_count':node_counts[tag]['summary_records'],'hash_checks_passed':sum(x['tag']==tag and x['raw_sha256_ok'] and x['checkpoint_sha256_ok'] for x in hash_checks),'hash_checks_failed':sum(x['tag']==tag and not(x['raw_sha256_ok'] and x['checkpoint_sha256_ok']) for x in hash_checks)} for tag in integrated},'source_fullNA_normalized_weights':src,'band_power_ledger_average_fraction':{tag:integrated[tag].tolist() for tag in integrated},'node_counts':node_counts,'same_order_cross_fiber_spacing':a2rows,'cross_grating_propagation_bound':possible_summary,'formal_unique_native_histories':sum(x['summary_records']*7680 for x in node_counts.values()),'read_only_raw_hash_checks':len(hash_checks),'status':'COMPLETED' }
 (RESULTS/'routeA_native_postprocess_v1.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'branch_counts':audit['branch_counts'],'source_fullNA_normalized_weights':src,'band_power_ledger_average_fraction':audit['band_power_ledger_average_fraction'],'same_order_cross_fiber_spacing':a2rows,'cross_grating_propagation_bound':possible_summary,'unique_formal_histories':audit['formal_unique_native_histories']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
