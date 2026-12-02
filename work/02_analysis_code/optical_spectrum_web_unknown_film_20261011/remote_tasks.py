"""Server-side SSH/Slurm bridge. No credentials or shell commands from browser."""
import io
import json
import re
import shlex
import subprocess
import time
import zipfile
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'work/02_analysis_code/multi_roi_gpu_20261010'))
from explore_contract import resource_policy
from web_ssh_status_v2 import ssh as bounded_ssh, query_status, query_context, VERSION as SSH_STATUS_VERSION
from web_remote_retention_v1 import archive_and_prune
ARCHIVE = ROOT/'work/04_results_and_datasets/multi_roi_gpu_build_20261010'
BASELINE = json.loads((ARCHIVE/'inverse_1686841/manifest.json').read_text())['configuration']
REMOTE = '/vast/scxl838/multi_roi_gpu_20261010_v01'
CODE = REMOTE+'/work/02_analysis_code/multi_roi_gpu_20261010'
QUALIFICATION = REMOTE+'/work/04_results_and_datasets/gpu_qualification_1686832/qualification.json'
SSH = ['ssh','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=15','Paratera-scxl838']
SCP = ['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=15']
UNKNOWN = {'gap_um','beta_x_deg','beta_y_deg'}
HIGH_TILT_CONTROL_FIELDS = {'gap_um','beta_x_deg','beta_y_deg','start_nm','stop_nm','output_step_nm','node_step_nm',
                           'check_level','roi_x_um','roi_y_um','roi_baseline_um','roi_um','grid','window_mm',
                           'pupil_radial','pupil_azimuthal','roi_radial','roi_azimuthal','na','focus_um','beam_mm','profile'}
CHANNELS = ['C','X-','X+','Y-','Y+']
CENTERS = np.array([[0,0],[-250,0],[250,0],[0,-250],[0,250]])

def call(args):
    r = subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=60)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout)[-2000:])
    return r.stdout.strip()

def ssh(command): return bounded_ssh(command)
def put(path,target): return call(SCP+[str(path),'Paratera-scxl838:'+target])
def get(source,path): return call(SCP+['Paratera-scxl838:'+source,str(path)])

def validate_setup(p):
    different=[k for k,v in BASELINE.items() if k not in UNKNOWN and p.get(k)!=v]
    if different: raise ValueError('远程GPU首版只开放已验证基线配置；请点“GPU基线”。不同项：'+', '.join(different))
    for k,(lo,hi) in {'gap_um':(95,105),'beta_x_deg':(-.005,.005),'beta_y_deg':(-.005,.005)}.items():
        if not np.isfinite(p.get(k,np.nan)) or not lo<=p[k]<=hi: raise ValueError('非法几何参数：'+k)

def validate_high_tilt_setup(p):
    different=[k for k,v in BASELINE.items() if k not in HIGH_TILT_CONTROL_FIELDS and p.get(k)!=v]
    if different: raise ValueError('高倾角TMM探索要求已知膜厚及已验证材料/仪器配置；不同项：'+', '.join(different))
    if p.get('mode')!='spatial' or p.get('roi_layout')!='cross5': raise ValueError('高倾角探索反演首版只接受空间模型五ROI观测')
    if not np.isfinite(p.get('gap_um',np.nan)) or not 95<=p['gap_um']<=105: raise ValueError('腔长需位于95–105 μm搜索范围')
    if any(not np.isfinite(p.get(k,np.nan)) or abs(p[k])>.2 for k in ('beta_x_deg','beta_y_deg')):
        raise ValueError('高倾角探索反演范围为βx、βy各±0.2°')

def inverse_is_exploratory(p,validation=None):
    return (validation or {}).get('status')=='unverified' or any(p.get(k)!=v for k,v in BASELINE.items() if k not in UNKNOWN)

def validate_unknown(p):
    free=UNKNOWN|{'hsq_nm','pss_nm','soc_nm','tio2_nm'}
    different=[k for k,v in BASELINE.items() if k not in free and p.get(k)!=v]
    if different:raise ValueError('七参数首版要求原五ROI/200–600nm/0.02nm及原仪器配置；不同项：'+', '.join(different))

def normalize_observations(data,p,exploratory=False,high_tilt=False):
    if high_tilt:
        validate_high_tilt_setup(p)
    elif exploratory: resource_policy(p)
    else: validate_setup(p)
    axis=np.asarray(data['wavelength_nm'],dtype=float)
    spectra=np.asarray(data['spectra'],dtype=float)
    expected=p['start_nm']+np.arange(int(np.floor((p['stop_nm']-p['start_nm'])/p['output_step_nm']+1e-8))+1)*p['output_step_nm']
    if axis.shape!=expected.shape or not np.allclose(axis,expected,rtol=0,atol=1e-10):
        raise ValueError('首版要求连续200–600nm、0.02nm采样，共20001点；不自动重采样')
    centers=[[p['roi_x_um'],p['roi_y_um']]]
    if p['roi_layout']=='cross5':
        x,y=centers[0];d=p['roi_baseline_um']/2
        centers += [[x-d,y],[x+d,y],[x,y-d],[x,y+d]]
    if spectra.shape!=(len(centers),len(expected)) or not np.all(np.isfinite(spectra)): raise ValueError('ROI光谱形状或有限性不符合观测配置')
    if list(data['roi_ids'])!=CHANNELS[:len(centers)] or not np.array_equal(np.asarray(data['roi_centers_um']),centers):
        raise ValueError('ROI顺序或坐标与观测配置不一致')
    return axis,spectra

def read_upload(raw,force_exploratory=False,high_tilt=False):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if sum(i.file_size for i in z.infolist())>20_000_000: raise ValueError('NPZ解压数据超过20MB限制')
    with np.load(io.BytesIO(raw),allow_pickle=False) as a:
        validation=json.loads(str(a['validation_json'].item())) if 'validation_json' in a.files else {}
        if 'observed_spectra' in a.files: raise ValueError('这是拟合结果文件，请上传原始观测，避免拟合自身预测')
        p=json.loads(str(a['parameters_json'].item()))
        data=dict(wavelength_nm=a['wavelength_nm'].copy(),spectra=a['roi_spectra'].copy(),
                  roi_ids=a['roi_ids'].tolist(),roi_centers_um=a['roi_centers_um'].copy())
    p['check_level']='spectral'
    return p,normalize_observations(data,p,force_exploratory or inverse_is_exploratory(p,validation),high_tilt),validation

def save_job(folder,job):
    temporary=folder/'job.json.tmp'
    temporary.write_text(json.dumps(job,ensure_ascii=False,indent=2),encoding='utf-8')
    temporary.replace(folder/'job.json')

from web_gpu_policy import GPU_POLICIES,PARTITIONS,PARTITION_CPUS,PARTITION_ACCOUNTS,validate_gpu_policy,choose_partition,transfer_pending

def script(kind,remote_folder,gpu_policy='available_first',selected_partition=None):
    partition=selected_partition or GPU_POLICIES[validate_gpu_policy(gpu_policy)]
    if partition not in PARTITIONS: raise ValueError('Invalid partition')
    if kind not in ('simulate','simulate_explore','invert','invert_tmm','invert_tmm_explore','invert_tmm_high_tilt','invert_unknown'): raise ValueError('Unknown remote task')
    # Arguments and paths below are server-generated, not user-provided commands.
    args=['--config',remote_folder+'/config.json','--qualification',remote_folder+'/device_qualification.json','--output',remote_folder+'/result']
    if kind=='simulate':
        u=json.loads((ROOT/'work/04_results_and_datasets/optical_spectrum_web_unknown_film_20261011'/remote_folder.rsplit('/',1)[1]/'request.json').read_text())['geometry']
        args+=['--parameters',*[str(v) for v in u]]
    elif kind!='simulate_explore': args+=['--observations',remote_folder+'/observations.npz','--checkpoint-dir',remote_folder+'/checkpoints']
    command=' '.join(shlex.quote(a) for a in args)
    runner=remote_folder+'/run_gpu_explore.py' if kind=='simulate_explore' else remote_folder+'/run_tmm_high_tilt_inverse.py' if kind=='invert_tmm_high_tilt' else f'{CODE}/run_tmm_explore_inverse.py' if kind=='invert_tmm_explore' else f'{CODE}/run_tmm_inverse.py' if kind=='invert_tmm' else f'{CODE}/run_gpu.py {kind}'
    if kind=='invert_unknown':
        runner=REMOTE+'/work/02_analysis_code/multi_roi_unknown_film_20261011/run_web.py'
        command=' '.join(shlex.quote(a) for a in ['--observations',remote_folder+'/observations.npz','--output',remote_folder+'/result'])
    return f'''#!/bin/bash
#SBATCH --job-name=optics-web-{kind}
#SBATCH --partition={partition}
{('#SBATCH --account='+PARTITION_ACCOUNTS[partition]) if partition in PARTITION_ACCOUNTS else ''}
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task={PARTITION_CPUS[partition]}
#SBATCH --time=01:00:00
#SBATCH --output={remote_folder}/stdout.log
#SBATCH --error={remote_folder}/stderr.log
set -euo pipefail
echo "job=$SLURM_JOB_ID host=$(hostname) submit=$SLURM_SUBMIT_DIR"
set +u
source /etc/profile
set -u
module load cuda/12.8
cd {shlex.quote(REMOTE)}
TASK_ENV=$(mktemp -d "/tmp/optics-web-${{SLURM_JOB_ID}}-XXXXXX")
/data/home/scxl838/.conda/envs/tmm5090/bin/python -m venv --system-site-packages "$TASK_ENV/env"
export TMPDIR="$TASK_ENV"
PYTHON="$TASK_ENV/env/bin/python"
"$PYTHON" -m pip install --no-index --no-cache-dir --no-build-isolation --find-links {REMOTE}/wheels -r {CODE}/requirements_gpu.txt
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
"$PYTHON" {remote_folder}/web_device_gate.py --original {QUALIFICATION} --output {remote_folder}/device_qualification.json --code {CODE}
"$PYTHON" {runner} {command}
'''

def _run(folder,job,cancel,notify):
    remote_folder=REMOTE+'/web_jobs/'+folder.name
    def update(**fields):
        job.update(fields); save_job(folder,job); notify()
    try:
        if not job.get('slurm_id'):
            if cancel.is_set(): update(state='cancelled',message='提交前取消'); return
            update(message='上传配置，准备单GPU任务',progress=0)
            ssh('mkdir -p '+shlex.quote(remote_folder))
            for name in ['config.json','request.json','observations.npz']:
                if (folder/name).exists(): put(folder/name,remote_folder+'/'+name)
            if job['kind']=='simulate_explore':
                explore_code=ROOT/'work/02_analysis_code/multi_roi_gpu_20261010'
                for name in ['run_gpu_explore.py','explore_contract.py']:
                    put(explore_code/name,remote_folder+'/'+name)
            elif job['kind']=='invert_tmm_high_tilt':
                put(ROOT/'work/02_analysis_code/multi_roi_gpu_20261010/run_tmm_high_tilt_inverse.py',remote_folder+'/run_tmm_high_tilt_inverse.py')
            put(ROOT/'work/02_analysis_code/multi_roi_gpu_20261010/web_device_gate.py',remote_folder+'/web_device_gate.py')
            selection={}
            partition=job.get('selected_partition') or choose_partition(job.get('gpu_policy','available_first'),ssh,diagnostics=selection)
            update(selected_partition=partition,resource_selection=selection)
            (folder/'job.sbatch').write_text(script(job['kind'],remote_folder,job.get('gpu_policy','available_first'),partition),encoding='utf-8',newline='\n')
            put(folder/'job.sbatch',remote_folder+'/job.sbatch')
            receipt=remote_folder+'/slurm_id.txt'
            # Remote durable receipt makes a lost SSH response recoverable.
            command=f'cd {shlex.quote(REMOTE)} && if test -s {shlex.quote(receipt)}; then cat {shlex.quote(receipt)}; else sbatch --parsable {shlex.quote(remote_folder+"/job.sbatch")} | tee {shlex.quote(receipt)}; fi'
            while True:
                if cancel.is_set():
                    # A lost submit response can still mean a real queued job.
                    receipt_id=ssh('if test -s '+shlex.quote(receipt)+'; then cat '+shlex.quote(receipt)+'; fi').split(';')[0]
                    if re.fullmatch(r'\d+',receipt_id): ssh('scancel '+receipt_id)
                    update(state='cancelled',message='提交阶段取消，已核对远程提交回执'); return
                try:
                    submitted=ssh(command).split(';')[0]; break
                except (RuntimeError,subprocess.TimeoutExpired) as exc:
                    update(state='submitting_unknown',slurm_state='UNKNOWN',message='提交响应暂未确认；远程状态未知，按同一回执核对，不重复创建任务：'+str(exc)[-160:])
                    cancel.wait(8)
            if not re.fullmatch(r'\d+',submitted): raise RuntimeError('无法确认Slurm任务编号：'+submitted)
            update(slurm_id=submitted,state='queued',message='等待远程GPU资源',remote_folder=remote_folder)
        sid=job['slurm_id']; failures=0; resource_checked=0.
        def save_transfer_script(partition):
            target=folder/('job_'+partition+'.sbatch')
            target.write_text(script(job['kind'],remote_folder,job.get('gpu_policy','available_first'),partition),encoding='utf-8',newline='\n')
            put(target,remote_folder+'/job_'+partition+'.sbatch')
        while True:
            if cancel.is_set():
                ssh('scancel '+sid); update(state='cancelled',message='已向Slurm提交取消请求'); return
            try:
                snapshot=query_status(sid,remote_folder)
                state=snapshot['state']; progress=snapshot['progress']
                update(slurm_state=state,slurm_timing=snapshot['timing'],estimated_start=snapshot['estimated_start'],
                       queue_reason=snapshot['reason'],last_confirmed_slurm_state=state if state!='UNKNOWN' else job.get('last_confirmed_slurm_state'),
                       remote_query_status='ok' if state!='UNKNOWN' else 'unknown')
                if state=='UNKNOWN':
                    update(state='unknown',message='本次未取得有效Slurm状态；状态未知，保留任务等待下次查询，不代表仍在排队')
                    cancel.wait(8); continue
                failures=0
                if (state=='PENDING' or job.get('pending_transfer_old')) and time.monotonic()-resource_checked>30:
                    resource_checked=time.monotonic()
                    if transfer_pending(remote_folder,folder,job,ssh,put,update,save_transfer_script):
                        sid=job['slurm_id']; continue
                    if job.get('pending_transfer_old'):
                        cancel.wait(8); continue
                if job.get('pending_transfer_old'):
                    cancel.wait(8); continue
                if state=='COMPLETED': break
                if state.startswith(('FAILED','CANCELLED','TIMEOUT','OUT_OF_MEMORY','NODE_FAIL','PREEMPTED')):
                    tail=snapshot['stderr_tail']
                    raise ValueError('远程任务'+state+'：'+tail[-1800:])
                value=0; message='排队 / 初始化：'+state
                if progress:
                    stage=progress['stage']; values=progress.get('values',[])
                    if stage=='global_DE':values=[progress['generation'],progress['total']]
                    elif stage=='local_fit':values=[progress['candidate'],progress['total']]
                    value=round(100*values[0]/values[1],1) if len(values)>=2 and isinstance(values[0],(int,float)) and values[1] else 0
                    message='阶段 '+stage+' · '+str(values)+'（百分比仅针对当前阶段）'
                update(state='running' if state in ('RUNNING','COMPLETING','CONFIGURING','SUSPENDED') else 'queued' if state=='PENDING' else 'unknown',progress=value,message=message)
            except (RuntimeError,subprocess.TimeoutExpired) as exc:
                failures+=1; update(state='unknown',slurm_state='UNKNOWN',remote_query_status='error',message='SSH查询未成功，远程状态未知；保留任务并重试：'+str(exc)[-180:])
            if cancel.wait(8): continue
        update(state='collecting',message='远程计算完成，回收完整结果与日志')
        names=['summary.json','manifest.json']+(['joint_spectra.npz','qualification.json','global.json','local_candidates.json','initialization.npz'] if job['kind']=='invert_unknown' else ['spectrum.npz'] if job['kind'] in ('simulate','simulate_explore') else
            ['joint_spectra.npz','global_profile.npz','search.json'] if job['kind'] in ('invert_tmm','invert_tmm_explore','invert_tmm_high_tilt') else
            ['joint_spectra.npz','fixed_coarse_L_spectra.npz','rival_0.npz','rival_1.npz','search.json'])
        for name in names: get(remote_folder+'/result/'+name,folder/name)
        get(remote_folder+'/device_qualification.json',folder/'device_qualification.json')
        for name in ['stdout.log','stderr.log']: get(remote_folder+'/'+name,folder/name)
        update(state='archiving',progress=100,message='GPU结果已回收，正在完整本地归档与远端逐文件清理')
    except Exception as exc:
        update(state='error',message=str(exc))

def run(folder,job,cancel,notify):
    def query_event(event):
        job['remote_query']=event
        if event['stage'] in ('connecting','receiving'):
            job['message']='正在查询远程状态（单连接，最多30秒）；上次状态不代表当前状态'
        save_job(folder,job); notify()
    job['ssh_status_version']=SSH_STATUS_VERSION
    with query_context(folder,query_event):
        result=_run(folder,job,cancel,notify)
        terminal=job.get('state')
        if terminal in ('archiving','error','cancelled'):
            original_message=job.get('message','')
            try:
                job['retention']=archive_and_prune(REMOTE+'/web_jobs/'+folder.name,folder,job,lambda:(save_job(folder,job),notify()))
            except Exception as exc:
                job['retention']=dict(status='archive_or_cleanup_incomplete',error=str(exc),remote_files_preserved_unless_verified=True)
            job['state']='done' if terminal=='archiving' else terminal
            job['message']=('GPU结果已完整保存本地，远端残余已逐文件清理' if job['retention']['status']=='archived_and_pruned' else 'GPU结果已回收；归档/清理未完成，保留远端数据') if terminal=='archiving' else original_message
            save_job(folder,job);notify()
        return result


def assemble(folder,kind,parameters):
    summary=json.loads((folder/'summary.json').read_text())
    p=dict(parameters)
    if kind=='invert_unknown':
        gate=json.loads((folder/'qualification.json').read_text())
        if not gate['passed']:raise ValueError('七参数回调资格未通过')
        best=summary['best'];u=best['parameters']
        p.update(dict(zip(['hsq_nm','pss_nm','soc_nm','tio2_nm'],u[3:])))
        summary={**summary,'joint':dict(parameters=u[:3],RMSE=best['RMSE'],max_abs_R=best['max_abs'],nfev=best['nfev'],optimizer_success=best['success']),
                 'elapsed_seconds':summary['compute_seconds'],'setup_seconds':summary['setup_and_qualification_seconds'],
                 'scope':summary['conclusions_limit']}
    forward=kind in ('simulate','simulate_explore')
    name='spectrum.npz' if forward else 'joint_spectra.npz'
    with np.load(folder/name,allow_pickle=False) as a:
        axis=a['wavelength_nm'].copy()
        spectra=a['spectra' if forward else 'predicted'].copy()
        observed=None if forward else a['observed'].copy()
        residual=None if forward else a['residual'].copy()
    centers=[(p['roi_x_um'],p['roi_y_um'])]
    if p['roi_layout']=='cross5':
        x,y=centers[0];d=p['roi_baseline_um']/2
        centers += [(x-d,y),(x+d,y),(x,y-d),(x,y+d)]
    expected=p['start_nm']+np.arange(int(np.floor((p['stop_nm']-p['start_nm'])/p['output_step_nm']+1e-8))+1)*p['output_step_nm']
    if spectra.shape!=(len(centers),len(expected)) or not np.all(np.isfinite(spectra)) or not np.allclose(axis,expected,rtol=0,atol=1e-10): raise ValueError('返回波长轴/ROI形状或数值异常')
    if kind in ('invert','invert_tmm','invert_tmm_explore','invert_tmm_high_tilt','invert_unknown'):
        p['gap_um'],p['beta_x_deg'],p['beta_y_deg']=summary['joint']['parameters']
        if not np.allclose(residual,spectra-observed,rtol=0,atol=1e-15): raise ValueError('残差不等于预测减观测')
    rois=[]
    for i,(rid,(x,y)) in enumerate(zip(CHANNELS,centers)):
        gap=p['gap_um']+x*np.tan(np.deg2rad(p['beta_x_deg']))+y*np.tan(np.deg2rad(p['beta_y_deg']))
        rois.append(dict(id=rid,x_um=float(x),y_um=float(y),diameter_um=p['roi_um'],center_gap_um=float(gap),spectrum=spectra[i].tolist()))
    result=dict(parameters=p,wavelength_nm=axis.tolist(),spectrum=spectra[0].tolist(),plane_spectrum=None,
        roi_channels=rois,roi_count=len(rois),elapsed_seconds=summary['elapsed_seconds'],
        checks=dict(status='gpu_qualified_baseline',description='GPU迁移基线通过；不等于该几何全部波长收敛认证或实验精度'),
        warnings=['采用名义材料/source/QE/ILS；未知膜厚反演未开放。','首次编译、排队、上传下载不计入这里的计算耗时。'],backend='remote_gpu',task_kind=kind)
    if kind in ('invert','invert_tmm','invert_tmm_explore','invert_unknown'):
        result.update(inverse_summary=summary,observed_spectra=observed.tolist(),residual_spectra=residual.tolist())
        result['warnings']+=['有限候选搜索不构成全局唯一性认证；无噪声恢复误差不是实验精度。']
    if kind in ('invert_tmm','invert_tmm_explore','invert_tmm_high_tilt'):
        result['checks']['description']='TMM-only简化反演；GPU数值回调已验证，但未认证全bounds的空间模型简化偏差'
        result['warnings']+=['反演不调用完整空间传播：忽略有限光斑/pupil/角度与空间混合；必须单独评估模型偏差。',
            '显示的解算耗时不含初始化；本次初始化 %.1fs，总入口耗时 %.1fs，另加排队/上传/环境启动。'%(summary['setup_seconds'],summary['total_seconds'])]
    if kind=='simulate_explore':
        result['validation']=summary['validation']
        result['checks']=dict(status='unverified',description=summary['validation']['description'])
        result['warnings']+=['探索模式：未执行该配置CPU/GPU对照和谱/空间/pupil/ROI加密检查；所选check_level不构成已执行认证。',
            '可提交探索TMM反演，但不会因此成为已验证配置；采样/显存安全检查不是收敛证明。']
        result['exploration_summary']=summary
    if kind=='invert_tmm_explore':
        result['validation']=summary['validation']
        result['checks']=dict(status='unverified',description=summary['validation']['description'])
        result['warnings']+=['使用观测文件中的膜厚和仪器参数作为已知条件；本次未联合估计膜厚。']
        if summary.get('angle_assumption'):result['warnings'].append(summary['angle_assumption'])
    if kind=='invert_tmm_high_tilt':
        result['validation']=summary['validation']
        result['checks']=dict(status='unverified_high_tilt_tmm',description=summary['validation']['description'])
        result['warnings']+=['高倾角专用TMM-only探索反演，角度搜索范围±0.2°；未调用完整二维空间前向模型。',
            '使用观测配置中的膜厚和仪器作为已知条件，不联合求膜厚；该简化模型残差不等于真实高度准确度。',
            '未执行高倾角空间/pupil收敛、噪声传播或全局唯一性认证；有限多起点搜索不证明全局最优。']
        result['exploration_summary']=summary
    if kind=='invert_unknown':
        result['unknown_film_parameters']=dict(zip(['L_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm'],u))
        result['checks']=dict(status='unknown_film_pilot',description='七参数数值回调通过；单例恢复通过，不代表全bounds唯一性或实验精度')
        result['validation']=dict(status='unknown_film_pilot',configuration_qualified=False,description=result['checks']['description'])
        result['warnings']=['共享未知四层膜厚；材料n,k和仪器已知。','简化TMM拟合完整空间谱，无在线空间修正。',
                            '40代DE、56候选＋最多12局部起点，不读生成真值；有限搜索不证明全局唯一性。',
                            '原无噪声验证单例不代表实验精度；新配置和新观测需独立检查。']
    if (folder/'device_qualification.json').exists():
        device=json.loads((folder/'device_qualification.json').read_text())
        result['gpu_device']=device['runtime']
        result['device_transfer']=device.get('device_transfer',{})
        if device.get('device_transfer',{}).get('status')=='device_transfer_passed':
            result['warnings'].append('当前设备通过缩减波段迁移检查；不等于该设备全波段/当前配置收敛认证。')
    return result
