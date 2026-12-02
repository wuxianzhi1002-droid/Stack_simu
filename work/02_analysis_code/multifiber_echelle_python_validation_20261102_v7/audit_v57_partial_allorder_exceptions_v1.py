from __future__ import annotations
import argparse,collections,datetime,hashlib,json,os,sys,time
from pathlib import Path
import numpy as np
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE));import wavefront_huygens_pilot as w
RUN=RES/'v57_allorder_fullcore_primaryNA_2nm_v1';ROWS=RUN/'order_samples.jsonl';CP=RUN/'checkpoint.json';NODEFILE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
OUT=RES/'v57_allorder_exception_partial_classification_v1';PRIMARY_NA=.00625

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def sha_bytes(b):return hashlib.sha256(b).hexdigest().upper()
def snapshot():
 OUT.mkdir(parents=True,exist_ok=True);manifest=OUT/'exception_snapshot.json'
 if manifest.exists():return json.loads(manifest.read_text(encoding='utf-8'))
 cp_before=json.loads(CP.read_text(encoding='utf-8'));size_before=ROWS.stat().st_size;raw=hashlib.sha256();groups=[];seen=set();duplicates=0;malformed=0;rows=0;partial=False
 with ROWS.open('rb') as fh:
  for line in fh:
   raw.update(line)
   if not line.endswith(b'\n'):
    partial=True;continue
   rows+=1
   try:r=json.loads(line)
   except Exception:malformed+=1;continue
   try:key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
   except Exception:malformed+=1;continue
   if key in seen:duplicates+=1
   seen.add(key);nexc=sum(int(n.get('first_loss_counts',{}).get('exception',0)) for n in r.get('nodes',[]))
   if nexc:groups.append({'fiber':key[0],'wavelength_nm':key[1],'order':key[2],'legacy_exception_rays':nexc,'candidate_schedule_order':bool(r.get('candidate_schedule_order',False))})
 size_after=ROWS.stat().st_size;cp_after=json.loads(CP.read_text(encoding='utf-8'))
 if duplicates or malformed:raise RuntimeError(f'partial source integrity check failed: duplicates={duplicates}, malformed={malformed}')
 data={'identity':'frozen-prefix partial all-order exception re-trace; diagnostic only, not the final complete-scan audit','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_rows':str(ROWS.relative_to(ROOT)),'source_jsonl_prefix_sha256':raw.hexdigest().upper(),'source_row_count':rows,'source_unique_key_count':len(seen),'duplicate_keys':duplicates,'malformed_lines':malformed,'trailing_partial_line':partial,'source_size_before':size_before,'source_size_after':size_after,'source_snapshot_stable':size_before==size_after and cp_before==cp_after and not partial,'source_checkpoint_before':cp_before,'source_checkpoint_after':cp_after,'node_table_sha256':sha(NODEFILE),'trace_code_sha256':sha(CODE/'wavefront_huygens_pilot.py'),'primary_na':PRIMARY_NA,'exception_groups':groups,'exception_group_count':len(groups),'direction_rays_per_group':37*16}
 tmp=manifest.with_suffix('.json.tmp');tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8');os.replace(tmp,manifest)
 return data
def classify_error(e):
 if isinstance(e,ValueError) and 'nonpropagating grating order' in str(e).lower():return 'nonpropagating_order'
 return 'unclassified_exception'
def classify_one(spec,byf,dirs):
 f=int(spec['fiber']);lam=float(spec['wavelength_nm']);m=int(spec['order']);classes=collections.Counter();states=collections.Counter();examples=[];count=0
 for src in byf[f]:
  origin=np.array([float(src['field_x_mm']),float(src['field_y_mm']),0.])
  for j,d in enumerate(dirs):
   count+=1
   try:q=w.trace_path(origin,d,lam/1000.,m)
   except Exception as e:
    kind=classify_error(e);classes[kind]+=1
    if len(examples)<6:examples.append({'node':int(src['node']),'direction_index':j,'exception_type':type(e).__name__,'exception_message':str(e)})
   else:states[str(q.get('status'))]+=1
 total=37*len(dirs)
 if classes.get('nonpropagating_order',0)==total and not states:status='nonpropagating_order'
 elif classes and not states:status='unclassified_or_mixed_exception'
 elif states and not classes:status='legacy_exception_not_reproduced'
 else:status='mixed_exception_and_returned_states'
 return {'fiber':f,'wavelength_nm':lam,'order':m,'retrace_rays':count,'legacy_exception_rays':int(spec['legacy_exception_rays']),'exception_classes':dict(classes),'returned_trace_states':dict(states),'representative_exceptions':examples,'classification':status}
def main():
 pa=argparse.ArgumentParser();pa.add_argument('--snapshot-only',action='store_true');args=pa.parse_args()
 meta=snapshot();manifest=OUT/'exception_snapshot.json';mhash=sha(manifest)
 if args.snapshot_only:
  print(json.dumps({'snapshot':str(manifest.relative_to(ROOT)),'snapshot_sha256':mhash,'groups':meta['exception_group_count'],'rows':meta['source_row_count'],'stable':meta['source_snapshot_stable']},indent=2));return
 nodes=json.loads(NODEFILE.read_text(encoding='utf-8'))['nodes'];byf={f:sorted([x for x in nodes if int(x['fiber'])==f],key=lambda q:int(q['node'])) for f in range(1,6)}
 dirs,_=w.angle_rule(2,8,PRIMARY_NA);assert len(dirs)==16
 outrows=OUT/'classified_groups.jsonl';checkpoint=OUT/'checkpoint.json';done=set()
 runmeta={'identity':meta['identity'],'snapshot_sha256':mhash,'node_table_sha256':meta['node_table_sha256'],'trace_code_sha256':meta['trace_code_sha256'],'runner_sha256':sha(__file__),'group_count':meta['exception_group_count']}
 if checkpoint.exists():
  old=json.loads(checkpoint.read_text(encoding='utf-8'))
  if old.get('metadata')!=runmeta:raise RuntimeError('partial classifier checkpoint/input mismatch')
 if outrows.exists():
  with outrows.open('r',encoding='utf-8') as fh:
   for line in fh:
    r=json.loads(line);done.add((int(r['fiber']),float(r['wavelength_nm']),int(r['order'])))
 start=time.time()
 for spec in meta['exception_groups']:
  key=(int(spec['fiber']),float(spec['wavelength_nm']),int(spec['order']))
  if key in done:continue
  r=classify_one(spec,byf,dirs)
  with outrows.open('a',encoding='utf-8') as fh:fh.write(json.dumps(r,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n');fh.flush()
  done.add(key)
  if len(done)%10==0 or len(done)==meta['exception_group_count']:
   cp={'metadata':runmeta,'stage':'running','completed_groups':len(done),'total_groups':meta['exception_group_count'],'current_key':key,'elapsed_s':time.time()-start,'output_sha256':sha(outrows)}
   tmp=checkpoint.with_suffix('.json.tmp');tmp.write_text(json.dumps(cp,indent=2)+'\n',encoding='utf-8');os.replace(tmp,checkpoint)
   print(json.dumps({'completed_groups':len(done),'total_groups':meta['exception_group_count'],'current_key':key,'elapsed_s':round(time.time()-start,1)}),flush=True)
 counts=collections.Counter();unresolved=[]
 with outrows.open('r',encoding='utf-8') as fh:
  for line in fh:
   r=json.loads(line);counts[r['classification']]+=1
   if r['classification']!='nonpropagating_order':unresolved.append({'fiber':r['fiber'],'wavelength_nm':r['wavelength_nm'],'order':r['order'],'classification':r['classification'],'exceptions':r['exception_classes'],'states':r['returned_trace_states']})
 summary={'metadata':runmeta,'partial_source_snapshot_stable':meta['source_snapshot_stable'],'source_rows':meta['source_row_count'],'source_exception_group_count':meta['exception_group_count'],'classified_groups':len(done),'classifications':dict(counts),'unresolved_or_mixed_groups':unresolved,'retrace_rays':len(done)*37*16,'output_sha256':sha(outrows),'status':'partial diagnostic only; run final gated full-scan classifier after 2nm scan completion'}
 sp=OUT/'summary.json';sp.write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 cp={'metadata':runmeta,'stage':'complete','completed_groups':len(done),'total_groups':meta['exception_group_count'],'output_sha256':sha(outrows),'summary_sha256':sha(sp),'elapsed_s':time.time()-start}
 tmp=checkpoint.with_suffix('.json.tmp');tmp.write_text(json.dumps(cp,indent=2)+'\n',encoding='utf-8');os.replace(tmp,checkpoint)
 print(json.dumps({'summary':str(sp.relative_to(ROOT)),'classifications':dict(counts),'unresolved':len(unresolved),'sha256':sha(sp)},indent=2))
if __name__=='__main__':main()
