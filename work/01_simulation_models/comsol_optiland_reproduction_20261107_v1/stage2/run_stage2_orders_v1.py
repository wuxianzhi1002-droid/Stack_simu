from pathlib import Path
import json,sys,subprocess,time,re,hashlib,os
p=Path(__file__).resolve().parent;py=sys.executable;comsol=Path(r"D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64");state=p/'stage2_live_checkpoint_v1.json';task='TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01';orders=[44]+list(range(46,132));
def checkpoint(**kw):
 d={'task_id':task,'phase':2,'updated_epoch':time.time(),**kw};state.write_text(json.dumps(d,indent=2),encoding='utf8')
def success_blocks(m):
 out={}
 for f in sorted(p.glob(f'order_{m:03d}_v4_attempt*_stdout.log')):
  current=None;buffer=[]
  for line in f.open(encoding='utf8',errors='replace'):
   if line.startswith('CASE_BEGIN,'):
    bits=line.strip().split(',');current=int(bits[2]);buffer=[line]
   elif current is not None and line.startswith('RAY,'):buffer.append(line)
   elif current is not None and line.startswith('CASE_COMPLETE '):
    bits=line.split();case=int(bits[2]);
    if case==current:buffer.append(line);out.setdefault(case,(f.name,''.join(buffer)))
    current=None;buffer=[]
 return out
for m in orders:
 target=p/f'order_{m:03d}_checkpoint_v4p3.json'
 if target.exists():
  d=json.loads(target.read_text());cache=p/f'order_{m:03d}_native_v4p3.npz'
  if cache.exists() and hashlib.sha256(cache.read_bytes()).hexdigest()==d['cache_sha256']:
   print('SKIP_CHECKPOINT',m,flush=True);continue
 blocks=success_blocks(m);retry=0
 while len(blocks)<18:
  missing=[i for i in range(18) if i not in blocks];attempt=1
  while (p/f'Stage2Order{m:03d}A{attempt:02d}V4.java').exists() or (p/f'order_{m:03d}_v4_attempt{attempt:02d}_stdout.log').exists():attempt+=1
  checkpoint(status='running',current_order=m,case_indices=missing,attempt=attempt,completed_orders=[45]+[x for x in orders if x<m and (p/f'order_{x:03d}_checkpoint_v4p3.json').exists()]);print('ORDER_START',m,'attempt',attempt,'missing',missing,flush=True)
  cls=f'Stage2Order{m:03d}A{attempt:02d}V4';gen=[py,'generate_stage2_order_v4.py',str(m),','.join(map(str,missing)),str(attempt)];gr=subprocess.run(gen,cwd=p,capture_output=True,text=True);(p/f'order_{m:03d}_v4_attempt{attempt:02d}_generate.log').write_text(gr.stdout+gr.stderr,encoding='utf8');
  if gr.returncode:raise RuntimeError(f'generator failed {m} {attempt}')
  cp=[str(comsol/'comsolcompile.exe'),cls+'.java'];cr=subprocess.run(cp,cwd=p,capture_output=True);(p/f'order_{m:03d}_v4_attempt{attempt:02d}_compile_stdout.log').write_bytes(cr.stdout);(p/f'order_{m:03d}_v4_attempt{attempt:02d}_compile_stderr.log').write_bytes(cr.stderr)
  if cr.returncode:raise RuntimeError(f'compile failed {m} {attempt}')
  cmd=[str(comsol/'comsolbatch.exe'),'-np','4','-inputfile',cls+'.class','-batchlog',f'order_{m:03d}_v4_attempt{attempt:02d}_comsol.log','-batchlogout','-nosave'];start=time.time()
  with (p/f'order_{m:03d}_v4_attempt{attempt:02d}_stdout.log').open('xb') as o,(p/f'order_{m:03d}_v4_attempt{attempt:02d}_stderr.log').open('xb') as e:r=subprocess.run(cmd,cwd=p,stdout=o,stderr=e)
  (p/f'order_{m:03d}_v4_attempt{attempt:02d}_run.json').write_text(json.dumps({'argv':cmd,'exit_code':r.returncode,'elapsed_s':time.time()-start,'selected_cases':missing,'generator_argv':gen,'generator_exit_code':gr.returncode,'compile_argv':cp,'compile_exit_code':cr.returncode},indent=2));new=success_blocks(m);print('ORDER_ATTEMPT_END',m,'exit',r.returncode,'completed',len(new),flush=True)
  if len(new)<=len(blocks):retry+=1
  else:retry=0
  blocks=new
  if retry>=2:checkpoint(status='needs_diagnosis',current_order=m,completed_cases=sorted(blocks),reason='two attempts produced no new successful case');raise RuntimeError('no progress; preserved logs')
 assembled=p/f'order_{m:03d}_v4_stdout.log'
 if not assembled.exists():
  with assembled.open('x',encoding='utf8',newline='') as h:
   for i in range(18):h.write(blocks[i][1])
   h.write(f'ORDER_COMPLETE {m}\n')
  (p/f'order_{m:03d}_assembly_v1.json').write_text(json.dumps({'order':m,'case_to_attempt_log':{str(i):blocks[i][0] for i in range(18)}},indent=2))
 proc=subprocess.run([py,'process_stage2_order_v3.py',str(m),'v4','v4p3'],cwd=p,capture_output=True,text=True);(p/f'order_{m:03d}_processing_v4p3.log').write_text(proc.stdout+proc.stderr,encoding='utf8')
 if proc.returncode:checkpoint(status='needs_diagnosis',current_order=m,reason='processing failed');raise RuntimeError(f'processing failed {m}')
 d=json.loads(target.read_text());good=d['science_valid']==18*4704 and d['calibration_valid']==18*480 and d['anchor_valid_mask_match'] and d['anchor_max_error_mm']<=.00135 and d['holdout_eligible_rays']==4704 and d['holdout_max_error_mm']<=.000675 and d['science_path_unverified']==0
 if not good:checkpoint(status='needs_diagnosis',current_order=m,reason='scientific gate failed',metrics=d);raise RuntimeError(f'gate failed {m}')
 checkpoint(status='order_complete',last_completed_order=m,completed_orders=[45]+[x for x in orders if (p/f'order_{x:03d}_checkpoint_v4p3.json').exists()]);print('ORDER_COMPLETE',m,'max',d['anchor_max_error_mm'],'holdout',d['holdout_max_error_mm'],flush=True)
checkpoint(status='base_orders_complete',completed_orders=[45]+orders);print('ALL_ORDERS_COMPLETE',flush=True)
