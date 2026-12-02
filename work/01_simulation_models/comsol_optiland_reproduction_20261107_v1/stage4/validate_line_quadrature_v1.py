from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import json,numpy as np,sys
P=Path(__file__).resolve().parent;root=P.parents[3];old=root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';sys.path.insert(0,str(old));from extract_spectrum_v7 import extract_flat_response,extract_spectrum
state=json.loads((P/'stage4_state_v1.json').read_text());n=2048*2048;delta=np.zeros(n)
for m in state['affected_orders']:
 for g,sgn in [(64,-1),(128,1)]:
  z=np.load(P/f'order_{m:03d}_g{g}_lines_v1.npz');np.add.at(delta,z['pixel_id'],sgn*z['expected_electrons'])
science=np.load(P/'science_ccd_stage4_v1.npz')['expected_electrons'].ravel()+delta;flat=np.load(P.parent/'stage3/flat_frame_v1.npz')['expected_electrons'];windows=json.loads((P/'fine_windows_v1.json').read_text());rows=[]
for w in windows:
 tag=f"comsol_window{w['id']:02d}_step0010_v1";z=np.load(P/(tag+'_transfer.npz'));cal={k:z[k] for k in z.files};lo=w['lo_nm'];step=.001;nb=round((w['hi_nm']-lo)/step);settings={'pixel_count':2048,'pixel_pitch_mm':.0135,'lambda_min_nm':lo,'delta_lambda_nm':step,'n_lambda_bins':nb,'science_exposure_s':.1,'flat_exposure_s':.1,'flat_W_per_nm':1e-12,'minimum_response_e_per_J':0.,'dark_e_per_pixel_s':.02,'read_noise_e_rms':3.};r=extract_spectrum(science.reshape(2048,2048),cal,extract_flat_response(flat,cal,settings),settings);oldr=np.load(P/(tag+'.npz'));diff=r['power_W_per_nm']-oldr['power_W_per_nm'];vals=oldr['power_W_per_nm'];rows.append({'window':w['id'],'max_abs_W_per_nm':float(np.nanmax(abs(diff))),'profile_l1_relative':float(np.nansum(abs(diff))/np.nansum(abs(vals))),'integrated_difference_W':float(np.nansum(diff)*step)});np.savez_compressed(P/f"comsol_window{w['id']:02d}_step0010_gauss128_v1.npz",lambda_nm=oldr['lambda_nm'],power_W_per_nm=r['power_W_per_nm'],valid=r['valid'])
(P/'line_gauss_extraction_convergence_v1.json').write_text(json.dumps({'windows':rows,'max_profile_l1_relative':max(r['profile_l1_relative'] for r in rows),'max_absolute_difference_W_per_nm':max(r['max_abs_W_per_nm'] for r in rows),'note':'Same frozen continuum frame, subtract g64 line frame and add g128 line frame; identical transfer and independent flat.'},indent=2));print(json.dumps(rows,indent=2))
