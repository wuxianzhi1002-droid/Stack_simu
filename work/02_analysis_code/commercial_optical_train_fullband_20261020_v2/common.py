from pathlib import Path
import hashlib,json,sys
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];ANALYSIS=ROOT/'work/02_analysis_code'
V1=ANALYSIS/'commercial_optical_train_fullband_20261020_v1';sys.path.insert(0,str(V1))
CONFIG=json.loads((HERE/'config.json').read_text(encoding='utf-8'))
ALIGN=json.loads((ROOT/'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v1/ray_audit_02/ray_report.json').read_text(encoding='utf-8'))['alignment']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2,allow_nan=False)
def update(p,v):
    q=Path(p).with_suffix('.tmp');q.write_text(json.dumps(v,indent=2,allow_nan=False),encoding='utf-8');q.replace(p)
def knots():
    lo,hi=CONFIG['native_support_nm'];return np.unique(np.r_[np.arange(lo,hi,CONFIG['native_knots_step_nm']),hi,200.,400.,600.])
def all_waves():return np.unique(np.r_[knots(),CONFIG['native_holdout_nm']])
