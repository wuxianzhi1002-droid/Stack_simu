from __future__ import annotations
import argparse,hashlib,json,os,sys,time
from pathlib import Path
import numpy as np
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE));import wavefront_huygens_pilot as w
RUN=RES/'v57_allorder_fullcore_primaryNA_2nm_v1';ROWS=RUN/'order_samples.jsonl';CP=RUN/'checkpoint.json';SUM=RUN/'summary.json'
NODEFILE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
OUT=RES/'v57_allorder_exception_classification_v1';PRIMARY_NA=.00625

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def inspect_rows():
 totals={'rows':0,'exceptions_groups':0,'exception_rays_reported':0,'full_592_exception_groups':0,'partial_exception_groups':0,'malformed_or_duplicate_keys':0}
 groups=[]; seen=set()
 with ROWS.open('r',encoding='utf-8') as f:
  for line in f:
   r=json.loads(line);totals['rows']+=1;key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
   if key in seen:totals['malformed_or_duplicate_keys']+=1
   seen.add(key);nexc=sum(int(n.get('first_loss_counts',{}).get('exception',0)) for n in r.get('nodes',[]))
   if nexc:
    totals['exceptions_groups']+=1;totals['exception_rays_reported']+=nexc
    if nexc==37*16:totals['full_592_exception_groups']+=1
    else:totals['partial_exception_groups']+=1
    groups.append({'fiber':key[0],'wavelength_nm':key[1],'order':key[2],'legacy_exception_rays':nexc,'legacy_group_ray_count':37*16,'candidate_schedule_order':r.get('candidate_schedule_order',False)})
 return totals,groups

def classify_error(e):
 msg=str(e)
 if isinstance(e,ValueError) and 'nonpropagating grating order' in msg:return 'nonpropagating_order'
 return 'unclassified_exception'
def classify_one_group(spec,byf,dirs):
 f=int(spec['fiber']);lam=float(spec['wavelength_nm']);m=int(spec['order']);counts={};states={};examples=[];n=0
 for src in byf[f]:
  origin=np.array([float(src['field_x_mm']),float(src['field_y_mm']),0.])
  for j,d in enumerate(dirs):
   n+=1
   try:q=w.trace_path(origin,d,lam/1000.,m)
   except Exception as e:
    c=classify_error(e);counts[c]=counts.get(c,0)+1;states['exception']=states.get('exception',0)+1
    if len(examples)<8:examples.append({'node':int(src['node']),'direction_index':j,'exception_type':type(e).__name__,'exception_message':str(e)})
   else:
    state=str(q.get('status'));states[state]=states.get(state,0)+1
 return {'fiber':f,'wavelength_nm':lam,'order':m,'retrace_ray_count':n,'exception_classes':counts,'returned_trace_states':states,'representative_exceptions':examples,
         'legacy_exception_rays':int(spec['legacy_exception_rays']),'candidate_schedule_order':bool(spec['candidate_schedule_order']),
         'classification':'nonpropagating_order' if counts.get('nonpropagating_order',0)==n else ('unclassified_or_mixed' if counts or states.get('exception') else 'legacy_exception_not_reproduced')}

def main():
 pa=argparse.ArgumentParser();pa.add_argument('--preflight',action='store_true');pa.add_argument('--classify',action='store_true');args=pa.parse_args()
 if args.preflight and args.classify:pa.error('choose one mode')
 totals,groups=inspect_rows()
 if args.classify and (totals['rows']!=75375 or totals['malformed_or_duplicate_keys']!=0):
  raise RuntimeError(f"Complete unique JSONL required; rows={totals['rows']}, duplicate/malformed={totals['malformed_or_duplicate_keys']}")
 if args.preflight or not args.classify:
  print(json.dumps({'mode':'preflight_no_retrace','rows_seen':totals['rows'],**{k:v for k,v in totals.items() if k!='rows'},'first_exception_groups':groups[:10],
                    'scan_complete':False if not SUM.exists() else json.loads(SUM.read_text(encoding='utf-8')).get('order_sample_count')==75375},indent=2))
  return
 cp=json.loads(CP.read_text(encoding='utf-8'));summary=json.loads(SUM.read_text(encoding='utf-8'))
 if cp.get('stage')!='complete' or cp.get('completed_order_samples')!=75375 or summary.get('order_sample_count')!=75375 or sha(ROWS)!=cp.get('order_samples_sha256') or sha(ROWS)!=summary.get('order_samples_sha256'):
  raise RuntimeError('Require complete, hash-consistent all-order scan before classifying exceptions')
 nodes=json.loads(NODEFILE.read_text(encoding='utf-8'))['nodes'];byf={f:sorted([x for x in nodes if int(x['fiber'])==f],key=lambda x:int(x['node'])) for f in range(1,6)}
 dirs,_=w.angle_rule(2,8,PRIMARY_NA);assert len(dirs)==16
 OUT.mkdir(parents=True,exist_ok=True);outrows=OUT/'exception_groups.jsonl';checkpoint=OUT/'checkpoint.json';meta={'identity':'v57 all-order exception re-trace/classification; nonpropagating orders are not detector clipping','rows_sha256':sha(ROWS),'checkpoint_sha256':sha(CP),'summary_sha256':sha(SUM),'node_table_sha256':sha(NODEFILE),'trace_code_sha256':sha(CODE/'wavefront_huygens_pilot.py'),'exceptions_group_count':len(groups)}
 done=set()
 if outrows.exists():
  with outrows.open('r',encoding='utf-8') as f:
   for line in f:
    q=json.loads(line);done.add((q['fiber'],q['wavelength_nm'],q['order']))
 start=time.time()
 for idx,spec in enumerate(groups,1):
  key=(spec['fiber'],spec['wavelength_nm'],spec['order'])
  if key in done:continue
  row=classify_one_group(spec,byf,dirs)
  with outrows.open('a',encoding='utf-8') as f:f.write(json.dumps(row,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n');f.flush()
  done.add(key)
  if len(done)%10==0 or len(done)==len(groups):
   tmp=checkpoint.with_suffix('.json.tmp');tmp.write_text(json.dumps({'metadata':meta,'stage':'running','completed_groups':len(done),'total_groups':len(groups),'current_key':key,'elapsed_s':time.time()-start,'output_sha256':sha(outrows)},indent=2)+'\n',encoding='utf-8');os.replace(tmp,checkpoint)
   print(json.dumps({'completed_groups':len(done),'total_groups':len(groups),'current_key':key,'elapsed_s':round(time.time()-start,1)}),flush=True)
 classified={};unresolved=[];nonprop=0;reproduced=0
 with outrows.open('r',encoding='utf-8') as f:
  for line in f:
   r=json.loads(line);c=r['classification'];classified[c]=classified.get(c,0)+1
   if c=='nonpropagating_order':nonprop+=1
   else:unresolved.append({'fiber':r['fiber'],'wavelength_nm':r['wavelength_nm'],'order':r['order'],'classification':c,'states':r['returned_trace_states'],'exceptions':r['exception_classes']})
   reproduced+=sum(r['exception_classes'].values())
 result={'metadata':meta,'legacy_exception_group_count':len(groups),'legacy_exception_ray_count':totals['exception_rays_reported'],'retrace_groups_complete':len(done)==len(groups),'retrace_ray_count':len(groups)*37*16,
         'reproduced_exception_rays':reproduced,'group_classification_counts':classified,'all_direction_nonpropagating_order_groups':nonprop,
         'unresolved_or_mixed_groups':unresolved,'output_jsonl_sha256':sha(outrows),'status':'classification only; nonpropagating order is unavailable by grating equation; unresolved/mixed remains not judged'}
 sp=OUT/'summary.json';sp.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 tmp=checkpoint.with_suffix('.json.tmp');tmp.write_text(json.dumps({'metadata':meta,'stage':'complete','completed_groups':len(done),'total_groups':len(groups),'output_sha256':sha(outrows),'summary_sha256':sha(sp),'elapsed_s':time.time()-start},indent=2)+'\n',encoding='utf-8');os.replace(tmp,checkpoint)
 print(json.dumps({'summary':str(sp.relative_to(ROOT)),'sha256':sha(sp),'nonpropagating_groups':nonprop,'unresolved_groups':len(unresolved)},indent=2))
if __name__=='__main__':main()
