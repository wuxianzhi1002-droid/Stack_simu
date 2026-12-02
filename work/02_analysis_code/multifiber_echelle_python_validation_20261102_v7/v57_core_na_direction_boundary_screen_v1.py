from __future__ import annotations
import json,hashlib,time,sys,math
from pathlib import Path
import numpy as np
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';sys.path.insert(0,str(CODE));import wavefront_huygens_pilot as w
SCHED=RES/'v57_fullband_lsf_candidate_schedule_20261103.json';TAB=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';S=json.loads(SCHED.read_text(encoding='utf-8'));NODES=json.loads(TAB.read_text(encoding='utf-8'))['nodes'];OUT=RES/'v57_core_na_direction_boundary_screen_v1';OUT.mkdir(parents=True,exist_ok=True)
DET=w.SURF['Fixed_8192_detector'];HALF=36.864;PITCH=.009;ORDERS=set(range(37,112));FIBERS=range(1,6);PRIMARY=.00625;NAS=[.00625,.02,.10,.22]
BYF={f:sorted([x for x in NODES if int(x['fiber'])==f],key=lambda x:int(x['node'])) for f in FIBERS};SEG={f:[x for x in S['branch_segment_minima'] if int(x['fiber'])==f] for f in FIBERS}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def candidates(f,lam):return sorted({int(x['order']) for x in SEG[f] if float(x['segment_nm'][0])-1e-8<=lam<=float(x['segment_nm'][1])+1e-8})
def margin_ap(local,s):
 a=s['aperture'];v=np.asarray(local[:2],float)-np.array([a.get('dx',0),a.get('dy',0)])
 if a['type']=='circle':return float(a['radius']-np.linalg.norm(v))
 return float(np.min(np.asarray(a['half'],float)-np.abs(v)))
def exact_dirs(na):
 out=[{'label':'center','rho':0.,'phi_deg':0.,'d':[0.,0.,1.]}]
 for k in range(8):
  ph=2*np.pi*k/8;u=na*np.cos(ph);v=na*np.sin(ph);out.append({'label':f'edge_r1_phi{k*45}','rho':1.,'phi_deg':float(k*45),'d':[float(u),float(v),float(np.sqrt(1-u*u-v*v))]})
 return out
def trace(f,node,lam,m,na,dirs):
 src=next(x for x in BYF[f] if int(x['node'])==node);origin=np.array([float(src['field_x_mm']),float(src['field_y_mm']),0.]);rr=[]
 for drec in dirs:
  try:q=w.trace_path(origin,drec['d'],lam/1000.,m)
  except Exception as e:rr.append({'direction':drec,'state':'exception','first_loss':'exception','error':repr(e)});continue
  if q['status']!='ok':
   z={'direction':drec,'state':q['status'],'first_loss':q.get('at')}
   if q.get('at') in w.SURF and q.get('local') is not None:z['first_loss_margin_mm']=margin_ap(q['local'],w.SURF[q['at']])
   rr.append(z);continue
  den=float(DET['R'][:,2]@q['direction'])
  if abs(den)<1e-12:rr.append({'direction':drec,'state':'parallel_detector','first_loss':'detector_plane'});continue
  t=float((DET['P']-q['p'])@DET['R'][:,2]/den)
  if t<=0:rr.append({'direction':drec,'state':'behind_detector','first_loss':'detector_plane'});continue
  xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2];em=HALF-max(abs(xy[0]),abs(xy[1]));ap=[margin_ap(h['local'],w.SURF[h['surface']]) for h in q['hits']]
  rr.append({'direction':drec,'state':'in_array' if em>=0 else 'outside_array','first_loss':None if em>=0 else 'active_detector_edge','detector_xy_mm':xy.tolist(),'edge_margin_px':float(em*1000/PITCH),'min_surface_aperture_margin_mm':min(ap)})
 return {'node':node,'area_weight':float(src['area_weight']),'direction_results':rr,'accepted_count':sum(x['state']=='in_array' for x in rr),'n_directions':len(rr),'min_margin_px':min([x['edge_margin_px'] for x in rr if 'edge_margin_px' in x],default=None)}
# Candidate angle-boundary task selection: all saved handoffs at primary NA (five source sentinels); full 37-node core at spectral edges and top50 minima. Stress NAs only on edge points and five lowest margins.
SENT={f:sorted({21,1,37,19,22}) for f in FIBERS}; tasks={}
def add(f,lam,m,role,mode,na):
 if m not in ORDERS:return
 k=(int(f),round(float(lam),9),int(m),role,mode,float(na));tasks.setdefault(k,None)
for h in S['handoff_transition_probes']:
 f=int(h['fiber']);m=int(h['order']);a,b=map(float,h['bracket_nm'])
 for role,lam in [('left',a),('midpoint',(a+b)/2),('right',b)]:
  for q in sorted(set(candidates(f,lam))|{z for z in (m-1,m,m+1) if z in ORDERS}):add(f,lam,q,'handoff_'+role,'sentinel5',PRIMARY)
for f in FIBERS:
 for lam in [200.,200.125,200.25,599.75,599.875,600.]:
  for m in candidates(f,lam):
   for na in NAS:add(f,lam,m,'band_edge','full37',na)
for rank,x in enumerate(S['lowest_centerline_margins_px']):
 f=int(x['fiber']);m=int(x['order']);lam=float(x['wavelength_nm']);qs=sorted(set(candidates(f,lam))|{z for z in (m-1,m,m+1) if z in ORDERS})
 for q in qs:
  add(f,lam,q,'top50_minimum','full37',PRIMARY)
  if rank<5:
   for na in NAS[1:]:add(f,lam,q,'top5_stress_na','full37',na)
ordered=sorted(tasks);cp=OUT/'checkpoint.json';rows=[];done=set();meta={'identity':'v57 exact direction-cosine NA boundary samples at handoff, spectral edge, and low-margin points','schedule_sha256':sha(SCHED),'source_table_sha256':sha(TAB),'trace_code_sha256':sha(CODE/'wavefront_huygens_pilot.py'),'runner_sha256':sha(__file__),'primary_na':PRIMARY,'stress_nas':NAS[1:],'direction_rule':'center plus 8 exact rho=1 points on direction-cosine circle, phi=0:45:315deg','sentinel_nodes':SENT,'full_nodes':37,'sensor_half_width_mm':HALF,'pixel_um':9,'mechanical_bodies':'BODIES={} in bound trace model; only modeled clear apertures and active detector edge are checked'}
if cp.exists():
 old=json.loads(cp.read_text(encoding='utf-8'))
 if old.get('metadata',{}).get('runner_sha256')==meta['runner_sha256']:
  rows=old.get('rows',[]);done={(r['fiber'],r['wavelength_nm'],r['order'],r['role'],r['source_mode'],r['na']) for r in rows}
t0=time.time();
for ix,key in enumerate(ordered):
 f,lam,m,role,mode,na=key
 if key in done:continue
 ns=SENT[f] if mode=='sentinel5' else [int(x['node']) for x in BYF[f]];dirs=exact_dirs(na);rr=[trace(f,n,lam,m,na,dirs) for n in ns];cnt=sum(x['accepted_count'] for x in rr);den=sum(x['n_directions'] for x in rr);mm=[x['min_margin_px'] for x in rr if x['min_margin_px'] is not None]
 row={'fiber':f,'wavelength_nm':lam,'order':m,'role':role,'source_mode':mode,'assigned_schedule_order':m in candidates(f,lam),'na':na,'n_nodes':len(ns),'n_node_direction_samples':den,'sampled_accept_fraction':cnt/den,'any_sample_in_array':cnt>0,'all_samples_in_array':cnt==den,'min_active_edge_margin_px':min(mm) if mm else None,'node_results':rr};rows.append(row)
 if len(rows)%25==0:
  cp.write_text(json.dumps({'metadata':meta,'stage':'exact_boundary_trace','completed_groups':len(rows),'total_groups':len(ordered),'completed_samples':sum(r['n_node_direction_samples'] for r in rows),'rows':rows,'elapsed_s':time.time()-t0},indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'groups':len(rows),'total':len(ordered),'samples':sum(r['n_node_direction_samples'] for r in rows),'current':{'fiber':f,'lambda':lam,'order':m,'role':role,'na':na}},ensure_ascii=False),flush=True)
# Any candidate-schedule order union at each exact same core node and exact direction label.
groups={}
for r in rows:
 if r['assigned_schedule_order']:groups.setdefault((r['fiber'],r['wavelength_nm'],r['role'],r['source_mode'],r['na']),[]).append(r)
un=[]
for k,gr in sorted(groups.items()):
 maps={}
 for r in gr:
  for nr in r['node_results']:
   maps.setdefault(nr['node'],{})[r['order']]=[z['state']=='in_array' for z in nr['direction_results']]
 acc=tot=0
 for n,om in maps.items():
  for j in range(9):acc+=any(mask[j] for mask in om.values());tot+=1
 un.append({'fiber':k[0],'wavelength_nm':k[1],'role':k[2],'source_mode':k[3],'na':k[4],'candidate_orders':sorted(r['order'] for r in gr),'nodes':len(maps),'joint_candidate_order_accept_fraction':acc/tot if tot else None,'all_node_boundary_samples_in_array':acc==tot})
raw={'metadata':meta,'task_count':len(rows),'sample_count':sum(r['n_node_direction_samples'] for r in rows),'tasks':rows,'candidate_schedule_boundary_union':un,'status':'FINITE EXACT-DIRECTION-BOUNDARY GEOMETRY SCREEN ONLY; no physical efficiencies, diffraction, extraction or housing solids'}
(OUT/'boundary_geometry.json').write_text(json.dumps(raw,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');summary={'metadata':meta,'task_count':len(rows),'sample_count':raw['sample_count'],'union_points':len(un),'candidate_boundary_union_gaps':sum(not x['all_node_boundary_samples_in_array'] for x in un),'min_union_fraction':min((x['joint_candidate_order_accept_fraction'] for x in un if x['joint_candidate_order_accept_fraction'] is not None),default=None),'status':raw['status']};(OUT/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');cp.write_text(json.dumps({'metadata':meta,'stage':'complete','completed_groups':len(rows),'total_groups':len(ordered),'completed_samples':raw['sample_count'],'summary_sha256':sha(OUT/'summary.json'),'elapsed_s':time.time()-t0},indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'output':str(OUT),'groups':len(rows),'samples':raw['sample_count'],'union_points':len(un),'gaps':summary['candidate_boundary_union_gaps'],'summary_sha256':sha(OUT/'summary.json')},ensure_ascii=False),flush=True)
