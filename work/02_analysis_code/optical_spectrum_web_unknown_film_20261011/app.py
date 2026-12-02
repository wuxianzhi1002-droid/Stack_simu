"""Independent local web upgrade; pinned CPU/GPU physics remain untouched."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event,Lock
import importlib.util
import json
import sys
import os
import uuid
import io
import numpy as np
from flask import jsonify,request,send_from_directory,Response
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OLD=HERE.parent/'optical_spectrum_web_multi_roi_20261009'
sys.path.insert(0,str(OLD))
spec=importlib.util.spec_from_file_location('retained_cpu_web',OLD/'app.py')
legacy=importlib.util.module_from_spec(spec); spec.loader.exec_module(legacy)
app=legacy.app; legacy.HERE=HERE; app.static_folder=str(HERE/'static')
OUTPUT=ROOT/'work/04_results_and_datasets/optical_spectrum_web_unknown_film_20261011'
OUTPUT.mkdir(parents=True,exist_ok=True); legacy.OUTPUT=OUTPUT/'cpu'
app.config['MAX_CONTENT_LENGTH']=24_000_000
from remote_tasks import validate_gpu_policy,BASELINE,UNKNOWN,CHANNELS,CENTERS,validate_setup,validate_high_tilt_setup,normalize_observations,read_upload,save_job,run,assemble,ARCHIVE,resource_policy,inverse_is_exploratory,validate_unknown
pool=ThreadPoolExecutor(max_workers=1); jobs={}; events={}; lock=Lock()

def worker(folder,job):
    run(folder,job,events[job['id']],lambda:None)

def create(kind,p,observations=None,gpu_policy='available_first'):
    validate_gpu_policy(gpu_policy)
    if kind=='invert_unknown':validate_unknown(p)
    elif kind=='invert_tmm_high_tilt':validate_high_tilt_setup(p)
    elif kind in ('simulate_explore','invert_tmm_explore'):resource_policy(p)
    else:validate_setup(p)
    with lock:
        if any(j['state'] not in ('done','error','cancelled') for j in jobs.values()):
            raise ValueError('已有远程任务，先等待或取消，避免重复占用GPU')
        jid='gpu_'+uuid.uuid4().hex; folder=OUTPUT/jid; folder.mkdir()
        # Remove generated geometry from inversion setup/initialization.
        config=dict(p) if kind in ('simulate_explore','invert_tmm_explore','invert_tmm_high_tilt') else dict(BASELINE)
        if kind in ('invert_tmm_explore','invert_tmm_high_tilt'):config.update(gap_um=100.,beta_x_deg=0.,beta_y_deg=0.)
        job=dict(id=jid,kind=kind,gpu_policy=gpu_policy,walltime_minutes=60,parameters=p,state='submitting',progress=0,message='准备远程任务')
        (folder/'config.json').write_text(json.dumps(config),encoding='utf-8')
        (folder/'request.json').write_text(json.dumps(dict(kind=kind,geometry=[p[k] for k in ('gap_um','beta_x_deg','beta_y_deg')] if kind in ('simulate','simulate_explore') else None)),encoding='utf-8')
        if observations is not None: np.savez_compressed(folder/'observations.npz',wavelength_nm=observations[0],spectra=observations[1])
        save_job(folder,job); jobs[jid]=job; events[jid]=Event(); pool.submit(worker,folder,job)
    return jsonify(id=jid),202

@app.before_request
def local_writes():
    if request.method=='POST':
        origin=request.headers.get('Origin')
        if origin and origin!=request.host_url.rstrip('/'):
            return jsonify(error='拒绝跨站任务提交'),403
        if request.host.split(':')[0] not in ('127.0.0.1','localhost'):
            return jsonify(error='本服务只接受本机访问'),403

@app.get('/api/gpu/baseline')
def baseline(): return jsonify(parameters=BASELINE,qualification='1686832',inverse_validation='1686841',bounds=[[95,-.005,-.005],[105,.005,.005]])

@app.get('/api/gpu/resource-policy')
def gpu_resource_policy():
    return jsonify(version='20261014-walltime60-v1',default='available_first',walltime_minutes=60,
                   selection_version='20261017-four-partition-v1',
                   partition_candidates=['gpu_5090','hp_5090','gpu_4090','hp_4090'],
                   availability_requires_account_check=True,
                   ssh_status_version='20261017-ssh-status-v2',ssh_query_timeout_seconds=30,unknown_is_queued=False,
                   remote_retention_version='20261017-local-archive-single-file-prune-v1',local_archive_required=True,
                   choices=['available_first','only_5090','only_4090'],pending_check_seconds=30,
                   running_job_switch=False,cpu_fallback=False,device_transfer_scope='reduced-band portability only')

@app.post('/api/gpu/jobs')
def create_remote():
    try:
        body=request.get_json(); gpu_policy=validate_gpu_policy(body.get('gpu_policy','available_first')); p=legacy.validate(body['parameters']); kind=body.get('kind','simulate')
        if kind in ('simulate','simulate_explore'):
            if max(abs(p['beta_x_deg']),abs(p['beta_y_deg']))>.005: kind='simulate_explore'
            return create(kind,p,gpu_policy=gpu_policy)
        if kind not in ('invert','invert_tmm','invert_tmm_high_tilt','invert_unknown'): raise ValueError('未知任务类型')
        observed=body['observations']
        setup=dict(observed['parameters']);setup['check_level']='spectral'
        if kind=='invert_unknown':
            validate_unknown(setup)
            pair=normalize_observations(observed,setup,True)
            return create(kind,dict(BASELINE),pair,gpu_policy=gpu_policy)
        if kind=='invert_tmm_high_tilt':
            pair=normalize_observations(observed,setup,high_tilt=True)
            return create(kind,setup,pair,gpu_policy=gpu_policy)
        if max(abs(setup.get('beta_x_deg',0.)),abs(setup.get('beta_y_deg',0.)))>.005:
            raise ValueError('该倾角超出标准反演±0.005°；请选择“高倾角 TMM 探索（±0.2°，未验证）”')
        if any(setup.get(k)!=p.get(k) for k in BASELINE if k not in UNKNOWN): raise ValueError('观测与拟合模型的非几何设置不一致')
        exploratory=inverse_is_exploratory(setup,observed.get('validation'))
        if exploratory and kind!='invert_tmm':raise ValueError('探索配置请选择TMM-only；完整空间修正仍限已验证基线')
        pair=normalize_observations(observed,setup,exploratory)
        return create('invert_tmm_explore' if exploratory else kind,setup if exploratory else dict(BASELINE),pair,gpu_policy=gpu_policy)
    except (ValueError,KeyError,TypeError) as exc: return jsonify(error=str(exc)),400

@app.post('/api/gpu/upload-inverse')
def upload():
    try:
        gpu_policy=validate_gpu_policy(request.form.get('gpu_policy','available_first'))
        kind=request.form.get('kind','invert_tmm')
        if kind not in ('invert','invert_tmm','invert_tmm_high_tilt','invert_unknown'): raise ValueError('未知反演类型')
        p,pair,validation=read_upload(request.files['file'].read(),high_tilt=kind=='invert_tmm_high_tilt')
        if kind=='invert_unknown':
            validate_unknown(p)
            return create(kind,dict(BASELINE),pair,gpu_policy=gpu_policy)
        if kind=='invert_tmm_high_tilt': return create(kind,p,pair,gpu_policy=gpu_policy)
        if max(abs(p.get('beta_x_deg',0.)),abs(p.get('beta_y_deg',0.)))>.005:
            raise ValueError('该倾角超出标准反演±0.005°；请选择“高倾角 TMM 探索（±0.2°，未验证）”')
        exploratory=inverse_is_exploratory(p,validation)
        if exploratory and kind!='invert_tmm':raise ValueError('探索配置请选择TMM-only；完整空间修正仍限已验证基线')
        return create('invert_tmm_explore' if exploratory else kind,p if exploratory else dict(BASELINE),pair,gpu_policy=gpu_policy)
    except Exception as exc: return jsonify(error='导入失败：'+str(exc)),400

@app.get('/api/gpu/jobs/<jid>')
def status_gpu(jid):
    if jid not in jobs:return jsonify(error='任务不存在'),404
    return jsonify(jobs[jid])

@app.get('/api/gpu/active')
def active_gpu():
    return jsonify(jobs=[j for j in jobs.values() if j['state'] not in ('done','error','cancelled')])

@app.post('/api/gpu/jobs/<jid>/cancel')
def cancel_gpu(jid):
    if jid not in jobs:return jsonify(error='任务不存在'),404
    jobs[jid]['cancel_requested']=True;save_job(OUTPUT/jid,jobs[jid]);events[jid].set();return jsonify(ok=True)

@app.get('/api/gpu/jobs/<jid>/result')
def result_gpu(jid):
    job=jobs.get(jid)
    if not job or job['state']!='done':return jsonify(error='结果未完成'),409
    return jsonify(assemble(OUTPUT/jid,job['kind'],job['parameters']))

@app.get('/api/gpu/jobs/<jid>/download/<kind>')
def download_gpu(jid,kind):
    job=jobs.get(jid)
    if not job or job['state']!='done':return jsonify(error='结果未完成'),409
    result=assemble(OUTPUT/jid,job['kind'],job['parameters'])
    if kind=='npz':
        stream=io.BytesIO()
        extra={}
        if result.get('validation'):extra['validation_json']=json.dumps(result['validation'])
        if job['kind'] in ('invert','invert_tmm','invert_tmm_explore','invert_tmm_high_tilt','invert_unknown'):extra.update(observed_spectra=result['observed_spectra'],residual_spectra=result['residual_spectra'])
        np.savez_compressed(stream,wavelength_nm=result['wavelength_nm'],roi_spectra=[c['spectrum'] for c in result['roi_channels']],
                            roi_ids=[c['id'] for c in result['roi_channels']],roi_centers_um=[[c['x_um'],c['y_um']] for c in result['roi_channels']],parameters_json=json.dumps(result['parameters']),**extra)
        return Response(stream.getvalue(),mimetype='application/octet-stream',headers={'Content-Disposition':'attachment; filename="multi_roi.npz"'})
    if kind=='json':return Response(json.dumps(result,ensure_ascii=False),mimetype='application/json',headers={'Content-Disposition':'attachment; filename="result.json"'})
    if kind=='csv':
        stream=io.StringIO()
        if result.get('validation'):stream.write('# UNVERIFIED exploratory configuration; no CPU/GPU or convergence qualification\n')
        stream.write('wavelength_nm,'+','.join(c['id'] for c in result['roi_channels'])+'\n')
        np.savetxt(stream,np.column_stack([result['wavelength_nm'],*[c['spectrum'] for c in result['roi_channels']]]),delimiter=',',fmt='%.12g')
        return Response(stream.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename="spectrum.csv"'})
    return jsonify(error='未知格式'),400

@app.get('/api/gpu/verified-inverse')
def verified():
    result=assemble(ARCHIVE/'inverse_1686841','invert',BASELINE)
    result['warnings'].insert(0,'此为已完成GPU任务1686841的存档，不是当前表单新计算结果。')
    result['checks']['description']='已完成GPU反演1686841存档；已知膜层、无噪声；非当前表单新结果'
    return jsonify(result)

@app.get('/api/gpu/verified-tmm')
def verified_tmm():
    folder=ROOT/'work/04_results_and_datasets/tmm_only_1688228/gpu'
    if not (folder/'summary.json').exists():return jsonify(error='TMM存档未回收'),409
    result=assemble(folder,'invert_tmm',BASELINE)
    result['warnings'].insert(0,'此为已完成TMM-only任务1688228的GPU存档，不是当前表单新计算。')
    return jsonify(result)

# Persisted jobs can resume monitoring without submitting a duplicate Slurm job.
@app.get('/api/gpu/pilot-observations')
def pilot_observations():
    folder=ROOT/'work/04_results_and_datasets/multi_roi_unknown_film_1689113'
    result=assemble(folder,'invert_unknown',BASELINE)
    observed=result.pop('observed_spectra')
    for key in ['inverse_summary','residual_spectra','unknown_film_parameters','validation']:
        result.pop(key,None)
    generation=json.loads((ROOT/'work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/generation.json').read_text())
    p=dict(generation['configuration'],check_level='spectral')
    p.update(dict(zip(['gap_um','beta_x_deg','beta_y_deg'],generation['truth_parameters'])))
    result['parameters']=p
    result['spectrum']=observed[0]
    for i,c in enumerate(result['roi_channels']):
        c['spectrum']=observed[i]
        c['center_gap_um']=p['gap_um']+c['x_um']*np.tan(np.deg2rad(p['beta_x_deg']))+c['y_um']*np.tan(np.deg2rad(p['beta_y_deg']))
    result['checks']=dict(status='archived',description='原始空间观测；生成参数仅用于标识，不作为反演初值')
    result['warnings']=['载入的是原完整空间模型观测，不是TMM拟合预测。','反演只读取光谱；七个生成参数不作为初值。']
    result['task_kind']='pilot_observations'
    return jsonify(result)

@app.get('/api/gpu/verified-unknown')
def verified_unknown():
    folder=ROOT/'work/04_results_and_datasets/multi_roi_unknown_film_1689113'
    result=assemble(folder,'invert_unknown',BASELINE)
    result['warnings'].insert(0,'作业1689113历史验证算例，非当前表单重新计算；无噪声单例不代表实验精度。')
    return jsonify(result)

for folder in OUTPUT.glob('gpu_*'):
    if (folder/'job.json').is_file():
        job=json.loads((folder/'job.json').read_text(encoding='utf-8'));jobs[job['id']]=job;events[job['id']]=Event()
        if job.get('cancel_requested'):events[job['id']].set()
        if job['state'] not in ('done','error','cancelled') and os.environ.get('OPTICS_WEB_NO_RESUME')!='1':pool.submit(worker,folder,job)

if __name__=='__main__':app.run(host='127.0.0.1',port=8769,threaded=True,debug=False,use_reloader=False)
