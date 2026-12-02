from __future__ import annotations
import argparse, hashlib, json, math
from collections import defaultdict
from pathlib import Path
ROOT=Path.cwd()
BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
SCHEDULE=BASE/'v57_fullband_lsf_candidate_schedule_20261103.json'
PREP=BASE/'v57_fivefiber_promoted_adaptive_manifest_prep_v1/selection_manifest_prep.json'
HALF_MM=36.864; PITCH_MM=.009; FIBERS=range(1,6); ORDERS=range(37,112)
def sha_file(p:Path)->str:
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def require_complete(bound:Path):
 manp=bound/'bound_prefix_manifest.json'; rowp=bound/'order_samples_checkpoint_bound.jsonl'
 if not manp.is_file() or not rowp.is_file():raise RuntimeError('bound prefix files missing')
 man=json.loads(manp.read_text(encoding='utf-8'))
 n=int(man.get('bound_prefix_rows',-1)); expected=5*201*75
 if n!=expected or int(man.get('unique_keys',-1))!=expected or int(man.get('duplicates',-1)) or int(man.get('malformed',-1)):
  raise RuntimeError(f'need complete clean 75,375-row prefix; got {n} rows')
 if int(man.get('excluded_post_checkpoint_rows',-1))<0 or not man.get('excluded_rows_are_not_used'):
  raise RuntimeError('snapshot does not certify checkpoint-bound immutable prefix')
 digest=sha_file(rowp)
 if digest!=man.get('bound_prefix_sha256','').upper():raise RuntimeError('bound JSONL hash mismatch')
 if rowp.stat().st_size==0:raise RuntimeError('empty bound JSONL')
 rows={}; order_masks={}; exceptions=defaultdict(int)
 with rowp.open(encoding='utf-8') as f:
  for lineno,line in enumerate(f,1):
   if not line.strip():continue
   r=json.loads(line); key=(int(r['fiber']),round(float(r['wavelength_nm']),9),int(r['order']))
   if key in rows:raise RuntimeError(f'duplicate row {key}')
   if key[0] not in FIBERS or key[2] not in ORDERS:raise RuntimeError(f'out-of-domain key {key}')
   nodes=r.get('nodes',[])
   if len(nodes)!=37 or {int(x['node']) for x in nodes}!=set(range(1,38)):raise RuntimeError(f'incomplete 37-node row {key}')
   for node in nodes:
    for cls,count in node.get('first_loss_counts',{}).items():
     if cls in ('exception','unclassified_exception'):exceptions[cls]+=int(count)
   rows[key]=r
   order_masks[key]=tuple(int(x['accepted_direction_mask_hex'],16) for x in nodes)
 if len(rows)!=expected:raise RuntimeError(f'parsed {len(rows)} rows, expected {expected}')
 lams=tuple(float(x) for x in range(200,601,2))
 for f in FIBERS:
  got=sorted(l for ff,l,m in rows if ff==f and m==37)
  if got!=list(lams):raise RuntimeError(f'fiber {f} missing/wrong 2nm wavelength grid')
 for f in FIBERS:
  for lam in lams:
   if any((f,lam,m) not in rows for m in ORDERS):raise RuntimeError(f'missing all-order row {(f,lam)}')
 return man,rowp,rows,order_masks,exceptions

def main():
 ap=argparse.ArgumentParser(description='Build a five-fiber adaptive refinement list from a complete checkpoint-bound all-order scan; no rays are traced.')
 ap.add_argument('--bound-prefix',type=Path,required=True,help='checkpoint-bound output directory')
 ap.add_argument('--output',type=Path,required=True,help='new output directory; must not exist')
 a=ap.parse_args(); bound=(ROOT/a.bound_prefix).resolve(); out=(ROOT/a.output).resolve()
 if out.exists():raise RuntimeError(f'refusing to overwrite output: {out}')
 man,rowp,rows,masks,exceptions=require_complete(bound)
 schedule=json.loads(SCHEDULE.read_text(encoding='utf-8')); prep=json.loads(PREP.read_text(encoding='utf-8'))
 # Order masks use the original 16 direction indices, unioned over all 37 source nodes.
 active={}
 for (f,lam,m),node_masks in masks.items():
  union=0
  for bits in node_masks:union|=bits
  if union:active.setdefault((f,lam),set()).add(m)
 # Frozen assigned-branch lookup from schedule segments. Keep all assignments in overlaps.
 segments=defaultdict(list)
 for x in schedule['branch_segment_minima']:
  segments[int(x['fiber'])].append((float(x['segment_nm'][0]),float(x['segment_nm'][1]),int(x['order'])))
 def assigned(f,lam):return sorted({m for lo,hi,m in segments[f] if lo-1e-9<=lam<=hi+1e-9})
 tasks={}
 def add(f,lam,orders,role,source):
  lam=round(float(lam),9)
  if not 200.<=lam<=600.:return
  for m in orders:
   if int(m) not in ORDERS:continue
   key=(int(f),lam,int(m)); rec=tasks.setdefault(key,{'fiber':int(f),'wavelength_nm':lam,'order':int(m),'source_area_rule':'v60 37-node full core','roles':[],'provenance':[]})
   if role not in rec['roles']:rec['roles'].append(role)
   rec['provenance'].append(source)
 def nearby_active(f,lam):
  lo=200.+2.*math.floor((lam-200.)/2.)
  hi=min(600.,lo+2.)
  lo=max(200.,lo)
  return active.get((f,lo),set())|active.get((f,hi),set())
 def expand(f,lam,seed,role,source):
  s=set(int(x) for x in seed); s |= {m+d for m in list(s) for d in (-1,1)}
  s |= nearby_active(f,lam)
  s |= {m+d for m in list(s) for d in (-1,1)}
  add(f,lam,s,role,source)
 # Required nominal calibration wavelengths and band endpoints for all fibers.
 for f in FIBERS:
  for lam in (200.,300.,400.,500.,600.):
   expand(f,lam,assigned(f,lam),'nominal_or_band_edge',{'source':'frozen_assignment','assigned_orders':assigned(f,lam),'nearby_allorder_active_orders':sorted(nearby_active(f,lam))})
 # Every coalesced handoff: direct left, midpoint, right; changing orders + neighbors + active orders around bracket.
 handoff_rows=[]
 for i,h in enumerate(schedule['coalesced_handoff_windows']):
  f=int(h['fiber']); left,right=map(float,h['bracket_nm']); mid=.5*(left+right); changing=set(map(int,h['orders_changing']))
  seed=changing|set(assigned(f,left))|set(assigned(f,right))
  for role,lam in (('handoff_left',left),('handoff_midpoint',mid),('handoff_right',right)):
   expand(f,lam,seed,role,{'source':'coalesced_handoff','window_index':i,'bracket_nm':[left,right],'orders_changing':sorted(changing),'assigned_orders_at_probe':assigned(f,lam),'nearby_allorder_active_orders':sorted(nearby_active(f,lam))})
  handoff_rows.append({'fiber':f,'bracket_nm':[left,right],'midpoint_nm':mid,'orders_changing':sorted(changing)})
 # Top centerline minima; recompute array margin from detector coordinates, never consume legacy margin_px.
 critical=[]
 for c in schedule['lowest_centerline_margins_px']:
  f=int(c['fiber']); lam0=float(c['wavelength_nm']); xy=c.get('detector_xy_mm') or c.get('scan_row',{}).get('detector_xy_mm')
  if xy is None:continue
  mm=HALF_MM-max(abs(float(xy[0])),abs(float(xy[1])))
  m=int(c['order']); critical.append({'fiber':f,'wavelength_nm':lam0,'order':m,'detector_xy_mm':list(map(float,xy)),'recomputed_margin_mm':mm,'recomputed_margin_px':mm/PITCH_MM})
  for delta in (-.125,-.0625,0.,.0625,.125):
   lam=lam0+delta; seed={m-1,m,m+1}|set(assigned(f,lam))
   expand(f,lam,seed,'corrected_centerline_low_margin',{'source':'frozen_schedule_xy','anchor_nm':lam0,'anchor_order':m,'delta_nm':delta,'recomputed_anchor_margin_px':mm/PITCH_MM,'nearby_allorder_active_orders':sorted(nearby_active(f,lam))})
 # All-order finite-grid state transitions: add 2nm cell midpoints where a core/direction mask or active-order set changes.
 transition_count=0
 for f in FIBERS:
  for lo in range(200,600,2):
   hi=lo+2; changed=set()
   for m in ORDERS:
    if masks[(f,float(lo),m)]!=masks[(f,float(hi),m)]:changed.add(m)
   a0=active.get((f,float(lo)),set());a1=active.get((f,float(hi)),set())
   changed |= a0^a1
   if changed:
    transition_count+=1; mid=lo+1
    seed=set(changed)|a0|a1|set(assigned(f,mid))
    expand(f,mid,seed,'allorder_core_na_state_transition',{'source':'checkpoint_bound_allorder_adjacent_2nm','interval_nm':[lo,hi],'changed_orders':sorted(changed),'active_left':sorted(a0),'active_right':sorted(a1)})
 ordered=sorted(tasks.values(),key=lambda x:(x['fiber'],x['wavelength_nm'],x['order']))
 unclassified=sum(exceptions.values())
 result={'identity':'v57 five-fiber adaptive full-core geometry selection from complete bound all-order scan; no ray tracing performed','task_id':'TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','inputs':{'bound_prefix_dir':str(bound.relative_to(ROOT)).replace('\\','/'),'bound_prefix_rows':man['bound_prefix_rows'],'bound_prefix_sha256':man['bound_prefix_sha256'],'bound_manifest_sha256':sha_file(bound/'bound_prefix_manifest.json'),'source_jsonl_sha256':sha_file(rowp),'schedule_sha256':sha_file(SCHEDULE),'prep_manifest_sha256':sha_file(PREP)},'validated_grid':{'fibers':5,'wavelengths_per_fiber':201,'orders_per_fiber_wavelength':75,'rows':len(rows),'core_nodes_per_row':37,'direction_samples_per_ray':16,'sampled_union_gap_pairs':man.get('sampled_gap_pairs')},'candidate_selection':{'selected_unique_fiber_lambda_order_tasks':len(ordered),'coalesced_handoffs':len(handoff_rows),'allorder_2nm_cells_with_mask_or_active_order_transition':transition_count,'corrected_schedule_margin_candidates':critical,'task_keys':ordered},'exception_audit':{'exception_direction_count':unclassified,'policy':'unclassified exceptions must be classified before treating a geometry state as accepted or rejected'},'required_execution':'Run selected tasks in separate resumable full37 child-grid plus independent holdout/rho=1 job; exact immutable input/output hashes required. This selector only creates keys; no propagation/geometry calls occur.', 'limitations':['Finite 2nm all-order scan and finite 16 direction rule; selection does not prove continuous wavelength/NA coverage.','Clear-aperture trace only; BODIES={} and order efficiency/throughput not modeled.','No diffraction, 9um extraction, calibration W90, or FWHM acceptance.','All orders at selected wavelengths include schedule-assigned and detected all-order active sets, with immediate neighbors; any-order geometry union is not physical reception.'], 'status':'PREPARED_FROM_COMPLETE_SCAN; finite-grid adaptive candidate list only; execution and scientific qualification pending'}
 out.mkdir(parents=True,exist_ok=False); dst=out/'selection_manifest.json'; dst.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({'output':str(dst.relative_to(ROOT)).replace('\\','/'),'sha256':sha_file(dst),'task_count':len(ordered),'handoffs':len(handoff_rows),'transition_cells':transition_count,'exceptions_unclassified':unclassified},ensure_ascii=False))
if __name__=='__main__':main()
