from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, time
from pathlib import Path

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def cases_from_plan(path):
    d=json.loads(Path(path).read_text(encoding='utf-8'));pts=d['nominal_calibration_points'];cases=[]
    for row in pts:
        if int(row['fiber'])==5:
            for m in row['active_segment_orders']: cases.append((5,float(row['wavelength_nm']),int(m)))
    for f in range(1,5):
        row=next((x for x in pts if int(x['fiber'])==f and float(x['wavelength_nm'])==400.0),None)
        if row is None or 56 not in row['active_segment_orders']: raise ValueError(f'missing planned nominal f{f}/400nm/m56 row')
        cases.append((f,400.0,56))
    key=(5,400.0,56);cases.sort(key=lambda z:(0 if z==key else 1,z[1],z[2],z[0]))
    if len(cases)!=13 or len(set(cases))!=13: raise ValueError(f'expected 13 unique scout rows; got {len(cases)}')
    return cases,d

def key(item): return (int(item['fiber']),float(item['wavelength_nm']),int(item['order']))
def main():
    ap=argparse.ArgumentParser(description='Resume isolated 13-row nominal GPU scout from verified v1 row records; v2 chief-ray calibration filters invalid samples.')
    ap.add_argument('--project-root',type=Path,required=True);ap.add_argument('--runner',type=Path,required=True);ap.add_argument('--schedule-manifest',type=Path,required=True);ap.add_argument('--seed-manifest',type=Path,required=True)
    ap.add_argument('--job-manifest',type=Path,required=True);ap.add_argument('--log-root',type=Path,required=True)
    ap.add_argument('--nr',type=int,default=64);ap.add_argument('--nphi',type=int,default=128);ap.add_argument('--patch',type=int,default=201);ap.add_argument('--subpixel',type=int,default=3)
    ap.add_argument('--estimated-bytes-per-row',type=int,default=47400000);ap.add_argument('--min-free-bytes',type=int,default=2000000000)
    a=ap.parse_args();root=a.project_root.resolve();runner=a.runner.resolve();plan=a.schedule_manifest.resolve();seedp=a.seed_manifest.resolve();manifest_path=a.job_manifest.resolve();logs=a.log_root.resolve()
    if not runner.is_file() or not plan.is_file() or not seedp.is_file(): raise FileNotFoundError('runner, plan, or seed manifest missing')
    cases,plan_data=cases_from_plan(plan);schedule=(root/plan_data['schedule_path']).resolve()
    if not schedule.is_file() or sha(schedule)!=plan_data['schedule_sha256'].upper(): raise ValueError('candidate schedule file missing or SHA mismatch')
    seed=json.loads(seedp.read_text(encoding='utf-8'))
    if seed.get('status')!='FAILED_ROW' or seed.get('schedule_sha256')!=sha(schedule) or seed.get('schedule_manifest_sha256')!=sha(plan): raise ValueError('seed manifest is not the matching failed v1 attempt')
    seed_completed={key(x):x for x in seed.get('completed',[])};failed=seed.get('failed_row',{});failedkey=(int(failed.get('fiber',-1)),float(failed.get('wavelength_nm',-1)),int(failed.get('order',-1)))
    if len(seed_completed)!=1 or key(next(iter(seed_completed.values())))!=(5,400.,56) or failedkey!=(5,200.,110): raise ValueError('unexpected seed progress; refuse implicit resume')
    if cases[0] not in seed_completed or cases[1]!=failedkey: raise ValueError('seed rows do not align with schedule')
    logs.mkdir(parents=True,exist_ok=True)
    if manifest_path.exists(): raise FileExistsError(f'refuse to overwrite manifest: {manifest_path}')
    if os.path.commonpath([str(root),str(runner)])!=str(root): raise ValueError('runner must be inside isolated project root')
    out_root=root/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_closure_v2'
    env=os.environ.copy();env['PYTHONPATH']='/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs';env['CUPY_CACHE_DIR']='/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/cupy_cache'
    first=dict(seed_completed[cases[0]]);first['runner_version']='v1_carried_forward';first['runner_sha256']=seed.get('runner_sha256');first['source_attempt_manifest_sha256']=sha(seedp)
    job={'manifest_id':'v57_nominal_gpu_coarse_screen_resume_v2','status':'RUNNING','runner_path':str(runner),'runner_sha256':sha(runner),'runner_version':'v2_invalid_chief_sample_filter','seed_manifest_path':str(seedp),'seed_manifest_sha256':sha(seedp),'schedule_manifest_path':str(plan),'schedule_manifest_sha256':sha(plan),'schedule_path':str(schedule),'schedule_sha256':sha(schedule),'schedule_plan_sha256':plan_data['schedule_sha256'],'operator_manifest_sha256':'4107687B6615E70886C5330356F1F9D9B753333AF2D1F7D2940B87AEBE95B4','host':'cvm-para-ubuntu-20261020195904','host_ip':'36.103.199.179','batch_definition':'v1 f5/400nm/m56 row retained by exact manifest evidence; failed f5/200nm/m110 and remaining nominal rows use v2 runner','method_limits':['p201 is coarse screening only and known to truncate f5/400/m56 response','no W90 freeze, fixed extraction calibration, or FWHM acceptance; full handoff/holdout and adaptive worst points pending'],'parameters':{'pupil':[a.nr,a.nphi],'roi':[a.patch,a.patch],'pixel_pitch_um':9,'pixel_area_quadrature':f'GL{a.subpixel}x{a.subpixel}','core_nodes':37,'min_free_bytes':a.min_free_bytes,'estimated_bytes_per_row':a.estimated_bytes_per_row},'starting_free_bytes':shutil.disk_usage(root).free,'cases':[],'completed':[first]}
    for i,(f,w,m) in enumerate(cases):
        if i==0: job['cases'].append({**first,'status':'CARRIED_FORWARD_V1'});continue
        job['cases'].append({'fiber':f,'wavelength_nm':w,'order':m,'status':'pending','runner_version':'v2_invalid_chief_sample_filter','runner_sha256':sha(runner)})
    def save(): manifest_path.write_text(json.dumps(job,indent=2)+'\n',encoding='utf-8')
    save()
    for idx,(fiber,wave,order) in enumerate(cases[1:],2):
        out=out_root/f'f{fiber}_{wave:g}nm_m{order}_nr{a.nr}_np{a.nphi}_p{a.patch}_s{a.subpixel}_gpu'
        if out.exists(): raise FileExistsError(f'refuse to reuse/overwrite existing result: {out}')
        free=shutil.disk_usage(root).free;remain=(len(cases)-idx+1)*a.estimated_bytes_per_row
        if free-remain<a.min_free_bytes:
            job['status']='PAUSED_DISK_RESERVE_GATE';job['disk_gate']={'case_index':idx,'free_bytes':free,'remaining_estimate_bytes':remain,'minimum_free_bytes':a.min_free_bytes};save();raise RuntimeError('disk reserve gate blocked next row')
        case_log=logs/f'coarse_v2_f{fiber}_{wave:g}nm_m{order}_nr{a.nr}_np{a.nphi}_p{a.patch}.log';cmd=['/usr/bin/python3',str(runner),str(a.nr),str(a.nphi),str(a.patch),str(a.subpixel),'gpu','none',str(wave),str(order),str(fiber)]
        t=time.time()
        with case_log.open('w',encoding='utf-8') as log: p=subprocess.run(cmd,cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,check=False)
        elapsed=time.time()-t;free_after=shutil.disk_usage(root).free
        if p.returncode!=0:
            job['status']='FAILED_ROW';job['failed_row']={'fiber':fiber,'wavelength_nm':wave,'order':order,'returncode':p.returncode,'log':str(case_log),'elapsed_s':elapsed,'runner_version':'v2_invalid_chief_sample_filter','runner_sha256':sha(runner)};save();raise RuntimeError(f'row failed: {case_log}')
        result=out/'result.json'
        if not result.exists(): raise RuntimeError(f'missing result after row {fiber}/{wave}/{order}')
        r=json.loads(result.read_text(encoding='utf-8'))
        if r.get('n_completed')!=37 or r.get('total_nodes')!=37 or r.get('completed_nodes')!=list(range(1,38)): raise RuntimeError('row is not 37/37')
        if r.get('metadata',{}).get('input_sha256',{}).get('runner')!=sha(runner): raise RuntimeError('result runner SHA mismatch')
        item={'fiber':fiber,'wavelength_nm':wave,'order':order,'status':'37_OF_37','runner_version':'v2_invalid_chief_sample_filter','runner_sha256':sha(runner),'elapsed_s':elapsed,'output_dir':str(out),'result_sha256':sha(result),'checkpoint_sha256':sha(out/'checkpoint.json'),'output_bytes':sum(x.stat().st_size for x in out.iterdir() if x.is_file()),'free_bytes_after':free_after,'log':str(case_log)}
        job['completed'].append(item);job['cases'][idx-1].update(item);save();print(json.dumps({'row':idx,'total':len(cases),**item},ensure_ascii=False),flush=True)
        if free_after<a.min_free_bytes: job['status']='PAUSED_DISK_RESERVE_GATE_AFTER_ROW';save();raise RuntimeError('free space below reserve after completed row')
    job['status']='12_NEW_ROWS_COMPLETE_SCREENING_ONLY';job['ending_free_bytes']=shutil.disk_usage(root).free;job['total_elapsed_s']=sum(float(x.get('elapsed_s',0)) for x in job['completed']);save()
    print(json.dumps({'status':job['status'],'rows_total':len(job['completed']),'new_rows':12,'total_elapsed_s':job['total_elapsed_s'],'ending_free_bytes':job['ending_free_bytes']},ensure_ascii=False),flush=True)
if __name__=='__main__': main()
