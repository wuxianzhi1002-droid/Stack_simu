"""8769 cloud-only corrected-OAP generation and configurable blind inversion."""
import io,json,time,uuid
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import numpy as np
from flask import Flask,request,jsonify,Response,send_from_directory
from settings import *
from results import observation,read_upload,reference
from bridge import worker
from ops import control
app=Flask(__name__,static_folder=str(HERE/'static'));app.config['MAX_CONTENT_LENGTH']=24_000_000
OUT.mkdir(parents=True,exist_ok=True);pool=ThreadPoolExecutor(max_workers=1);lock=Lock();jobs={}
TERMINAL={'done','error','cancelled'}
def update(job,**kw):
    with lock:job.update(kw);state(OUT/job['id']/'job.json',job)
def ensure_ready():
    if not control('status','cloud_'+'0'*32).get('release_ready'):raise ValueError('云端新内核尚未完成GPU核对；保留已有排队测试，不提交重复任务')
def create(kind,p=None,pair=None,bounds=None,inverse_options=None):
    ensure_ready()
    with lock:
        if any(j['state'] not in TERMINAL for j in jobs.values()):raise ValueError('已有云任务或状态未知任务，不能重复提交')
        jid='cloud_'+uuid.uuid4().hex;folder=OUT/jid;folder.mkdir()
        req={'kind':kind,'kernel_version':VERSION,'created':now()}
        if kind=='simulate':req['parameters']=p
        else:
            req['inverse_bounds']=validate_bounds(bounds)
            req['inverse_options']=validate_inverse_options(inverse_options)
            np.savez_compressed(folder/'observations.npz',wavelength_nm=pair['wavelength_nm'],spectra=pair['spectra'],
                roi_centers_um=pair['roi_centers_um'],roi_diameter_um=pair['roi_diameter_um'],na=pair['na'])
            req['observation_sha256']=sha(folder/'observations.npz')
        save(folder/'request.json',req)
        job={'id':jid,'kind':kind,'state':'submitting','message':'准备云任务','progress':0,'created':now(),'created_epoch':time.time(),
             'launch_attempted':False,'kernel_version':VERSION,'inverse_bounds':req.get('inverse_bounds'),'parameters':p}
        save(folder/'job.json',job);jobs[jid]=job
    pool.submit(worker,folder,job,lambda **kw:update(job,**kw));return jsonify(id=jid),202
@app.before_request
def local_only():
    if request.host.split(':')[0] not in ('127.0.0.1','localhost'):return jsonify(error='仅接受本机访问'),403
    if request.method=='POST' and request.headers.get('Origin') not in (None,request.host_url.rstrip('/')):return jsonify(error='拒绝跨站写入'),403
@app.errorhandler(ValueError)
@app.errorhandler(KeyError)
@app.errorhandler(TypeError)
def invalid(exc):return jsonify(error=str(exc)),400
@app.get('/')
def index():return send_from_directory(HERE/'static','index.html')
@lru_cache(maxsize=1)
def plotly():
    from plotly.offline import get_plotlyjs
    return get_plotlyjs()
@app.get('/assets/plotly.js')
def assets():return Response(plotly(),mimetype='application/javascript')
@app.get('/api/defaults')
def defaults():return jsonify(DEFAULT)
@app.get('/api/status')
def status():return jsonify(kernel_version=VERSION,execution_backend='GPU-cloud4090',cpu_fallback=False,legacy_cluster_enabled=False)
@app.get('/api/gpu/resource-policy')
def policy():return jsonify(kernel_version=VERSION,host_alias='GPU-cloud4090',GPU='RTX4090',single_gpu=True,
  task_walltime_seconds=3500,monitor_limit_seconds=3600,ssh_timeout_seconds=30,cpu_fallback=False,
  unknown_is_queued=False,old_cluster_submission=False,local_archive_required=True)
@app.get('/api/gpu/readiness')
def readiness():
    return jsonify(ready=bool(control('status','cloud_'+'0'*32).get('release_ready')))
@app.get('/api/inverse/contract')
def inverse_contract():return jsonify(parameter_names=NAMES,default_bounds=dict(zip(NAMES,INVERSE_BOUNDS)),
  editable=True,optimizer_defaults=INVERSE_DEFAULTS,optimizer_limits={'population':[24,256],'generations':[1,200],'local_nfev':[1,2000],'seed':[0,4294967295]},profile_points=501,
  limits='搜索范围和有限计算预算可改；拓宽范围或增加预算不代表精度、收敛或唯一性认证。')
@app.get('/api/reference')
def historical_reference():return jsonify(reference())
@app.post('/api/gpu/jobs')
def post_job():
    body=request.get_json();kind=body.get('kind','simulate')
    if kind in ('simulate','simulate_explore'):return create('simulate',validate(body['parameters']))
    if kind=='invert_unknown':return create(kind,pair=observation(body['observations']),bounds=body.get('inverse_bounds'),inverse_options=body.get('inverse_options'))
    raise ValueError('旧理想入射/旧集群任务类型已停用；当前仅支持修正OAP生成和七参数近似反演')
@app.post('/api/jobs')
def no_cpu():return jsonify(error='旧本地/理想入射生成内核已停用，请使用云OAP任务接口'),410
@app.post('/api/gpu/upload-inverse')
def upload():
    return create('invert_unknown',pair=read_upload(request.files['file'].read()),bounds=json.loads(request.form.get('inverse_bounds','null')),
        inverse_options=json.loads(request.form.get('inverse_options','null')))
@app.get('/api/gpu/jobs/<jid>')
def job_status(jid):
    if jid not in jobs:return jsonify(error='未知本地任务'),404
    with lock:return jsonify(jobs[jid])
@app.get('/api/gpu/active')
def active():return jsonify(jobs=[j for j in jobs.values() if j['state'] not in TERMINAL])
@app.get('/api/jobs/history')
def history():return jsonify(jobs=list(jobs.values()))
@app.post('/api/gpu/jobs/<jid>/cancel')
def cancel(jid):
    if jid not in jobs:raise ValueError('未知本地任务')
    if jobs[jid]['state'] in TERMINAL:raise ValueError('任务已经结束')
    answer=control('cancel',jid);update(jobs[jid],cancel_requested=True,message='已提交取消标记，等待当前计算单元结束')
    return jsonify(answer)
def get_result(jid):
    if jid=='reference':return reference()
    if jid not in jobs or jobs[jid]['state']!='done':raise ValueError('结果未完成或尚未回收到本地')
    return json.loads((OUT/jid/'result.json').read_text(encoding='utf-8'))
@app.get('/api/gpu/jobs/<jid>/result')
def job_result(jid):return jsonify(get_result(jid))
@app.get('/api/gpu/jobs/<jid>/download/<kind>')
def download(jid,kind):
    r=get_result(jid)
    if kind=='json':data=json.dumps(r,ensure_ascii=False);mime='application/json';suffix='json'
    elif kind=='csv':
        f=io.StringIO();f.write('# Engineering corrected OAP; unverified convergence; not apparatus accuracy\n')
        np.savetxt(f,np.column_stack([r['wavelength_nm'],*[c['spectrum'] for c in r['roi_channels']]]),delimiter=',',header='wavelength_nm,'+','.join(CHANNELS),comments='');data=f.getvalue();mime='text/csv';suffix='csv'
    elif kind=='npz':
        f=io.BytesIO();extra={}
        if 'inverse_summary' in r:extra.update(observed_spectra=r['observed_spectra'],residual_spectra=r['residual_spectra'])
        np.savez_compressed(f,wavelength_nm=r['wavelength_nm'],roi_spectra=[c['spectrum'] for c in r['roi_channels']],roi_ids=[c['id'] for c in r['roi_channels']],roi_centers_um=[[c['x_um'],c['y_um']] for c in r['roi_channels']],
             roi_diameter_um=r['roi_channels'][0]['diameter_um'],na=r['parameters'].get('na',.0125),
             parameters_json=json.dumps(r['parameters']),validation_json=json.dumps(r['validation']),**extra)
        data=f.getvalue();mime='application/octet-stream';suffix='npz'
    else:raise ValueError('未知下载格式')
    return Response(data,mimetype=mime,headers={'Content-Disposition':f'attachment; filename="oap_spectrum.{suffix}"'})
for folder in OUT.glob('cloud_*'):
    if not (folder/'job.json').exists():continue
    job=json.loads((folder/'job.json').read_text(encoding='utf-8'));jobs[job['id']]=job
    if job['state'] not in TERMINAL:
        if job.get('launch_attempted'):pool.submit(worker,folder,job,lambda job=job,**kw:update(job,**kw),False)
        else:update(job,state='error',message='服务重启前尚未确认提交；不自动补提，保留本地请求')
if __name__=='__main__':app.run(host='127.0.0.1',port=8769,threaded=True,debug=False,use_reloader=False)
