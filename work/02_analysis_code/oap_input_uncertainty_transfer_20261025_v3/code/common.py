"""Explicit independent corrected-OAP engineering run; never overwrite old outputs."""
from pathlib import Path
import datetime,hashlib,json,os
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets'/HERE.name
PRIOR=ROOT/'work/02_analysis_code/commercial_optical_train_cloud_20261020_v5'
REMOTE='/mnt/stack_simu_data/STACK_simu/'+HERE.name
MODEL=ROOT/'work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx'
MODEL_SHA='1f5f50d90fe26dcc90253b4a5b7c08908718891e5a14ca872a1e2d572c08eebc'
SSH=['ssh','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','GPU-cloud4090']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2,allow_nan=False)
def state(p,v):
    p=Path(p);t=p.with_suffix('.tmp');t.write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');t.replace(p)
def now():return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
