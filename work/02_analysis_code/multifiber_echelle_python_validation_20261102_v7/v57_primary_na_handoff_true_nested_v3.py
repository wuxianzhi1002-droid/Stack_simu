from __future__ import annotations
from pathlib import Path
import hashlib, json, math, os, re, sys, time
import numpy as np

ROOT=Path.cwd()
CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
V1=RES/'v57_primary_na_handoff_angular_refine_v1'
V2=RES/'v57_primary_na_handoff_midpoints_angular_refine_v2'
SCHED=RES/'v57_fullband_lsf_candidate_schedule_20261103.json'
TAB=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
OUT=RES/'v57_primary_na_handoff_true_nested_v3'
OUT.mkdir(parents=True,exist_ok=True)
JSONL=OUT/'groups.jsonl'; CP=OUT/'checkpoint.json'; SUMMARY=OUT/'summary.json'
sys.path.insert(0,str(CODE)); import wavefront_huygens_pilot as w
PRIMARY=.00625; HALF_MM=36.864; PITCH_MM=.009; DET=w.SURF['Fixed_8192_detector']

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest().upper()

def radii(n): return [math.sqrt((i+.5)/n) for i in range(n)]
v1r=radii(4); v2r=radii(8)
allr=sorted(set(v1r+v2r)); childr=sorted(set(allr+[(a+b)/2 for a,b in zip(allr[:-1],allr[1:])]))
# 64-point interior angle grid contains v1's 16 and v2's 32 directions.
phi_i=[math.radians(11.25+5.625*k) for k in range(64)]
# 128-point boundary grid contains v1's 32 and v2's 64 directions.
phi_b=[math.radians(5.625+2.8125*k) for k in range(128)]
def direction(r,phi):
 x=PRIMARY*r*math.cos(phi); y=PRIMARY*r*math.sin(phi); return [x,y,math.sqrt(max(0.,1-x*x-y*y))]
child_i=[direction(r,p) for r in childr for p in phi_i]
# Radial Voronoi weights in s=rho^2 make the expanded nonuniform nested set an area quadrature.
svals=[r*r for r in childr]
sbounds=[0.]+[(a+b)/2 for a,b in zip(svals[:-1],svals[1:])]+[1.]
radial_weights=[sbounds[i+1]-sbounds[i] for i in range(len(childr))]
child_i_weights=[rw/len(phi_i) for rw in radial_weights for _ in phi_i]
child_b=[direction(1.,p) for p in phi_b]
# Independent deterministic low-discrepancy holdout: Halton disk interior plus phase-shifted rho=1.
def halton(i,b):
 f=1.; x=0.
 while i:
  f/=b; x+=f*(i%b); i//=b
 return x
hold_i=[direction(math.sqrt(halton(j,2)),2*math.pi*halton(j,3)) for j in range(1,129)]
hold_b=[direction(1.,2*math.pi*(k+.271828)/64) for k in range(64)]
S=json.loads(SCHED.read_text(encoding='utf-8')); NODES=json.loads(TAB.read_text(encoding='utf-8'))['nodes']
BYF={f:sorted([x for x in NODES if int(x['fiber'])==f],key=lambda x:int(x['node'])) for f in range(1,6)}
# Index input JSONL byte offsets without retaining large records in memory.
def index_jsonl(path):
 out={}; pattern=re.compile(rb'^\{"key":\[(\d+),([^,]+),"([^"]+)"\]')
 with Path(path).open('rb') as f:
  while True:
   off=f.tell(); line=f.readline()
   if not line: break
   m=pattern.match(line)
   if not m: raise ValueError(f'Cannot parse key prefix at {path}:{off}')
   key=(int(m.group(1)),round(float(m.group(2)),9),m.group(3).decode('ascii'))
   out[key]=off
 return out
V1_IDX=index_jsonl(V1/'groups.jsonl'); V2_IDX=index_jsonl(V2/'groups.jsonl')
# V2 carries the frozen 722 handoff key list and assigned schedule orders.
keys=[]; taskmeta={}
with (V2/'groups.jsonl').open('r',encoding='utf-8') as f:
 for line in f:
  r=json.loads(line); key=(int(r['fiber']),round(float(r['wavelength_nm']),9),r['source_mode'])
  keys.append(key); taskmeta[key]={'orders_tested':[int(x) for x in r['orders_tested']],
      'assignments':{int(m):bool(v) for m,v in r['candidate_order_assignments'].items()},'roles':r.get('roles',[])}
if len(keys)!=722: raise ValueError(f'expected frozen v2 722 groups, got {len(keys)}')

def corrected_margin(xy):
 if not isinstance(xy,(list,tuple)) or len(xy)!=2: return None
 return (HALF_MM-max(abs(float(xy[0])),abs(float(xy[1]))))/PITCH_MM

def trace(origin,lam_nm,m,d):
 try: q=w.trace_path(origin,d,lam_nm/1000.,m)
 except Exception as e: return {'state':'exception','first_loss':'exception','error':repr(e)}
 if q['status']!='ok': return {'state':q['status'],'first_loss':q.get('at')}
 den=float(DET['R'][:,2]@q['direction'])
 if abs(den)<1e-12: return {'state':'parallel_detector','first_loss':'detector_plane'}
 t=float((DET['P']-q['p'])@DET['R'][:,2]/den)
 if t<=0: return {'state':'behind_detector','first_loss':'detector_plane'}
 xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2].astype(float).tolist()
 margin=corrected_margin(xy)
 return {'state':'in_array' if margin is not None and margin>=0 else 'outside_array','first_loss':None if margin is not None and margin>=0 else 'active_detector_edge','detector_xy_mm':xy,'edge_margin_px':margin}

def summarize(vals,weights=None):
 margins=[v['edge_margin_px'] for v in vals if v.get('edge_margin_px') is not None]
 states={}
 for v in vals: states[v['state']]=states.get(v['state'],0)+1
 fraction=(sum(float(weights[i]) for i,v in enumerate(vals) if v['state']=='in_array')/sum(weights)) if weights is not None and vals else (sum(v['state']=='in_array' for v in vals)/len(vals) if vals else None)
 return {'n':len(vals),'accepted':sum(v['state']=='in_array' for v in vals),'fraction':fraction,
         'no_detector_intersection':sum(v.get('edge_margin_px') is None for v in vals),'state_counts':states,
         'min_margin_px':min(margins) if margins else None,'max_margin_px':max(margins) if margins else None}

def compare_parent(child_vals,parent_row,grid):
 # child_vals indexed in child direction ordering; parent row stores v1/v2 order.
 changes=[];xymax=0.;mmax=0.; flips=0; nmatch=0
 for node in parent_row.get('nodes',[]):
  nid=int(node['node'])
  for op in node['orders']:
   m=int(op['order']); arr=op.get('interior_results' if grid.endswith('interior') else 'boundary_results',[])
   lookup=child_vals.get((nid,m,grid),[])
   # grid map is represented by explicit parent-to-child indices.
   for pi,ci in enumerate(grid_indices(grid)):
    if pi>=len(arr) or ci>=len(lookup): continue
    old=arr[pi]; new=lookup[ci]; nmatch+=1
    old_state=old.get('state'); new_state=new.get('state')
    if old_state!=new_state: flips+=1
    a=corrected_margin(old.get('detector_xy_mm')); b=new.get('edge_margin_px')
    if a is not None and b is not None:
     mmax=max(mmax,abs(a-b))
    x=old.get('detector_xy_mm'); y=new.get('detector_xy_mm')
    if x and y: xymax=max(xymax,max(abs(float(x[k])-float(y[k])) for k in (0,1)))
 return {'matched_rays':nmatch,'state_flips':flips,'max_abs_corrected_margin_delta_px':mmax,'max_abs_xy_delta_mm':xymax}
# Mappings retain every parent point as an exact subset of child samples.
ri={round(v,14):i for i,v in enumerate(childr)}
def grid_indices(name):
 if name=='v1_interior':
  return [ri[round(r,14)]*64+4*k for r in v1r for k in range(16)]
 if name=='v2_interior':
  return [ri[round(r,14)]*64+2*k for r in v2r for k in range(32)]
 if name=='v1_boundary': return [4*k for k in range(32)]
 if name=='v2_boundary': return [2*k for k in range(64)]
 raise ValueError(name)

# Guard exact parent-to-child coordinate membership before any tracing.
assert len(grid_indices('v1_interior'))==64 and len(set(grid_indices('v1_interior')))==64
assert len(grid_indices('v2_interior'))==256 and len(set(grid_indices('v2_interior')))==256
assert len(grid_indices('v1_boundary'))==32 and len(grid_indices('v2_boundary'))==64
def _assert_parent_coords(parent_radii,nphi_parent,phi_step_parent,grid):
 ids=grid_indices(grid); j=0; errs=[]
 for r in parent_radii:
  for k in range(nphi_parent):
   p=math.radians(11.25+phi_step_parent*k) if 'interior' in grid else math.radians(5.625+phi_step_parent*k)
   expected=direction(r,p) if 'interior' in grid else direction(1.,p)
   actual=child_i[ids[j]] if 'interior' in grid else child_b[ids[j]]
   errs.append(max(abs(expected[a]-actual[a]) for a in range(3))); j+=1
 assert max(errs,default=0.)<1e-15, (grid,max(errs))
_assert_parent_coords(v1r,16,22.5,'v1_interior')
_assert_parent_coords(v2r,32,11.25,'v2_interior')
_assert_parent_coords([1.],32,11.25,'v1_boundary')
_assert_parent_coords([1.],64,5.625,'v2_boundary')
assert abs(sum(child_i_weights)-1.)<1e-12

def load_parent(path,offset):
 with Path(path).open('rb') as f: f.seek(offset); return json.loads(f.readline())

def run_group(key):
 f,lam,mode=key; tm=taskmeta[key]; node_ids=([1,19,21,22,37] if mode=='sentinel5' else [int(x['node']) for x in BYF[f]])
 srcmap={int(x['node']):x for x in BYF[f]}; orders=tm['orders_tested']; assigned=[m for m in orders if tm['assignments'].get(m,False)]
 vals={}; order_stats={}; union_stats={}
 for ni in node_ids:
  src=srcmap[ni]; origin=np.array([float(src['field_x_mm']),float(src['field_y_mm']),0.]);
  for m in orders:
   vi=[trace(origin,lam,m,d) for d in child_i]; vb=[trace(origin,lam,m,d) for d in child_b]
   vh=[trace(origin,lam,m,d) for d in hold_i]; vbh=[trace(origin,lam,m,d) for d in hold_b]
   vals[(ni,m,'v3_interior')]=vi; vals[(ni,m,'v3_boundary')]=vb
   vals[(ni,m,'holdout_interior')]=vh; vals[(ni,m,'holdout_boundary')]=vbh
   order_stats[f'{ni}:{m}']={'assigned':m in assigned,'v3_interior':summarize(vi,child_i_weights),'v3_boundary':summarize(vb),'holdout_interior':summarize(vh),'holdout_boundary':summarize(vbh)}
  for label,dirs,grid in [('v3_interior',child_i,'v3_interior'),('v3_boundary',child_b,'v3_boundary'),('holdout_interior',hold_i,'holdout_interior'),('holdout_boundary',hold_b,'holdout_boundary')]:
   n=len(dirs); accepted=0; weighted_accepted=0.; margins=[]; no_xy=0
   weights=child_i_weights if label=='v3_interior' else ([1./n]*n if n else [])
   for i in range(n):
    candidates=[vals[(ni,m,grid)][i] for m in assigned]
    isok=any(x['state']=='in_array' for x in candidates)
    accepted+=isok
    if isok: weighted_accepted+=weights[i]
    mm=[x['edge_margin_px'] for x in candidates if x.get('edge_margin_px') is not None]
    if mm: margins.append(max(mm))
    else: no_xy+=1
   union_stats[f'{ni}:{label}']={'n':n,'accepted':accepted,'fraction':weighted_accepted if label=='v3_interior' else (accepted/n if n else None),'raw_count_fraction':accepted/n if n else None,'no_candidate_detector_intersection':no_xy,'min_best_assigned_margin_px':min(margins) if margins else None}
 v2cmp=None; v1cmp=None
 if key in V2_IDX:
  pr=load_parent(V2/'groups.jsonl',V2_IDX[key]);
  # Use the stored v2 ray arrays as parent reference; compare only assigned and all tested orders.
  cv={}
  for nd in node_ids:
   for m in orders:
    cv[(nd,m,'v2_interior')]=vals[(nd,m,'v3_interior')]
    cv[(nd,m,'v2_boundary')]=vals[(nd,m,'v3_boundary')]
  # Provide comparator using parent loop and explicit subset indices.
  stats=[]
  for node in pr['nodes']:
   ni=int(node['node'])
   for op in node['orders']:
    m=int(op['order'])
    for g,label in [('interior_results','v2_interior'),('boundary_results','v2_boundary')]:
     arr=op.get(g,[]); child=vals.get((ni,m,'v3_interior' if g=='interior_results' else 'v3_boundary'),[])
     ids=grid_indices('v2_'+('interior' if g=='interior_results' else 'boundary'))
     deltas=[]; flips=0; xyerr=0.; n=0
     for pi,ci in enumerate(ids):
      if pi>=len(arr): continue
      old=arr[pi]; new=child[ci]; n+=1; flips+=old.get('state')!=new.get('state')
      a=corrected_margin(old.get('detector_xy_mm')); b=new.get('edge_margin_px')
      if a is not None and b is not None: deltas.append(abs(a-b))
      if old.get('detector_xy_mm') and new.get('detector_xy_mm'):
       xyerr=max(xyerr,max(abs(float(old['detector_xy_mm'][q])-new['detector_xy_mm'][q]) for q in (0,1)))
     stats.append({'node':ni,'order':m,'grid':label,'matched_rays':n,'state_flips':flips,'max_abs_corrected_margin_delta_px':max(deltas,default=None),'max_abs_xy_delta_mm':xyerr})
  v2cmp={'n_stats':len(stats),'total_matched_rays':sum(x['matched_rays'] for x in stats),'state_flips':sum(x['state_flips'] for x in stats),'max_abs_corrected_margin_delta_px':max((x['max_abs_corrected_margin_delta_px'] or 0 for x in stats),default=None),'max_abs_xy_delta_mm':max((x['max_abs_xy_delta_mm'] for x in stats),default=0),'stats':stats}
 if key in V1_IDX:
  pr=load_parent(V1/'groups.jsonl',V1_IDX[key]); stats=[]
  for node in pr['nodes']:
   ni=int(node['node'])
   for op in node['orders']:
    m=int(op['order'])
    for g,label in [('interior_results','v1_interior'),('boundary_results','v1_boundary')]:
     arr=op.get(g,[]); child=vals.get((ni,m,'v3_interior' if g=='interior_results' else 'v3_boundary'),[])
     ids=grid_indices(label); deltas=[]; flips=0; xyerr=0.; n=0
     for pi,ci in enumerate(ids):
      if pi>=len(arr): continue
      old=arr[pi]; new=child[ci]; n+=1; flips+=old.get('state')!=new.get('state')
      a=corrected_margin(old.get('detector_xy_mm')); b=new.get('edge_margin_px')
      if a is not None and b is not None: deltas.append(abs(a-b))
      if old.get('detector_xy_mm') and new.get('detector_xy_mm'):
       xyerr=max(xyerr,max(abs(float(old['detector_xy_mm'][q])-new['detector_xy_mm'][q]) for q in (0,1)))
     stats.append({'node':ni,'order':m,'grid':label,'matched_rays':n,'state_flips':flips,'max_abs_corrected_margin_delta_px':max(deltas,default=None),'max_abs_xy_delta_mm':xyerr})
  v1cmp={'n_stats':len(stats),'total_matched_rays':sum(x['matched_rays'] for x in stats),'state_flips':sum(x['state_flips'] for x in stats),'max_abs_corrected_margin_delta_px':max((x['max_abs_corrected_margin_delta_px'] or 0 for x in stats),default=None),'max_abs_xy_delta_mm':max((x['max_abs_xy_delta_mm'] for x in stats),default=0),'stats':stats}
 return {'key':[f,lam,mode],'fiber':f,'wavelength_nm':lam,'source_mode':mode,'roles':tm['roles'],'orders_tested':orders,'candidate_order_assignments':{str(m):tm['assignments'].get(m,False) for m in orders},'n_nodes':len(node_ids),'grid_counts':{'v1_parent_interior':64,'v2_parent_interior':256,'v3_child_interior':len(child_i),'v1_parent_rho1':32,'v2_parent_rho1':64,'v3_child_rho1':len(child_b),'independent_holdout_interior':len(hold_i),'independent_holdout_rho1':len(hold_b)},'per_node_order':order_stats,'assigned_order_union':union_stats,'parent_replay_v2':v2cmp,'parent_replay_v1_if_exact_key':v1cmp,'status':'FINITE PRIMARY-NA GEOMETRY ONLY; nested angular/radial finite samples and independent holdout; no continuous NA/lambda bound, no bodies, efficiencies, or diffraction'}

META={'identity':'v57 primary-NA true nested handoff-midpoint refinement v3','task_id':'TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','v1_groups_sha256':sha(V1/'groups.jsonl'),'v2_groups_sha256':sha(V2/'groups.jsonl'),'schedule_sha256':sha(SCHED),'source_table_sha256':sha(TAB),'trace_code_sha256':sha(CODE/'wavefront_huygens_pilot.py'),'runner_sha256':sha(__file__),'primary_na':PRIMARY,'detector_half_width_mm':HALF_MM,'pixel_pitch_mm':PITCH_MM,'correct_margin_formula':'(36.864 - max(abs(x_mm),abs(y_mm))) / 0.009','v1_interior':{'radii':v1r,'phi_deg':'11.25+22.5*k; k=0..15'},'v2_interior':{'radii':v2r,'phi_deg':'11.25+11.25*k; k=0..31'},'v3_interior':{'radii':childr,'rho_squared_voronoi_area_weights':radial_weights,'phi_deg':'11.25+5.625*k; k=0..63','contains_v1_v2_parent_points':True,'sample_count':len(child_i),'direction_weights_sum':sum(child_i_weights)},'v1_rho1':'5.625+11.25*k; k=0..31','v2_rho1':'5.625+5.625*k; k=0..63','v3_rho1':'5.625+2.8125*k; k=0..127','holdout':'128 deterministic Halton equal-area disk directions plus 64 phase-offset rho=1 directions; not used to tune child grid','groups_source':'frozen v2 JSONL 722 handoff midpoint groups; no active append dependency','limitations':'finite source nodes and finite NA directions only; cannot bound continuous NA/wavelength between samples; BODIES={} and no diffraction/order efficiencies'}

if '--validate-only' in sys.argv:
 print(json.dumps({'groups':len(keys),'v1_indexed_groups':len(V1_IDX),'v2_indexed_groups':len(V2_IDX),'child_interior_radii':len(childr),'child_interior_directions':len(child_i),'v1_membership':len(grid_indices('v1_interior')),'v2_membership':len(grid_indices('v2_interior')),'boundary_v1':len(grid_indices('v1_boundary')),'boundary_v2':len(grid_indices('v2_boundary')),'child_weight_sum':sum(child_i_weights),'runner_sha256':sha(__file__)},ensure_ascii=False),flush=True)
 sys.exit(0)

# Resume only from complete JSONL lines; each group append is flushed before checkpoint.
completed=set()
if JSONL.exists():
 with JSONL.open('r',encoding='utf-8') as f:
  for line in f:
   if line.strip(): completed.add(tuple(json.loads(line)['key']))
start=time.time(); completed_start=len(completed)
for ix,key in enumerate(keys,1):
 if key in completed: continue
 row=run_group(key)
 with JSONL.open('a',encoding='utf-8') as out: out.write(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n'); out.flush(); os.fsync(out.fileno())
 completed.add(key)
 if len(completed)%5==0 or len(completed)==len(keys):
  cp={'metadata':META,'completed_groups':len(completed),'total_groups':len(keys),'last_key':row['key'],'elapsed_this_run_s':time.time()-start,'jsonl_bytes':JSONL.stat().st_size,'jsonl_sha256':sha(JSONL),'status':'running'}
  CP.write_text(json.dumps(cp,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
  print(json.dumps({'completed':len(completed),'total':len(keys),'last_key':row['key'],'elapsed_s':round(time.time()-start,1)},ensure_ascii=False),flush=True)
# Streaming final aggregate; no giant list.
counts={'v3_interior_min':1.,'v3_boundary_min':1.,'holdout_interior_min':1.,'holdout_boundary_min':1.}; gaps={k:0 for k in counts}; groups=0; maxparent={'v1':0.,'v2':0.}; flips={'v1':0,'v2':0}
with JSONL.open('r',encoding='utf-8') as f:
 for line in f:
  if not line.strip(): continue
  r=json.loads(line); groups+=1
  for label,keyname in [('v3_interior_min','v3_interior'),('v3_boundary_min','v3_boundary'),('holdout_interior_min','holdout_interior'),('holdout_boundary_min','holdout_boundary')]:
   vals=[v['fraction'] for k,v in r['assigned_order_union'].items() if k.endswith(':'+keyname) and v['fraction'] is not None]
   if vals:
    q=min(vals); counts[label]=min(counts[label],q); gaps[label]+=sum(x<1 for x in vals)
  for p in ('v1','v2'):
   obj=r.get('parent_replay_'+p)
   if obj:
    maxparent[p]=max(maxparent[p],obj.get('max_abs_corrected_margin_delta_px') or 0.); flips[p]+=obj.get('state_flips',0)
summary={'metadata':META,'groups_completed':groups,'expected_groups':len(keys),'min_acceptance_fractions':counts,'group_node_grid_gaps':gaps,'parent_replay_max_corrected_margin_delta_px':maxparent,'parent_replay_state_flips':flips,'status':'FINITE GRID SUMMARY ONLY; not continuous wavelength/NA proof and not physical obscuration/efficiency validation'}
SUMMARY.write_text(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
CP.write_text(json.dumps({'metadata':META,'completed_groups':groups,'total_groups':len(keys),'summary_sha256':sha(SUMMARY),'jsonl_sha256':sha(JSONL),'elapsed_this_run_s':time.time()-start,'status':'complete'},ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps({'groups':groups,'summary_sha256':sha(SUMMARY),'jsonl_sha256':sha(JSONL),'elapsed_s':round(time.time()-start,1)},ensure_ascii=False),flush=True)
