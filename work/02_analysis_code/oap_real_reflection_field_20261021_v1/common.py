"""Independent real-reflection correction workspace and immutable provenance."""
from pathlib import Path
import datetime,hashlib,json,os
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets'/HERE.name
SOURCE=ROOT/'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/native_initial_01/400.000000nm_x/nominal.zmx'
OLD=ROOT/'work/02_analysis_code/commercial_optical_train_fullband_20261020_v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,ensure_ascii=False,allow_nan=False)
def state(**v):
    OUT.mkdir(exist_ok=True)
    tmp=OUT/'continuation.tmp';tmp.write_text(json.dumps({'time':datetime.datetime.now().astimezone().isoformat(),'pid':os.getpid(),**v},indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8');tmp.replace(OUT/'continuation.json')
