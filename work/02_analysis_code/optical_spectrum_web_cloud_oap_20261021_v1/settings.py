"""Fixed corrected-OAP contract; no browser-provided paths, hosts or commands."""
from pathlib import Path
import datetime,hashlib,json,math,time,uuid
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets'/HERE.name
PRIOR=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1'
VERSION='cloud-oap8769-20261021-v1'
REMOTE='/mnt/stack_simu_data/STACK_simu/web_oap8769_20261021_v1'
BASE_REMOTE='/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1'
PYTHON='/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5/.venv_gpu_v2/bin/python'
DISK_UUID='f6a39a1f-2c71-43c1-af42-23c865183f5d'
GPU_UUID='GPU-02ebce16-ed3c-d8c7-f158-7ba133a7b389'
SSH=['ssh','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','GPU-cloud4090']
SCP=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8']
DEFAULT=dict(mode='spatial',gap_um=100.,hsq_nm=30.,pss_nm=10.,soc_nm=40.,tio2_nm=40.,theta_deg=.1,
 beta_x_deg=.0008,beta_y_deg=.0006,beam_mm=1.,profile='hard',roi_um=200.,roi_x_um=0.,roi_y_um=0.,na=.0125,focus_um=0.,
 roi_layout='cross5',roi_baseline_um=500.,grid=512,window_mm=1.6,pupil_radial=128,pupil_azimuthal=512,
 roi_radial=24,roi_azimuthal=96,node_step_nm=5.,check_level='spectral',output_step_nm=.02,start_nm=200.,stop_nm=600.,ils_nm=.02)
BOUNDS={'gap_um':(95,105),'beta_x_deg':(-.05,.05),'beta_y_deg':(-.05,.05),
        'hsq_nm':(20,40),'pss_nm':(1,20),'soc_nm':(30,50),'tio2_nm':(30,50),'start_nm':(200,598),'stop_nm':(202,600)}
CHANNELS=['C','X-','X+','Y-','Y+'];CENTERS=[[0,0],[-250,0],[250,0],[0,-250],[0,250]]
NAMES=['L_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm']
INVERSE_BOUNDS=[[95.,105.],[-.05,.05],[-.05,.05],[20.,40.],[1.,20.],[30.,50.],[30.,50.]]
def validate_bounds(value=None):
    if value is None:value=dict(zip(NAMES,INVERSE_BOUNDS))
    if not isinstance(value,dict) or set(value)!=set(NAMES):raise ValueError('反演范围须包含全部七参数，不能缺失或含额外字段')
    pairs=[]
    for name in NAMES:
        v=value[name]
        if not isinstance(v,(list,tuple)) or len(v)!=2 or any(isinstance(x,bool) for x in v):raise ValueError(name+'须为上下限二元组')
        try:lo,hi=map(float,v)
        except (ValueError,TypeError):raise ValueError(name+'范围须为有限数值')
        if not math.isfinite(lo) or not math.isfinite(hi) or not lo<hi:raise ValueError(name+'必须满足有限下限<上限')
        if name=='L_um' and not (0<lo<hi<=1000):raise ValueError('腔长范围须在(0,1000]μm')
        if name.startswith('beta') and not (-.2<=lo<hi<=.2):raise ValueError('近似反演倾角计算范围限制为各±0.2°，扩展并非精度认证')
        if name.endswith('_nm') and not (0<=lo<hi<=1000):raise ValueError('膜厚计算范围须在0至1000nm')
        pairs.append([lo,hi])
    max_slope=sum(math.tan(math.radians(max(abs(a),abs(b)))) for a,b in pairs[1:3])
    if pairs[0][0]-350*max_slope<=0:raise ValueError('候选范围会导致ROI范围内出现非正空气间隙')
    return dict(zip(NAMES,pairs))
WARNINGS=['修正OAP原生光场 + 名义EQ99X有限源；非真实镀膜或整机认证。',
 '3%仅为工程继续门；原严格光场采样、窗口及有限源积分资格仍未通过。',
 '原生光场作为已保存输入；修改腔/膜参数会重新计算对应空间传播，不复用旧拟合初值。']
def now():return datetime.datetime.now().astimezone().isoformat()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2,allow_nan=False)
def state(p,v):
    p=Path(p);tmp=p.with_name(p.name+'.'+uuid.uuid4().hex+'.tmp')
    tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    for retry in range(20):
        try:tmp.replace(p);return
        except PermissionError:
            if retry==19:raise
            time.sleep(.05)
def validate(payload):
    if not isinstance(payload,dict) or set(payload)-set(DEFAULT):raise ValueError('参数对象或字段不合法')
    p={**DEFAULT,**payload}
    for k,(lo,hi) in BOUNDS.items():
        if isinstance(p[k],bool):raise ValueError(k+'必须为数值')
        try:p[k]=float(p[k])
        except (TypeError,ValueError):raise ValueError(k+'必须为数值')
        if not math.isfinite(p[k]) or not lo<=p[k]<=hi:raise ValueError(f'{k}范围为{lo}至{hi}')
    for k,v in DEFAULT.items():
        if k not in BOUNDS and (isinstance(p[k],bool) or p[k]!=v):raise ValueError(k+'绑定当前原生光场/仪器，不能静默修改')
    if p['stop_nm']-p['start_nm']<2:raise ValueError('波段至少2nm')
    if any(abs((p[k]-200)/.02-round((p[k]-200)/.02))>1e-7 for k in ('start_nm','stop_nm')):raise ValueError('波段端点须落在0.02nm原采样网格')
    return p
