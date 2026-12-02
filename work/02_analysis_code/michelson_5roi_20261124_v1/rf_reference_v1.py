"""Independent ideal PEC reference at RF lower glass-side plane.
Reference replaces sample at that plane, not real reference hardware.
"""
import sys,json,hashlib,argparse
from pathlib import Path
import numpy as np,finufft
ROOT=Path(__file__).resolve().parents[3];B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';sys.path.insert(0,str(B/'code'));sys.path.insert(0,str(B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010'))
from source_bridge import build_equations
from model import base_cavity,source_field
D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--mode',default='2_2');p.add_argument('--run',required=True);args=p.parse_args();O=R/args.run;O.mkdir(parents=True,exist_ok=False)
meta=json.loads((D/f'field_{args.wavelength:.6f}.json').read_text(encoding='utf8'));cfg=json.loads((B/'code/config.json').read_text(encoding='utf8'));path=D/meta['file'];digest=hashlib.sha256(path.read_bytes()).hexdigest();assert digest==meta['sha256']
with np.load(path) as z:env=z['envelope'].copy()
eq=build_equations(np,finufft,False);point=next(q for q in meta['source_tables']['5'] if q['id']==args.mode);base=base_cavity(eq,np,args.wavelength,meta['carrier'],cfg);ft=np.fft.fft2(env);E=np.stack([-source_field(np,base,ft,point,i) for i in range(2)]);assert np.isfinite(E).all()
np.savez_compressed(O/'rf_return_central_400nm.npz',field=E,x_m=base.x[0],y_m=base.y[:,0],carrier=np.array(point['carrier']),wavelength_nm=args.wavelength)
r={'scope':'Nominal independent ideal PEC reference replacing sample at RF glass-side lower plane, tangential reflected E=-incident; no real reference material, coating, RF feedback or measurement. Polarizations independent.','wavelength_nm':args.wavelength,'source_id':args.mode,'input_sha256':digest,'mode_weight_each_polarization':float(point['weight']*.5),'output_sha256':hashlib.sha256((O/'rf_return_central_400nm.npz').read_bytes()).hexdigest()}
(O/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
