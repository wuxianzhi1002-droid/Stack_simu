from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import numpy as np,json,sys,csv
P=Path(__file__).resolve().parent;S=P.parent/'stage3';root=P.parents[3];sys.path.insert(0,str(root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1'));from extract_spectrum_v7 import extract_spectrum
N=2048;power=np.zeros(N*N);e=np.zeros(N*N);metas=[]
for m in range(44,132):
 z=np.load(P/f'order_{m:03d}_g64_science_v1.npz');idx=z['pixel_id'];power[idx]+=z['pixel_power_W'];e[idx]+=z['expected_electrons'];metas.append(json.loads((P/f'order_{m:03d}_g64_science_v1.json').read_text()))
adu=(e+.002)/2+100;np.savez_compressed(P/'science_ccd_stage4_v1.npz',pixel_power_W=power.reshape(N,N),expected_electrons=e.reshape(N,N),expected_ADU=adu.reshape(N,N));read=(adu-100)*2-.002;settings=json.loads((S/'settings_v1.json').read_text());z=np.load(S/'comsol_pixel_transfer_v1.npz');cal={k:z[k] for k in z.files};z=np.load(S/'flat_response_v1.npz');flat={k:z[k] for k in z.files};r=extract_spectrum(read.reshape(N,N),cal,flat,settings);lam=200+(np.arange(40000)+.5)*.01
with (P/'recovered_spectrum_stage4_v1.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.writer(f);w.writerow(['lambda_nm','bin_lo_nm','bin_hi_nm','power_W_per_nm','bin_power_W','valid']);w.writerows(zip(lam,lam-.005,lam+.005,r['power_W_per_nm'],r['power_bin_W'],r['valid'].astype(int)))
(P/'forward_budget_stage4_v1.json').write_text(json.dumps({'input_W':sum(x['input_W'] for x in metas),'eta_output_W':sum(x['eta_output_W'] for x in metas),'deposited_W':sum(x['deposited_W'] for x in metas),'expected_electrons':float(e.sum()),'total_ADU':float(adu.sum()),'continuum_samples_and_gauss_nodes':sum(x['samples'] for x in metas),'line_nodes':sum(x['line_nodes'] for x in metas),'orders':metas},indent=2));(P/'extraction_stage4_v1.json').write_text(json.dumps({'valid_bins':int(r['valid'].sum()),'total_power_W':float(np.nansum(r['power_bin_W'])),'underflow_e':r['underflow_e'],'overflow_e':r['overflow_e'],'interface':'blind: CCD, phase3 COMSOL calibration/transfer, independent flat response, settings'},indent=2));print('science frame and blind extraction complete',flush=True)
