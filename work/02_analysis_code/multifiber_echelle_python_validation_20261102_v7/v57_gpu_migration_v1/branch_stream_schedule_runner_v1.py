from __future__ import annotations
"""Serial per-fiber/order calibration and holdout runner with bounded map scratch.

Requires a response JSONL whose rows bind each schedule key to a frozen branch
PCHIP response context JSON. It calls the versioned full-core producer one row
at a time; calibration maps are retained only for the current branch until
W_branch=max(W90_i) is applied, then each scratch map is removed individually.
"""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT=Path.cwd()
CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1'
PRODUCER=CODE/'branch_stream_fullcore_response_producer_v1.py'
CONSUMER=CODE/'branch_stream_fixed_extraction_v1.py'

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def canonical(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8')).hexdigest().upper()
def write_json(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_name(path.name+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');os.replace(tmp,path)
def rowkey(r):return (int(r['fiber']),int(r['order']),float(r['wavelength_nm']),str(r['role']),r.get('handoff_id'))
def keyhash(r):return canonical({'fiber':int(r['fiber']),'order':int(r['order']),'wavelength_nm':float(r['wavelength_nm']),'role':str(r['role']),'handoff_id':r.get('handoff_id')})
def load_jsonl(p):return [json.loads(line) for line in p.read_text(encoding='utf-8').splitlines() if line.strip()]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--operator-manifest',type=Path,required=True);ap.add_argument('--response-manifest',type=Path,required=True);ap.add_argument('--output-dir',type=Path,required=True);ap.add_argument('--backend',choices=['cpu','gpu'],required=True);ap.add_argument('--nr',type=int,required=True);ap.add_argument('--nphi',type=int,required=True);ap.add_argument('--patch',type=int,required=True);ap.add_argument('--nsub',type=int,required=True);ap.add_argument('--min-free-bytes',type=int,default=2_000_000_000);ap.add_argument('--resume',action='store_true');a=ap.parse_args()
 op_path=a.operator_manifest.resolve();rm_path=a.response_manifest.resolve();out=a.output_dir.resolve();out.mkdir(parents=True,exist_ok=True)
 op=json.loads(op_path.read_text(encoding='utf-8')); rows=load_jsonl(rm_path); oph=sha(op_path);rmh=sha(rm_path);prodh=sha(PRODUCER);conh=sha(CONSUMER)
 bind={'operator_manifest_sha256':oph,'response_manifest_sha256':rmh,'producer_sha256':prodh,'consumer_sha256':conh,'backend':a.backend,'nr':a.nr,'nphi':a.nphi,'patch':a.patch,'nsub':a.nsub}
 state_path=out/'schedule_checkpoint.json'; state={'binding':bind,'branch_state':{},'response_records':{}}
 if a.resume and state_path.exists():
  old=json.loads(state_path.read_text(encoding='utf-8'))
  if old.get('binding')!=bind:raise SystemExit('SCHEDULE_CHECKPOINT_HASH_BINDING_MISMATCH; preserve existing checkpoint')
  state=old
 expected_cal={rowkey(r) for r in op['calibration_rows']};expected_hold={rowkey(r) for r in op['holdout_rows']}
 grouped=defaultdict(list);seen=set()
 for r in rows:
  k=rowkey(r)
  if k in seen:raise SystemExit(f'duplicate response key {k}')
  seen.add(k); expected=expected_hold if str(r['role']).endswith('holdout') else expected_cal
  if k not in expected:raise SystemExit(f'response key not authorized by operator manifest: {k}')
  ctx=Path(r.get('context_path','')).resolve()
  if not ctx.is_file():raise SystemExit(f'branch PCHIP context missing: {ctx}')
  if r.get('context_sha256') and sha(ctx)!=r['context_sha256'].upper():raise SystemExit(f'context hash mismatch: {ctx}')
  c=json.loads(ctx.read_text(encoding='utf-8'))
  if int(c['fiber'])!=k[0] or int(c['order'])!=k[1] or float(c['wavelength_nm'])!=k[2] or c.get('handoff_id')!=k[4] or c.get('centerline_status')!='branch_pchip_calibration' or c.get('operator_manifest_sha256','').upper()!=oph:raise SystemExit(f'context identity/operator binding mismatch: {ctx}')
  if 'branch_dispersion_map' not in c:raise SystemExit(f'frozen branch dispersion map absent: {ctx}')
  r['_context_path']=str(ctx);r['_context_sha']=sha(ctx);r['_key']=keyhash(r);grouped[(k[0],k[1])].append(r)
 if seen != expected_cal|expected_hold:
  raise SystemExit(f'incomplete response manifest: missing={len((expected_cal|expected_hold)-seen)} extra={len(seen-(expected_cal|expected_hold))}')
 if sha(PRODUCER)!=prodh or sha(CONSUMER)!=conh:raise SystemExit('source code changed during run')
 sys.path.insert(0,str(CODE));import branch_stream_fixed_extraction_v1 as consumer
 for branch,recs in sorted(grouped.items()):
  cal=sorted((r for r in recs if not str(r['role']).endswith('holdout')),key=lambda r:float(r['wavelength_nm']))
  hold=sorted((r for r in recs if str(r['role']).endswith('holdout')),key=lambda r:float(r['wavelength_nm']))
  expected_count=next((int(b['expected_calibration_rows']) for b in op['branches'] if (int(b['fiber']),int(b['order']))==branch),None)
  if expected_count!=len(cal):raise SystemExit(f'branch {branch} calibration key count mismatch: {len(cal)} vs {expected_count}')
  bdir=out/f'f{branch[0]}_m{branch[1]}'; bstate=state['branch_state'].get(f'{branch[0]}:{branch[1]}',{})
  # Stage A: calibrate each W90_i; retain no more than this branch's 2D response maps.
  for r in cal:
   free=shutil.disk_usage(out).free
   if free<a.min_free_bytes:raise SystemExit(f'disk safety gate: free {free} < {a.min_free_bytes}')
   rowdir=bdir/'calibration_maps'/r['_key']; result=rowdir/'response.json'
   if result.exists():
    d=json.loads(result.read_text(encoding='utf-8'))
    fixed_json=bdir/'calibration_profiles'/(r['_key']+'.json');fixed_npz=bdir/'calibration_profiles'/(r['_key']+'.npz');scratch=rowdir/'response_map_scratch.npz'
    if d.get('operator_context_sha256')!=r['_context_sha'] or d.get('run_id',{}).get('keep_response_map') is not True:raise SystemExit(f'calibration response binding invalid: {result}')
    if scratch.exists():
     if d.get('response_map_scratch_sha256')!=sha(scratch):raise SystemExit(f'calibration map hash mismatch: {scratch}')
    elif not (fixed_json.exists() and fixed_npz.exists()):
     raise SystemExit(f'calibration map absent before fixed-profile checkpoint: {scratch}')
    else:
     cached=json.loads(fixed_json.read_text(encoding='utf-8'))
     if cached.get('profile_npz_sha256')!=sha(fixed_npz):raise SystemExit(f'fixed calibration profile hash mismatch: {fixed_npz}')
   else:
    env=os.environ.copy();env['V57_STREAM_OUT_DIR']=str(rowdir);env['V57_OPERATOR_CONTEXT_JSON']=r['_context_path'];env['V57_RESPONSE_ROLE']=r['role'];env['V57_KEEP_RESPONSE_MAP']='1';env.pop('V57_FIXED_WIDTH_UM',None)
    cmd=[sys.executable,str(PRODUCER),str(a.nr),str(a.nphi),str(a.patch),str(a.nsub),a.backend,'all',str(float(r['wavelength_nm'])),str(int(r['order'])),str(int(r['fiber']))]
    rowdir.mkdir(parents=True,exist_ok=True)
    with (rowdir/'runner.log').open('ab') as log:
     subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    d=json.loads(result.read_text(encoding='utf-8'))
    if d.get('response_map_scratch_sha256')!=sha(rowdir/'response_map_scratch.npz'):raise SystemExit('fresh calibration scratch hash mismatch')
   state['response_records'][r['_key']]={'stage':'calibration_w90_done','response_sha256':sha(result),'context_sha256':r['_context_sha'],'W90_i_um':float(d['W90_i_um']),'map_sha256':d['response_map_scratch_sha256']};write_json(state_path,state)
  wbranch=max(float(json.loads((bdir/'calibration_maps'/r['_key']/'response.json').read_text(encoding='utf-8'))['W90_i_um']) for r in cal)
  bstate['W_branch_um']=wbranch;bstate['calibration_count']=len(cal);bstate['stage']='branch_width_frozen_candidate';state['branch_state'][f'{branch[0]}:{branch[1]}']=bstate;write_json(state_path,state)
  # Stage B: apply frozen branch width to calibration responses and discard each bounded scratch map.
  for r in cal:
   rowdir=bdir/'calibration_maps'/r['_key']; d=json.loads((rowdir/'response.json').read_text(encoding='utf-8')); scratch=rowdir/'response_map_scratch.npz'
   profdir=bdir/'calibration_profiles'; npz=profdir/(r['_key']+'.npz'); recjson=profdir/(r['_key']+'.json')
   if not scratch.exists():
    if not (npz.exists() and recjson.exists()):raise SystemExit(f'scratch map missing before fixed profile: {scratch}')
    cached=json.loads(recjson.read_text(encoding='utf-8'))
    if cached.get('profile_npz_sha256')!=sha(npz) or cached.get('W_branch_um')!=wbranch:raise SystemExit(f'fixed calibration output hash or width mismatch: {npz}')
    continue
   if sha(scratch)!=d['response_map_scratch_sha256']:raise SystemExit(f'scratch map changed before extraction: {scratch}')
   with np.load(scratch,allow_pickle=False) as z: img=np.asarray(z['weighted_fullcore_pixel_map'],dtype=np.float64)
   rec={'fiber':branch[0],'order':branch[1],'wavelength_nm':float(r['wavelength_nm']),'role':r['role'],'handoff_id':r.get('handoff_id')}
   item=consumer.reduce_pixel_map(img,d['metadata'],rec,result_path=(rowdir/'response.json'),result_hash=sha(rowdir/'response.json'),node_hashes=d['node_hashes'])
   profile=consumer.profile_reduce(item,wbranch); profdir.mkdir(parents=True,exist_ok=True); tmp=npz.with_name(npz.name+'.tmp.npz')
   with tmp.open('wb') as f:np.savez_compressed(f,bins_um=profile['bins_um'],profile_power=profile['profile_power'])
   os.replace(tmp,npz)
   recsum={'key':r['_key'],'fiber':branch[0],'order':branch[1],'wavelength_nm':float(r['wavelength_nm']),'role':r['role'],'W90_i_um':item['W90_um'],'W_branch_um':wbranch,'EE90_at_W90':item['EE90'],'captured_fraction_at_Wbranch':profile['captured_fraction'],'roi_edge_perimeter_fraction':item['edge_perimeter_fraction'],'profile_fwhm':profile['fwhm'],'node_hash_set_sha256':d['node_hash_set_sha256'],'response_sha256':sha(rowdir/'response.json'),'context_sha256':r['_context_sha'],'profile_npz':str(npz.relative_to(out)),'profile_npz_sha256':sha(npz),'operator_manifest_sha256':oph,'not_acceptance':True}
   write_json(recjson,recsum);state['response_records'].setdefault(r['_key'],{}).update({'stage':'calibration_fixed_profile_done','fixed_summary_sha256':sha(recjson),'fixed_profile_sha256':sha(npz)});write_json(state_path,state)
   # The scratch map is produced solely for this active branch and is removed only after its compact profile/hash is durable.
   if scratch.parent.resolve()==rowdir.resolve() and scratch.name=='response_map_scratch.npz':scratch.unlink()
  # Stage C: holdouts are propagated once with the frozen calibration W; no holdout can tune W.
  for r in hold:
   free=shutil.disk_usage(out).free
   if free<a.min_free_bytes:raise SystemExit(f'disk safety gate: free {free} < {a.min_free_bytes}')
   rowdir=bdir/'holdout'/r['_key'];result=rowdir/'response.json'
   if not result.exists():
    env=os.environ.copy();env['V57_STREAM_OUT_DIR']=str(rowdir);env['V57_OPERATOR_CONTEXT_JSON']=r['_context_path'];env['V57_RESPONSE_ROLE']=r['role'];env['V57_FIXED_WIDTH_UM']=str(wbranch);env['V57_KEEP_RESPONSE_MAP']='0'
    cmd=[sys.executable,str(PRODUCER),str(a.nr),str(a.nphi),str(a.patch),str(a.nsub),a.backend,'all',str(float(r['wavelength_nm'])),str(int(r['order'])),str(int(r['fiber']))]
    rowdir.mkdir(parents=True,exist_ok=True)
    with (rowdir/'runner.log').open('ab') as log:subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
   d=json.loads(result.read_text(encoding='utf-8'))
   profnpz=rowdir/'profile.npz'
   if d.get('operator_context_sha256')!=r['_context_sha'] or float(d.get('fixed_width_um',-1))!=wbranch or d.get('response_map_scratch') is not None or int(d.get('node_count',0))!=37 or d.get('profile_npz_sha256')!=sha(profnpz):raise SystemExit(f'holdout did not use frozen branch width or compact outputs failed hash check: {result}')
   cached=state['response_records'].get(r['_key'],{})
   if cached.get('response_sha256') and cached['response_sha256']!=sha(result):raise SystemExit(f'holdout response changed since checkpoint: {result}')
   state['response_records'][r['_key']]={'stage':'holdout_fixed_profile_done','response_sha256':sha(result),'context_sha256':r['_context_sha'],'W_branch_um':wbranch,'profile_npz_sha256':d['profile_npz_sha256']};write_json(state_path,state)
  bstate['stage']='branch_complete_profiles_not_acceptance';bstate['holdout_count']=len(hold);state['branch_state'][f'{branch[0]}:{branch[1]}']=bstate;write_json(state_path,state)
 max_cal=max(len([r for r in group if not str(r['role']).endswith('holdout')]) for group in grouped.values())
 map_bytes=a.patch*a.patch*8; bounded_scratch_upper=(max_cal+2)*map_bytes
 compact_output_upper=len(rows)*(max(256,a.patch*8)+16000)
 print(json.dumps({'status':'SCHEDULE_STREAM_COMPLETE_NOT_ACCEPTANCE','branches':len(grouped),'responses':len(rows),'output_dir':str(out),'checkpoint':str(state_path),'operator_manifest_sha256':oph,'producer_sha256':prodh,'consumer_sha256':conh,'storage_estimate':{'max_calibration_rows_per_branch':max_cal,'one_float64_map_bytes':map_bytes,'bounded_scratch_upper_bytes_including_active_accumulator_and_new_map':bounded_scratch_upper,'compact_outputs_upper_bytes_estimate':compact_output_upper,'disk_free_before_completion_bytes':shutil.disk_usage(out).free}},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
