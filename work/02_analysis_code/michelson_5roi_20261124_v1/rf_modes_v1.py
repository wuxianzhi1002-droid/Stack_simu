"""One 400 nm central-source, dual-pol RF return-field interface control."""
import sys,json,hashlib,argparse
from pathlib import Path
import numpy as np
import finufft
ROOT=Path(__file__).resolve().parents[3]
BUNDLE=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle'
sys.path.insert(0,str(BUNDLE/'code'))
sys.path.insert(0,str(BUNDLE/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010'))
from source_bridge import build_equations
from model import base_cavity,mode_cavity,source_field
DATA=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
arg=argparse.ArgumentParser();arg.add_argument('--wavelength',type=float,required=True);arg.add_argument('--mode',default='2_2');arg.add_argument('--run',required=True);args=arg.parse_args()
OUT=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1'/args.run
OUT.mkdir(parents=True,exist_ok=False)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
meta=json.loads((DATA/f'field_{args.wavelength:.6f}.json').read_text(encoding='utf-8'))
cfg=json.loads((BUNDLE/'code/config.json').read_text(encoding='utf-8'))
assert sha(DATA/meta['file'])==meta['sha256']
with np.load(DATA/meta['file']) as z: env=z['envelope'].copy()
eq=build_equations(np,finufft,False)
point=next(x for x in meta['source_tables']['5'] if x['id']==args.mode)
base=base_cavity(eq,np,args.wavelength,meta['carrier'],cfg); fft=np.fft.fft2(env); fields=[]; checks=[]
for pol in range(2):
 incident=source_field(np,base,fft,point,pol); cavity=mode_cavity(base,np,point['carrier'],incident)
 paths=cavity.paths(returns=12); phases=np.exp(1j*np.arange(13)*cavity.phi)
 total=np.einsum('j,jcyx->cyx',phases,paths)
 assert paths.shape==(13,2,512,512) and np.isfinite(total).all()
 fields.append(total);checks.append({'polarization':pol,'paths':len(paths),'central_phase_rad':float(cavity.phi),'incident_square_sum':float(np.sum(abs(incident)**2)),'coherent_return_square_sum':float(np.sum(abs(total)**2)),'weight':float(point['weight']*cfg['source']['polarization_probabilities'][pol])})
np.savez_compressed(OUT/'rf_return_central_400nm.npz',field=np.array(fields),x_m=base.x[0],y_m=base.y[:,0],carrier=np.array(point['carrier']),wavelength_nm=args.wavelength)
report={'scope':'Specified wavelength and GH5 source point, two independent incident polarizations, coherent sum of 13 RF paths. Tangential E at RF interface in old model only; not P0, not flux, not all modes, not scientific validation.', 'input_sha256':meta['sha256'],'wavelength_nm':args.wavelength,'source_id':point['id'],'checks':checks,'output_sha256':sha(OUT/'rf_return_central_400nm.npz'),'return_frame_warning':'Propagation is toward the source; the forward RF coordinate is retained pending explicit outgoing right-handed mapping.'}
(OUT/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(report,indent=2))
