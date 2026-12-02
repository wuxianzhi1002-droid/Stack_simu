#!/usr/bin/env python3
"""Adaptive 0.25 nm full-core/NA ray refinement around fiber1 assigned-order coverage minima."""
import hashlib, importlib.util, json, math, sys, time
from collections import Counter
from pathlib import Path
ROOT=Path.cwd(); CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'; RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
RUNNER=CODE/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py'; SCHED=RES/'v57_fullband_lsf_candidate_schedule_20261103.json'; NODEFILE=RES/'../multifiber_echelle_zemax_20261101_v60/source_node_table.json'
OUT=RES/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_226p4375_229p5625nm_00625_v2'; OUT.mkdir(parents=True,exist_ok=True)
L0=226.4375; L1=229.5625; DL=0.0625; FIBER=1; NDIR=16; NNODE=37

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def main():
 spec=importlib.util.spec_from_file_location('pilot_v4_geometry',RUNNER); pilot=importlib.util.module_from_spec(spec); sys.modules[spec.name]=pilot; spec.loader.exec_module(pilot)
 w=pilot.w; det=w.SURF['Fixed_8192_detector']; dirs,_=w.angle_rule(2,8,pilot.PRIMARY_NA)
 if len(dirs)!=NDIR: raise RuntimeError(f'expected {NDIR} directions, got {len(dirs)}')
 sched=json.loads(SCHED.read_text(encoding='utf-8')); nodes=json.loads(NODEFILE.resolve().read_text(encoding='utf-8'))['nodes']; nodes=sorted((x for x in nodes if int(x['fiber'])==FIBER),key=lambda x:int(x['node']))
 if len(nodes)!=NNODE: raise RuntimeError(f'expected {NNODE} source nodes, got {len(nodes)}')
 weights={int(x['node']):float(x['area_weight']) for x in nodes}; wsum=sum(weights.values())
 if not math.isclose(wsum,1.,rel_tol=0,abs_tol=1e-10): raise RuntimeError(f'bad source weights sum {wsum}')
 lambdas=[round(L0+i*DL,8) for i in range(round((L1-L0)/DL)+1)]
 tasks=[]
 for lam in lambdas:
  matches=[x for x in sched['branch_segment_minima'] if int(x['fiber'])==FIBER and float(x['segment_nm'][0])-1e-9<=lam<=float(x['segment_nm'][1])+1e-9]
  orders=sorted({int(x['order']) for x in matches})
  if not orders: raise RuntimeError(f'no assigned order at {lam} nm')
  for m in orders: tasks.append((lam,m,[x['segment_nm'] for x in matches if int(x['order'])==m]))
 man={'identity':'adaptive f1 assigned-order 0.0625nm ray refinement around coarse-grid per-order coverage transitions','fiber':FIBER,'wavelength_nm':[L0,L1,DL],'orders_per_wavelength':{str(l):sorted({m for ll,m,_ in tasks if ll==l}) for l in lambdas},'task_count':len(tasks),'grid_rays_per_order':NNODE*NDIR,'input_sha256':{'runner':sha(RUNNER),'trace_code':sha(CODE/'wavefront_huygens_pilot.py'),'schedule':sha(SCHED),'source_node_table':sha(NODEFILE.resolve())}}
 manpath=OUT/'task_manifest.json'; b=json.dumps(man,indent=2,ensure_ascii=False)+'\n'
 if manpath.exists() and manpath.read_text(encoding='utf-8')!=b: raise RuntimeError('existing refinement manifest differs; preserve old run')
 if not manpath.exists(): manpath.write_text(b,encoding='utf-8')
 rows=OUT/'order_samples.jsonl'; cp=OUT/'checkpoint.json'; done=set()
 if rows.exists():
  with rows.open('r',encoding='utf-8') as f:
   for line in f:
    r=json.loads(line); done.add((float(r['wavelength_nm']),int(r['order'])))
 start=time.time();
 for ix,(lam,m,segments) in enumerate(tasks,1):
  if (lam,m) in done: continue
  counts=Counter(); minmargin=(math.inf,None); masks={}; node_rows=[]
  for src in nodes:
   origin=[float(src['field_x_mm']),float(src['field_y_mm']),0.]
   rays=[pilot.trace(origin,d,lam,m,det) for d in dirs]; mask=0
   for j,r in enumerate(rays):
    counts[r['state']]+=1
    if r['state']=='in_array': mask|=1<<j
    mm=r.get('array_edge_margin_mm')
    if mm is not None and math.isfinite(float(mm)) and float(mm)<minmargin[0]: minmargin=(float(mm),(int(src['node']),j,r['state'],float(r.get('array_edge_margin_px'))))
   masks[int(src['node'])]=mask
   node_rows.append({'node':int(src['node']),'area_weight':float(src['area_weight']),'accepted_mask_hex':format(mask,'04X'),'accepted_directions':mask.bit_count(),'ray_results':rays})
  coverage=sum(weights[n]*masks[n].bit_count() for n in weights)/(wsum*NDIR)
  rec={'fiber':FIBER,'wavelength_nm':lam,'order':m,'candidate_segments_nm':segments,'coverage_fraction':coverage,'minimum_array_margin_mm':None if not math.isfinite(minmargin[0]) else minmargin[0],'minimum_array_margin_location':minmargin[1],'ray_state_counts':dict(counts),'nodes':node_rows}
  with rows.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n');f.flush()
  done.add((lam,m)); tmp=cp.with_suffix('.tmp'); tmp.write_text(json.dumps({'metadata':man,'completed_tasks':len(done),'total_tasks':len(tasks),'current':[lam,m],'rows_sha256':sha(rows),'elapsed_s':time.time()-start},indent=2)+'\n',encoding='utf-8');tmp.replace(cp)
  if len(done)%10==0 or len(done)==len(tasks): print(json.dumps({'completed':len(done),'total':len(tasks),'current':[lam,m],'elapsed_s':round(time.time()-start,1)}),flush=True)
 records=[json.loads(x) for x in rows.read_text(encoding='utf-8').splitlines() if x]
 full={(x['wavelength_nm'],x['order']) for x in records}
 if full!={(l,m) for l,m,_ in tasks}: raise RuntimeError('not all scheduled adaptive tasks have output rows')
 bylam=[]
 for lam in lambdas:
  rr=[x for x in records if x['wavelength_nm']==lam]
  bylam.append({'wavelength_nm':lam,'orders':sorted(x['order'] for x in rr),'union_coverage_fraction':None,'minimum_individual_order_coverage_fraction':min(x['coverage_fraction'] for x in rr),'minimum_array_margin_mm':min((x['minimum_array_margin_mm'] for x in rr if x['minimum_array_margin_mm'] is not None),default=None),'per_order':[{k:x[k] for k in ['order','coverage_fraction','minimum_array_margin_mm','minimum_array_margin_location','ray_state_counts']} for x in rr]})
 summary={'metadata':man,'completed_tasks':len(records),'total_tasks':len(tasks),'coverage_by_wavelength':bylam,'overall_worst_individual_order':min(({'wavelength_nm':x['wavelength_nm'],**o} for x in bylam for o in x['per_order']),key=lambda x:x['coverage_fraction']),'ray_state_counts':dict(sum((Counter(x['ray_state_counts']) for x in records),Counter())),'rows_sha256':sha(rows),'status':'finite sampled geometry refinement only; no continuous-domain or resolution acceptance'}
 sp=OUT/'summary.json';sp.write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({'summary':str(sp.relative_to(ROOT)),'sha256':sha(sp),'completed_tasks':len(records),'total_tasks':len(tasks),'worst_order':summary['overall_worst_individual_order']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
