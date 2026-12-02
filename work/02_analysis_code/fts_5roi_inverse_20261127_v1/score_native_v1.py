"""Post-seal independent scoring of original-blind derived native and FTS fits."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
native=Path(sys.argv[1]);finite=Path(sys.argv[2]);out=Path(sys.argv[3]);assert not out.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(native)=='05474225c39fed53ef03210fe8be7ea48e9752e926c8f14951722010b27d3d7f';assert sha(finite)=='fc903146a08395a5406fb493146c082e36d19cead21a3898fed7c0c7f436a68e'
root=Path(r'D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu');truth_file=root/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/code/config.json';case=json.loads(truth_file.read_text())['case'];truth=np.array([case['gap_um'],case['beta_x_deg'],case['beta_y_deg'],*case['film_nm']]);a=json.loads(native.read_text());b=json.loads(finite.read_text());choices={r['name']:r['parameters'] for r in a['results']};choices['finite_2x_trim']=b['updated']['parameters'];result={'truth':truth.tolist(),'order':['L_um','beta_x_deg','beta_y_deg','HSQ_nm','PSS_nm','SOC_nm','TiO2_nm'],'native_sha256':sha(native),'finite_sha256':sha(finite),'truth_source_sha256':sha(truth_file),'comparisons':{name:{'estimate':p,'signed_error':(np.array(p)-truth).tolist(),'absolute_error':abs(np.array(p)-truth).tolist()} for name,p in choices.items()}};out.write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
