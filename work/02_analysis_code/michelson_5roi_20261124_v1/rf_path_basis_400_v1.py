"""Save carrier-factored 13-path RF field basis for 400nm central source.
New output permits a path Gram; does not rerun historical convergence gates.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np,finufft
ROOT=Path(__file__).resolve().parents[3];B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';sys.path.insert(0,str(B/'code'));sys.path.insert(0,str(B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010'))
from source_bridge import build_equations
from model import base_cavity,mode_cavity,source_field
D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'rf_path_basis_400_01';O.mkdir(parents=True,exist_ok=False)
meta=json.loads((D/'field_400.000000.json').read_text(encoding='utf8'));cfg=json.loads((B/'code/config.json').read_text(encoding='utf8'));p=D/meta['file'];sha=hashlib.sha256(p.read_bytes()).hexdigest();assert sha==meta['sha256']
with np.load(p) as z:env=z['envelope'].copy()
with np.load(R/'rf_control_01/rf_return_central_400nm.npz') as z:old=z['field'].copy()
eq=build_equations(np,finufft,False);point=next(q for q in meta['source_tables']['5'] if q['id']=='2_2');base=base_cavity(eq,np,400.,meta['carrier'],cfg);ft=np.fft.fft2(env);paths=[];refs=[];phi=[];errs=[]
for pol in range(2):
 inc=source_field(np,base,ft,point,pol);c=mode_cavity(base,np,point['carrier'],inc);e=c.paths(returns=12);v=np.exp(1j*np.arange(13)*c.phi);total=np.einsum('j,jcyx->cyx',v,e);errs.append(float(np.linalg.norm(total-old[pol])/np.linalg.norm(old[pol])));paths.append(e);refs.append(-inc);phi.append(float(c.phi))
np.savez_compressed(O/'rf_path_basis.npz',paths=np.array(paths),ideal_reference=np.array(refs),phi=np.array(phi),x_m=base.x[0],y_m=base.y[:,0],carrier=np.array(point['carrier']))
r={'scope':'400nm center GH5 mode, two polarizations, 13 carrier-factored RF paths and PEC reference. Paths are same-mode coherent and source modes remain incoherent. Used only as new path basis; not convergence, fullband or physical sample/reference qualification.','input_sha256':sha,'paths_shape':list(np.array(paths).shape),'path_phase_rad':phi,'sum_vs_saved_total_relative_l2':errs,'output_sha256':hashlib.sha256((O/'rf_path_basis.npz').read_bytes()).hexdigest()}
(O/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
