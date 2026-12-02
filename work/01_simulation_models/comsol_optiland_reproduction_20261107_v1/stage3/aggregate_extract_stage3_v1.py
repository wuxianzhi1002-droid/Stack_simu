from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import json,csv,sys,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;S=P.parent/'stage2';root=P.parents[3];sys.path.insert(0,str(root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1'))
from extract_spectrum_v7 import extract_flat_response,extract_spectrum
N=2048;S0=1.2018309886183792e-12;T=.1;GAIN=2.;BIAS=100.;DARK=.02;pitch=.0135
settings=json.loads((P/'settings_v1.json').read_text());z=np.load(P/'comsol_pixel_transfer_v1.npz');cal={k:z[k] for k in z.files};owner=cal['owner'].ravel();power=np.zeros((2,N*N));e=np.zeros((2,N*N));flat=np.zeros(N*N);summ=[];wrong=[]
for m in range(44,132):
 tag='v2' if m in (44,45) else 'v1';f=P/f'forward_order_{m:03d}_{tag}.npz';j=P/f'forward_order_{m:03d}_{tag}.json';meta=json.loads(j.read_text());assert hashlib.sha256(f.read_bytes()).hexdigest()==meta['output_sha256'];z=np.load(f);idx=z['pixel_id'];power[0,idx]+=z['coarse_power_W'];power[1,idx]+=z['fine_power_W'];e[0,idx]+=z['coarse_electrons'];e[1,idx]+=z['fine_electrons'];fz=np.load(P/f'independent_flat_order_{m:03d}_v1.npz');fm=json.loads((P/f'independent_flat_order_{m:03d}_v1.json').read_text());assert hashlib.sha256((P/f'independent_flat_order_{m:03d}_v1.npz').read_bytes()).hexdigest()==fm['sha256'];flat[fz['pixel_id']]+=fz['expected_electrons'];summ.append(meta);wrong.append({'order':m,'unassigned_e':float(z['fine_electrons'][owner[idx]<0].sum()),'other_order_e':float(z['fine_electrons'][(owner[idx]>=0)&(owner[idx]!=m)].sum())})
np.savez_compressed(P/'science_frame_coarse_v1.npz',pixel_power_W=power[0].reshape(N,N),expected_electrons=e[0].reshape(N,N),expected_ADU=((e[0]+T*DARK)/GAIN+BIAS).reshape(N,N));np.savez_compressed(P/'science_frame_fine_v1.npz',pixel_power_W=power[1].reshape(N,N),expected_electrons=e[1].reshape(N,N),expected_ADU=((e[1]+T*DARK)/GAIN+BIAS).reshape(N,N));np.savez_compressed(P/'flat_frame_v1.npz',expected_electrons=flat.reshape(N,N),expected_ADU=((flat+T*DARK)/GAIN+BIAS).reshape(N,N))
R=extract_flat_response(flat.reshape(N,N),cal,settings);np.savez_compressed(P/'flat_response_v1.npz',**R)
def forward_from_unit_cache(unit_signal,amplitude):
 return np.asarray(unit_signal)*amplitude
def acquire_and_extract(signal,amplitude):
 # Actual parameterized expected detector response and inverse readout, then blind extractor API.
 signal=forward_from_unit_cache(signal,amplitude);adu=(signal+T*DARK)/GAIN+BIAS;read=(adu-BIAS)*GAIN-T*DARK
 return adu,read,extract_spectrum(read.reshape(N,N),cal,R,settings)
results={};lines=[]
for amplitude in (0.,.5,1.,2.):
 adu,read,rec=acquire_and_extract(e[1],amplitude);results[amplitude]=rec;lines.append({'amplitude':amplitude,'max_pixel_readout_error_e':float(np.max(np.abs(read-e[1]*amplitude))),'sum_ADU':float(adu.sum()),'max_power_bin_W_per_nm':float(np.nanmax(np.abs(rec['power_W_per_nm']))),'valid_bins':int(rec['valid'].sum())})
coarse=acquire_and_extract(e[0],1.)[2];rec=results[1.];lam=200+(np.arange(40000)+.5)*.01;valid=rec['valid'];truth=S0;rel=rec['power_W_per_nm']/truth-1;interior=(lam>200.1)&(lam<599.9)&valid
order_rows=[];plan=json.loads((S/'stage2_case_plan_v1.json').read_text());plan=sorted(plan,key=lambda x:x['lo_nm']);joins=[]
for x in plan:
 mask=(lam>=x['lo_nm'])&(lam<x['hi_nm'])&valid;rr=rel[mask];order_rows.append({'order':x['order'],'lo_nm':x['lo_nm'],'hi_nm':x['hi_nm'],'valid_bins':int(mask.sum()),'rms':float(np.sqrt(np.mean(rr**2))) if rr.size else None,'max_abs':float(np.max(np.abs(rr))) if rr.size else None})
for a,b in zip(plan,plan[1:]):
 point=(a['hi_nm']+b['lo_nm'])/2;mask=(abs(lam-point)<=.1)&valid;rr=rel[mask];joins.append({'order_a':a['order'],'order_b':b['order'],'join_nm':point,'valid_bins':int(mask.sum()),'rms':float(np.sqrt(np.mean(rr**2))) if rr.size else None,'max_abs':float(np.max(np.abs(rr))) if rr.size else None})
def writecsv(name,rows):
 with (P/name).open('w',encoding='utf8',newline='') as h:
  w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
writecsv('recovered_uniform_v1.csv',[{'lambda_nm':float(l),'power_W_per_nm':float(v),'bin_power_W':float(b),'relative_residual':float(r),'valid':int(ok)} for l,v,b,r,ok in zip(lam,rec['power_W_per_nm'],rec['power_bin_W'],rel,valid)]);writecsv('uniform_by_order_v1.csv',order_rows);writecsv('uniform_joins_v1.csv',joins);writecsv('ownership_losses_v1.csv',wrong)
for tag,arr in [('science_fine',e[1]),('flat',flat)]:
 fig,ax=plt.subplots(figsize=(9,8));im=ax.imshow(np.log10(1+arr.reshape(N,N)),origin='lower',cmap='magma');fig.colorbar(im,ax=ax,label='log10(1 + electrons)');ax.set_title(tag+' expected CCD');ax.set_xlabel('pixel x');ax.set_ylabel('pixel y');fig.tight_layout();fig.savefig(P/(tag+'_ccd_v1.png'),dpi=180);plt.close(fig)
corrected=np.full(N*N,np.nan);mask_flat=flat>0;corrected[mask_flat]=e[1,mask_flat]/flat[mask_flat]*1e-12;np.savez_compressed(P/'flat_corrected_2d_v1.npz',spectral_density_W_per_nm=corrected.reshape(N,N),valid=mask_flat.reshape(N,N))
fig,ax=plt.subplots(figsize=(9,8));im=ax.imshow(corrected.reshape(N,N),origin='lower',cmap='viridis',vmin=.9*S0,vmax=1.1*S0);fig.colorbar(im,ax=ax,label='Flat-corrected W/nm');ax.set_title('Flat-corrected 2D sampled spectrum');fig.tight_layout();fig.savefig(P/'flat_corrected_2d_v1.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(2,1,figsize=(12,7),sharex=True);ax[0].plot(lam,rec['power_W_per_nm'],lw=.4);ax[0].axhline(S0,color='black',lw=.5);ax[0].set_ylabel('W/nm');ax[1].plot(lam,100*rel,lw=.4);ax[1].set_ylabel('Residual (%)');ax[1].set_xlabel('Wavelength (nm)');fig.tight_layout();fig.savefig(P/'uniform_recovery_residual_v1.png',dpi=180);plt.close(fig)
total=float(np.nansum(rec['power_bin_W']));rms=float(np.sqrt(np.mean(rel[interior]**2)));maxr=float(np.max(np.abs(rel[interior])));intrel=total/(S0*400)-1
zero=float(np.nanmax(abs(results[0.]['power_W_per_nm'])));lin={str(a):float(np.nanmax(np.abs(results[a]['power_W_per_nm']-a*rec['power_W_per_nm']))) for a in (.5,2.)}
summary={'task_id':'TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01','phase':3,'status':'COMPUTED_PENDING_REVIEW','scope':'PCHIP interpolated COMSOL geometric rays; noiseless expectation; geometry-only owner and independent flat','native_ray_tracing_additional':0,'forward':{'orders':summ,'interpolated_samples_coarse':sum(x['tables'][0]['samples'] for x in summ),'interpolated_samples_fine':sum(x['tables'][1]['samples'] for x in summ),'max_unassigned_e':sum(x['unassigned_e'] for x in wrong),'other_order_e':sum(x['other_order_e'] for x in wrong)},'recovery':{'valid_bins':int(valid.sum()),'interior_relative_rms':rms,'interior_max_abs_relative':maxr,'integrated_W':total,'integrated_relative_error':intrel,'underflow_e':rec['underflow_e'],'overflow_e':rec['overflow_e'],'coarse_integrated_W':float(np.nansum(coarse['power_bin_W']))},'gates':{'all_bins_valid':bool(valid.all()),'interior_rms_lt_2_percent':rms<.02,'interior_max_lt_5_percent':maxr<.05,'integrated_error_lt_1_percent':abs(intrel)<.01},'linearity':{'runs':lines,'zero_max_W_per_nm':zero,'bin_max_abs_difference_W_per_nm':lin},'budget':{'input_integral_W':sum(x['tables'][1]['input_W'] for x in summ),'eta_output_W':sum(x['tables'][1]['eta_out_W'] for x in summ),'geometric_and_invalid_loss_W':sum(x['tables'][1]['geometry_and_invalid_loss_W'] for x in summ),'detector_power_W':float(power[1].sum()),'expected_electrons':float(e[1].sum()),'dark_e':N*N*T*DARK,'total_ADU':float(((e[1]+T*DARK)/GAIN+BIAS).sum())},'limitations':['No native retrace during stage 3.','PCHIP dense samples are not native rays.','Single FSR routing; no optical diffraction PSF, scattering or physical detector measurement.','No resolution claim.','Same-grid coarse-flat cancellation is a control; fine versus flat is the main validation.']}
edge=valid&((lam<=200.1)|(lam>=599.9));summary['recovery']['edge_valid_bins']=int(edge.sum());summary['recovery']['edge_relative_max_abs']=float(np.max(np.abs(rel[edge]))) if edge.any() else None;summary['recovery']['fine_coarse_relative_rms']=float(np.sqrt(np.mean(((rec['power_W_per_nm'][interior]-coarse['power_W_per_nm'][interior])/S0)**2)));summary['recovery']['fine_coarse_relative_max']=float(np.max(np.abs((rec['power_W_per_nm'][interior]-coarse['power_W_per_nm'][interior])/S0)));summary['recovery']['flat_underflow_e']=R['underflow_e'];summary['recovery']['flat_overflow_e']=R['overflow_e'];summary['budget']['reference_input_W']=4.807323954473517e-10;summary['budget']['reference_eta_W']=1.2018309886183794e-10;summary['budget']['reference_expected_electrons']=19360503.33180806;summary['budget']['reference_total_ADU']=429114845.969904
(P/'stage3_summary_v1.json').write_text(json.dumps(summary,indent=2,allow_nan=False),encoding='utf8');print(json.dumps({k:v for k,v in summary.items() if k!='forward'},indent=2),flush=True)
