from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def cases_from_plan(path):
    d=json.loads(Path(path).read_text(encoding='utf-8'))
    pts=d['nominal_calibration_points']; cases=[]
    # Full nominal wavelength coverage for fiber 5, including every active order.
    for row in pts:
        if int(row['fiber'])==5:
            for m in row['active_segment_orders']:
                cases.append((5,float(row['wavelength_nm']),int(m)))
    # Mid-band field scout for all fibers at order 56 (m55 is included for fiber 5 above).
    for f in range(1,5):
        row=next((x for x in pts if int(x['fiber'])==f and float(x['wavelength_nm'])==400.0),None)
        if row is None or 56 not in row['active_segment_orders']:
            raise ValueError(f'missing planned nominal f{f}/400nm/m56 row')
        cases.append((f,400.0,56))
    # Prioritize the available CPU reference closure first.
    key=(5,400.0,56); cases.sort(key=lambda z:(0 if z==key else 1,z[1],z[2],z[0]))
    if len(cases)!=13 or len(set(cases))!=13: raise ValueError(f'expected 13 unique scout rows; got {len(cases)}')
    return cases,d

def main():
    ap=argparse.ArgumentParser(description='Sequential isolated full-core GPU nominal scout; checkpoints each response and enforces a disk reserve.')
    ap.add_argument('--project-root',type=Path,required=True);ap.add_argument('--runner',type=Path,required=True);ap.add_argument('--schedule-manifest',type=Path,required=True)
    ap.add_argument('--job-manifest',type=Path,required=True);ap.add_argument('--log-root',type=Path,required=True)
    ap.add_argument('--nr',type=int,default=64);ap.add_argument('--nphi',type=int,default=128);ap.add_argument('--patch',type=int,default=201);ap.add_argument('--subpixel',type=int,default=3)
    ap.add_argument('--estimated-bytes-per-row',type=int,default=47400000);ap.add_argument('--min-free-bytes',type=int,default=2000000000)
    a=ap.parse_args();root=a.project_root.resolve();runner=a.runner.resolve();plan=a.schedule_manifest.resolve();manifest_path=a.job_manifest.resolve();logs=a.log_root.resolve()
    if not runner.is_file() or not plan.is_file(): raise FileNotFoundError('runner or plan manifest missing')
    cases,plan_data=cases_from_plan(plan)
    schedule=(root/plan_data['schedule_path']).resolve()
    if not schedule.is_file() or sha(schedule)!=plan_data['schedule_sha256'].upper(): raise ValueError('candidate schedule file missing or SHA mismatch')
    logs.mkdir(parents=True,exist_ok=True)
    if manifest_path.exists(): raise FileExistsError(f'refuse to overwrite manifest: {manifest_path}')
    if os.path.commonpath([str(root),str(runner)])!=str(root): raise ValueError('runner must be inside isolated project root')
    project_rel=Path('work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1')
    out_root=root/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_closure_v1'
    env=os.environ.copy();env['PYTHONPATH']='/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs';env['CUPY_CACHE_DIR']='/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/cupy_cache'
    job={'manifest_id':'v57_nominal_gpu_coarse_screen_five_band_one_field_v1','status':'RUNNING','runner_path':str(runner),'runner_sha256':sha(runner),'schedule_manifest_path':str(plan),'schedule_manifest_sha256':sha(plan),'schedule_path':str(schedule),'schedule_sha256':sha(schedule),'schedule_plan_sha256':plan_data['schedule_sha256'],'operator_manifest_sha256':'4107687B6615E70886C5330356F1F9D9B753333AF2D1F7D2940B87AEBE95B4','host':'cvm-para-ubuntu-20261020195904','host_ip':'36.103.199.179','batch_definition':'fiber 5 all nominal wavelengths/orders 200-600nm plus fiber 1-4 at nominal 400nm/order56','method_limits':['p201 is a coarse screening ROI known to truncate the current f5/400/m56 response severely','no W90 freeze, no fixed extraction calibration, no FWHM acceptance; handoff/holdout and adaptive worst points remain pending'], 'parameters':{'pupil':[a.nr,a.nphi],'roi':[a.patch,a.patch],'pixel_pitch_um':9,'pixel_area_quadrature':f'GL{a.subpixel}x{a.subpixel}','core_nodes':37,'min_free_bytes':a.min_free_bytes,'estimated_bytes_per_row':a.estimated_bytes_per_row},'starting_free_bytes':shutil.disk_usage(root).free,'cases':[{'fiber':f,'wavelength_nm':w,'order':m,'status':'pending'} for f,w,m in cases],'completed':[]}
    def save(): manifest_path.write_text(json.dumps(job,indent=2)+'\n',encoding='utf-8')
    save()
    for idx,(fiber,wave,order) in enumerate(cases,1):
        out=out_root/f'f{fiber}_{wave:g}nm_m{order}_nr{a.nr}_np{a.nphi}_p{a.patch}_s{a.subpixel}_gpu'
        if out.exists(): raise FileExistsError(f'refuse to reuse/overwrite existing result: {out}')
        free=shutil.disk_usage(root).free
        remain=(len(cases)-idx+1)*a.estimated_bytes_per_row
        if free-remain<a.min_free_bytes:
            job['status']='PAUSED_DISK_RESERVE_GATE';job['disk_gate']={'case_index':idx,'free_bytes':free,'remaining_estimate_bytes':remain,'minimum_free_bytes':a.min_free_bytes};save();raise RuntimeError('disk reserve gate blocked next row')
        case_log=logs/f'coarse_f{fiber}_{wave:g}nm_m{order}_nr{a.nr}_np{a.nphi}_p{a.patch}.log'
        cmd=['/usr/bin/python3',str(runner),str(a.nr),str(a.nphi),str(a.patch),str(a.subpixel),'gpu','none',str(wave),str(order),str(fiber)]
        t=time.time()
        with case_log.open('w',encoding='utf-8') as log:
            p=subprocess.run(cmd,cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,check=False)
        elapsed=time.time()-t;free_after=shutil.disk_usage(root).free
        if p.returncode!=0:
            job['status']='FAILED_ROW';job['failed_row']={'fiber':fiber,'wavelength_nm':wave,'order':order,'returncode':p.returncode,'log':str(case_log),'elapsed_s':elapsed};save();raise RuntimeError(f'row failed: {case_log}')
        result=out/'result.json'
        if not result.exists(): raise RuntimeError(f'missing result after row {fiber}/{wave}/{order}')
        r=json.loads(result.read_text(encoding='utf-8'))
        if r.get('n_completed')!=37 or r.get('total_nodes')!=37 or r.get('completed_nodes')!=list(range(1,38)): raise RuntimeError('row is not 37/37')
        item={'fiber':fiber,'wavelength_nm':wave,'order':order,'status':'37_OF_37','elapsed_s':elapsed,'output_dir':str(out),'result_sha256':sha(result),'checkpoint_sha256':sha(out/'checkpoint.json'),'output_bytes':sum(x.stat().st_size for x in out.iterdir() if x.is_file()),'free_bytes_after':free_after,'log':str(case_log)}
        job['completed'].append(item);job['cases'][idx-1].update(item);save()
        print(json.dumps({'row':idx,'total':len(cases),**item},ensure_ascii=False),flush=True)
        if free_after<a.min_free_bytes:
            job['status']='PAUSED_DISK_RESERVE_GATE_AFTER_ROW';save();raise RuntimeError('free space below reserve after completed row')
    job['status']='13_ROWS_COMPLETE_SCREENING_ONLY';job['ending_free_bytes']=shutil.disk_usage(root).free;job['total_elapsed_s']=sum(x['elapsed_s'] for x in job['completed']);save()
    print(json.dumps({'status':job['status'],'rows':len(job['completed']),'total_elapsed_s':job['total_elapsed_s'],'ending_free_bytes':job['ending_free_bytes']},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
