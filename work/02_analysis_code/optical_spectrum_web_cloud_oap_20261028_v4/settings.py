"""Editable v4 parameter contract; native source grid remains hash-bound."""
from pathlib import Path
import datetime,hashlib,json,math,time,uuid
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets'/HERE.name
PRIOR=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1'
VERSION='cloud-oap8769-20261028-v4'
REMOTE='/mnt/stack_simu_data/STACK_simu/web_oap8769_20261028_v4'
BASE_REMOTE='/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1'
PYTHON='/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5/.venv_gpu_v2/bin/python'
DISK_UUID='f6a39a1f-2c71-43c1-af42-23c865183f5d'
GPU_UUID='GPU-02ebce16-ed3c-d8c7-f158-7ba133a7b389'
SSH=['ssh','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','GPU-cloud4090']
SCP=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8']
DEFAULT=dict(mode='spatial',gap_um=100.,hsq_nm=30.,pss_nm=10.,soc_nm=40.,tio2_nm=40.,theta_deg=.1,
 beta_x_deg=.0008,beta_y_deg=.0006,roi_um=200.,roi_C_x_um=0.,roi_C_y_um=0.,roi_L_x_um=-250.,roi_L_y_um=0.,
 roi_R_x_um=250.,roi_R_y_um=0.,roi_D_x_um=0.,roi_D_y_um=-250.,roi_U_x_um=0.,roi_U_y_um=250.,na=.0125,focus_um=0.,
 grid=512,window_mm=1.6,pupil_radial=128,pupil_azimuthal=512,roi_radial=24,roi_azimuthal=96,
 source_order=5,source_fwhm_x_um=100.,source_fwhm_y_um=180.,node_step_nm=5.,output_step_nm=.02,
 start_nm=200.,stop_nm=600.,ils_nm=.02)
FIXED_INPUTS={'grid':512,'window_mm':1.6}
BOUNDS={'gap_um':(95,105),'beta_x_deg':(-.05,.05),'beta_y_deg':(-.05,.05),
 'hsq_nm':(20,40),'pss_nm':(1,20),'soc_nm':(30,50),'tio2_nm':(30,50),
 'theta_deg':(0,.2),'roi_um':(50,400),'roi_C_x_um':(-800,800),'roi_C_y_um':(-800,800),
 'roi_L_x_um':(-800,800),'roi_L_y_um':(-800,800),'roi_R_x_um':(-800,800),'roi_R_y_um':(-800,800),
 'roi_D_x_um':(-800,800),'roi_D_y_um':(-800,800),'roi_U_x_um':(-800,800),'roi_U_y_um':(-800,800),'na':(.0003,.0125),'focus_um':(-100,100),
 'source_fwhm_x_um':(10,500),'source_fwhm_y_um':(10,500),'start_nm':(200,598),'stop_nm':(202,600),'ils_nm':(.005,.1)}
CHANNELS=['C','X-','X+','Y-','Y+'];NAMES=['L_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm']
INVERSE_BOUNDS=[[95.,105.],[-.05,.05],[-.05,.05],[20.,40.],[1.,20.],[30.,50.],[30.,50.]]
INVERSE_DEFAULTS={'seed':2026102101,'population':56,'generations':40,'local_nfev':100}
UNUSED_FIXED={'mode':'spatial','profile':'hard','roi_layout':'cross5','beam_mm':1.,'check_level':'spectral'}
CHOICES={'pupil_radial':(16,32,64,128,256),'pupil_azimuthal':(64,128,256,512,1024),
 'roi_radial':(12,24,48),'roi_azimuthal':(48,96,192),'source_order':(3,5,7),'node_step_nm':(5.,10.,20.),
 'output_step_nm':(.01,.02,.04,.08)}
WARNINGS=['修正OAP原生光场 + 名义EQ99X有限源；非真实镀膜或整机认证。',
 '3%仅为工程继续门；原严格光场采样、窗口及有限源积分资格仍未通过。',
 '七参数M0反演为固定近似模型；改变前向源、NA、面积分或ILS后不保证模型匹配。',
 '空间网格512×512和1.6mm视场由当前原生光场文件固定；变更需相匹配的原生场数据包。']
def now():return datetime.datetime.now().astimezone().isoformat()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):
 with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2,allow_nan=False)
def state(p,v):
 p=Path(p);tmp=p.with_name(p.name+'.'+uuid.uuid4().hex+'.tmp');tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
 for retry in range(20):
  try:tmp.replace(p);return
  except PermissionError:
   if retry==19:raise
   time.sleep(.05)
def roi_centers(p):
 return [[p[f'roi_{key}_x_um'],p[f'roi_{key}_y_um']] for key in ('C','L','R','D','U')]
def validate(payload):
 if not isinstance(payload,dict) or set(payload)-set(DEFAULT):raise ValueError('参数对象或字段不合法')
 p={**DEFAULT,**payload}
 for k,v in FIXED_INPUTS.items():
  if p[k]!=v:raise ValueError(f'{k}固定为{v}：当前绑定的原生光场是512×512、1.6mm；请先提供匹配的原生光场数据包')
 for k,v in UNUSED_FIXED.items():
  if p.get(k,v)!=v:raise ValueError(f'{k}不是当前光场的独立自由参数；不可静默修改')
 for k,(lo,hi) in BOUNDS.items():
  if isinstance(p[k],bool):raise ValueError(k+'必须为数值')
  try:p[k]=float(p[k])
  except (TypeError,ValueError):raise ValueError(k+'必须为数值')
  if not math.isfinite(p[k]) or not lo<=p[k]<=hi:raise ValueError(f'{k}范围为{lo}至{hi}')
 for k,choices in CHOICES.items():
  raw=p[k]
  try:number=float(raw)
  except (TypeError,ValueError):raise ValueError(k+'选项无效')
  if isinstance(raw,bool) or not math.isfinite(number):raise ValueError(k+'选项无效')
  if k in ('node_step_nm','output_step_nm'):
   p[k]=number
  else:
   if not number.is_integer():raise ValueError(k+'必须是整数选项')
   p[k]=int(number)
  if p[k] not in choices:raise ValueError(k+'只能选择'+', '.join(map(str,choices)))
 if p['stop_nm']-p['start_nm']<2:raise ValueError('波段至少2nm')
 if any(abs((p[k]-200)/.02-round((p[k]-200)/.02))>1e-7 for k in ('start_nm','stop_nm')):raise ValueError('波段端点须落在0.02nm仪器采样网格')
 if any(abs((p[k]-200)/p['output_step_nm']-round((p[k]-200)/p['output_step_nm']))>1e-7 for k in ('start_nm','stop_nm')):raise ValueError('波段端点须与输出采样间隔对齐')
 centers=roi_centers(p);radius=p['roi_um']/2
 if any(abs(x)+radius>800 or abs(y)+radius>800 for x,y in centers):raise ValueError('每个ROI必须完全落在当前1.6mm原生场窗口内')
 if p['pupil_radial']*p['pupil_azimuthal']>131072:raise ValueError('瞳面积分点数超过单GPU安全上限131072')
 if p['roi_radial']*p['roi_azimuthal']>9216:raise ValueError('ROI面积分点数超过单GPU安全上限9216')
 if p['stop_nm']-p['start_nm']>4 and (p['source_order']*p['source_order']>49):raise ValueError('source order超限')
 max_delta=max(abs(x)*math.tan(math.radians(abs(p['beta_x_deg'])))+abs(y)*math.tan(math.radians(abs(p['beta_y_deg']))) for x,y in centers)
 if p['gap_um']-max_delta<=0:raise ValueError('倾角、ROI坐标和腔长组合会产生非正ROI间隙')
 return p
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
def validate_inverse_options(value=None):
 v={**INVERSE_DEFAULTS,**(value or {})}
 if set(v)!=set(INVERSE_DEFAULTS):raise ValueError('反演优化设置字段不完整或多余')
 for k,lo,hi in (('seed',0,2**32-1),('population',24,256),('generations',1,200),('local_nfev',1,2000)):
  x=v[k]
  if isinstance(x,bool) or int(x)!=x or not lo<=int(x)<=hi:raise ValueError(f'{k}须为{lo}至{hi}的整数')
  v[k]=int(x)
 return v
