from __future__ import annotations
import json,hashlib,time,sys
from pathlib import Path
import numpy as np
CODE=Path(__file__).resolve().parent;ROOT=CODE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE));import wavefront_huygens_pilot as w
SCHED=RES/'v57_fullband_lsf_candidate_schedule_20261103.json';TAB=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';ALL=RES/'v57_all_order_handoff_coverage_recheck_v1/all_order_coverage.json'
S=json.loads(SCHED.read_text(encoding='utf-8'));NODES=json.loads(TAB.read_text(encoding='utf-8'))['nodes'];ALLR=json.loads(ALL.read_text(encoding='utf-8'))['rows'];OUT=RES/'v57_core_na_handoff_edge_screen_v1';OUT.mkdir(parents=True,exist_ok=True)
DET=w.SURF['Fixed_8192_detector'];HALF=36.864;PITCH=.009;ORDERS=set(range(37,112));FIBERS=range(1,6);PRIMARY=.00625;NAS=[.00625,.02,.10,.22]
BYF={f:sorted([x for x in NODES if int(x['fiber'])==f],key=lambda x:int(x['node'])) for f in FIBERS};SEG={f:[x for x in S['branch_segment_minima'] if int(x['fiber'])==f] for f in FIBERS}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def candidates(f,lam):return sorted({int(x['order']) for x in SEG[f] if float(x['segment_nm'][0])-1e-8<=lam<=float(x['segment_nm'][1])+1e-8})
def margin_ap(local,s):
 a=s['aperture'];v=np.asarray(local[:2],float)-np.array([a.get('dx',0),a.get('dy',0)])
 if a['type']=='circle':return float(a['radius']-np.linalg.norm(v))
 return float(np.min(np.asarray(a['half'],float)-np.abs(v)))
def trace(f,node,lam,m,na,dirs):
 src=next(x for x in BYF[f] if int(x['node'])==node);origin=np.array([float(src['field_x_mm']),float(src['field_y_mm']),0.]);rr=[]
 for di,d in enumerate(dirs):
  try:q=w.trace_path(origin,d,lam/1000.,m)
  except Exception as e:rr.append({'direction_index':di,'state':'exception','first_loss':'exception','error':repr(e)});continue
  if q['status']!='ok':
   x={'direction_index':di,'state':q['status'],'first_loss':q.get('at')}
   if q.get('at') in w.SURF and q.get('local') is not None:x['first_loss_margin_mm']=margin_ap(q['local'],w.SURF[q['at']])
   rr.append(x);continue
  den=float(DET['R'][:,2]@q['direction'])
  if abs(den)<1e-12:rr.append({'direction_index':di,'state':'parallel_detector','first_loss':'detector_plane'});continue
  t=float((DET['P']-q['p'])@DET['R'][:,2]/den)
  if t<=0:rr.append({'direction_index':di,'state':'behind_detector','first_loss':'detector_plane'});continue
  xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2];em=HALF-max(abs(xy[0]),abs(xy[1]));ap=[margin_ap(h['local'],w.SURF[h['surface']]) for h in q['hits']]
  rr.append({'direction_index':di,'state':'in_array' if em>=0 else 'outside_array','first_loss':None if em>=0 else 'active_detector_edge','detector_xy_mm':xy.tolist(),'edge_margin_px':float(em*1000/PITCH),'min_surface_aperture_margin_mm':min(ap)})
 inside=sum(r['state']=='in_array' for r in rr);marg=[r['edge_margin_px'] for r in rr if 'edge_margin_px' in r]
 return {'node':node,'area_weight':float(src['area_weight']),'direction_results':rr,'inside_directions':inside,'n_directions':len(rr),'accept_fraction':inside/len(rr),'min_margin_px':min(marg) if marg else None,'first_loss_counts':{x:sum(r.get('first_loss')==x for r in rr) for x in sorted({str(r.get('first_loss')) for r in rr})}}
# Build centers+edge sentinels based on actual absolute source position table; all edges are nodes in 37-point stencil.
SENTINELS={}
for f in FIBERS:
 d=BYF[f];xy={int(x['node']):(float(x['offset_x_mm']),float(x['offset_y_mm'])) for x in d};selected={21,1,37,19,22};SENTINELS[f]=sorted(selected)
# Each task key represents one fiber/order/lambda/NA/source stencil/role. All inputs are frozen by hashes.
tasks={}
def add(f,lam,m,role,source_mode,na,assigned=True):
 if m not in ORDERS:return
 key=(int(f),round(float(lam),9),int(m),role,source_mode,float(na));tasks.setdefault(key,{'assigned_schedule_order':assigned})
# Saved handoff boundary left/mid/right: candidate schedule orders plus the transitioning order and adjacent diagnostic orders.
for h in S['handoff_transition_probes']:
 f=int(h['fiber']);m=int(h['order']);a,b=map(float,h['bracket_nm'])
 for role,lam in [('left',a),('midpoint',(a+b)/2),('right',b)]:
  cset=set(candidates(f,lam));
  for q in (m-1,m,m+1):
   if q in ORDERS:add(f,lam,q,'handoff_'+role,'sentinel5',PRIMARY,q in cset)
  for q in cset:add(f,lam,q,'handoff_'+role,'sentinel5',PRIMARY,True)
# Band endpoints and near-endpoint wavelengths for every fiber; all candidate orders, full source stencil, four NA cases.
EDGE_LAMS=[200.,200.125,200.25,599.75,599.875,600.]
for f in FIBERS:
 for lam in EDGE_LAMS:
  cset=candidates(f,lam)
  for m in cset:
   for na in NAS:add(f,lam,m,'band_edge','full37',na,True)
# Top50 low-margin samples: selected order +/-1, full 37 nodes; stress NA at the five worst margins.
low=S['lowest_centerline_margins_px']
for rank,x in enumerate(low):
 f=int(x['fiber']);m=int(x['order']);lam=float(x['wavelength_nm']);cset=set(candidates(f,lam));orders=set(cset)|{q for q in (m-1,m,m+1) if q in ORDERS}
 for q in orders:
  add(f,lam,q,'top50_minimum','full37',PRIMARY,q in cset)
  if rank<5:
   for na in NAS[1:]:add(f,lam,q,'top5_stress_na','full37',na,q in cset)
# Create a deterministic task grid; direction quadrature is uniform-area equal-solid-angle 2 radial x 8 azimuth bins.
ordered=sorted(tasks);state_path=OUT/'checkpoint.json';rows=[];done=set()
meta={'identity':'v57 candidate source-core plus NA geometry screen at handoff, band-edge, and low-margin points','schedule_sha256':sha(SCHED),'source_table_sha256':sha(TAB),'all_order_geometry_sha256':sha(ALL),'trace_code_sha256':sha(CODE/'wavefront_huygens_pilot.py'),'runner_sha256':sha(__file__),'orders_range':[37,111],'primary_na':PRIMARY,'stress_nas':NAS[1:],'na_rule':'angle_rule(nr=2,nphi=8): 16 equal-solid-angle cells, equal direction weights; not a continuous angular proof','sentinel_nodes_by_fiber':{str(f):SENTINELS[f] for f in FIBERS},'full_nodes':37,'sensor_half_width_mm':HALF,'pixel_um':9,'mechanical_bodies':'BODIES={} in bound trace model; only modeled clear apertures and detector edge are tested'}
if state_path.exists():
 old=json.loads(state_path.read_text(encoding='utf-8'))
 if old.get('metadata',{}).get('runner_sha256')==meta['runner_sha256']:
  rows=old.get('rows',[]);done={tuple(r[k] for k in ['fiber','wavelength_nm','order','role','source_mode','na']) for r in rows}
start=time.time();total_traces=sum((5 if k[4]=='sentinel5' else 37)*16 for k in ordered)
for idx,key in enumerate(ordered):
 f,lam,m,role,mode,na=key
 if key in done:continue
 dirs,dw=w.angle_rule(2,8,na);nodes=SENTINELS[f] if mode=='sentinel5' else [int(x['node']) for x in BYF[f]]
 rr=[trace(f,n,lam,m,na,dirs) for n in nodes];inside=sum(x['inside_directions'] for x in rr);den=sum(x['n_directions'] for x in rr);validm=[x['min_margin_px'] for x in rr if x['min_margin_px'] is not None]
 row={'fiber':f,'wavelength_nm':lam,'order':m,'role':role,'source_mode':mode,'assigned_schedule_order':tasks[key]['assigned_schedule_order'],'na':na,'n_source_nodes':len(nodes),'n_source_direction_rays':den,'equal_area_node_direction_accept_fraction':inside/den,'any_source_node_direction_in_array':inside>0,'all_sampled_source_node_directions_in_array':inside==den,'minimum_active_edge_margin_px':min(validm) if validm else None,'node_results':rr}
 rows.append(row)
 if (idx+1)%25==0:
  state_path.write_text(json.dumps({'metadata':meta,'stage':'core_na_direct_trace','completed_groups':len(rows),'total_groups':len(ordered),'completed_rays':sum(x['n_source_direction_rays'] for x in rows),'estimated_total_rays':total_traces,'rows':rows,'elapsed_wall_s':time.time()-start},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
  print(json.dumps({'groups':len(rows),'total_groups':len(ordered),'rays':sum(x['n_source_direction_rays'] for x in rows),'current':{'fiber':f,'lambda':lam,'order':m,'role':role,'na':na}},ensure_ascii=False),flush=True)
# Aggregate assigned schedule orders by sampled fiber/lambda/role/NA/source set using same source node and direction index union.
# For each source node and direction, count reception by at least one assigned candidate order.
groups={}
for r in rows:
 if not r['assigned_schedule_order']:continue
 k=(r['fiber'],r['wavelength_nm'],r['role'],r['source_mode'],r['na']);groups.setdefault(k,[]).append(r)
union=[]
for k,rr in sorted(groups.items()):
 node_maps={}
 for r in rr:
  for nr in r['node_results']:
   node_maps.setdefault(nr['node'],{'area_weight':nr['area_weight'],'order_masks':[]})['order_masks'].append([z['state']=='in_array' for z in nr['direction_results']])
 accept=0;total=0;node_summary=[]
 for n,x in sorted(node_maps.items()):
  masks=x['order_masks'];cnt=sum(any(mask[d] for mask in masks) for d in range(16));accept+=cnt;total+=16
  node_summary.append({'node':n,'union_accepted_directions':cnt,'n_directions':16,'union_accept_fraction':cnt/16})
 union.append({'fiber':k[0],'wavelength_nm':k[1],'role':k[2],'source_mode':k[3],'na':k[4],'assigned_candidate_orders_tested':sorted(r['order'] for r in rr),'nodes':len(node_maps),'joint_order_union_accept_fraction':accept/total if total else None,'all_sampled_core_na_directions_in_array':accept==total,'node_summary':node_summary})
meta['runner_sha256']=sha(__file__)
raw={'metadata':meta,'task_count':len(rows),'source_trace_count':sum(r['n_source_direction_rays'] for r in rows),'tasks':rows,'candidate_schedule_joint_union':union,'status':'GEOMETRY SCREEN ONLY; finite samples, no physical efficiency, diffraction, polarization, fixed extraction or housing solids'}
(OUT/'core_na_geometry.json').write_text(json.dumps(raw,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');summary={'metadata':meta,'task_count':len(rows),'source_trace_count':raw['source_trace_count'],'candidate_schedule_union_points':len(union),'candidate_schedule_union_gaps':sum(not x['all_sampled_core_na_directions_in_array'] for x in union),'lowest_union_acceptance':min((x['joint_order_union_accept_fraction'] for x in union if x['joint_order_union_accept_fraction'] is not None),default=None),'status':raw['status']}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');state_path.write_text(json.dumps({'metadata':meta,'stage':'complete','completed_groups':len(rows),'total_groups':len(ordered),'completed_rays':raw['source_trace_count'],'estimated_total_rays':total_traces,'summary_sha256':sha(OUT/'summary.json'),'elapsed_wall_s':time.time()-start},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({'output':str(OUT),'groups':len(rows),'rays':raw['source_trace_count'],'union_points':len(union),'gaps':summary['candidate_schedule_union_gaps'],'summary_sha256':sha(OUT/'summary.json'),'elapsed_s':time.time()-start},ensure_ascii=False),flush=True)
