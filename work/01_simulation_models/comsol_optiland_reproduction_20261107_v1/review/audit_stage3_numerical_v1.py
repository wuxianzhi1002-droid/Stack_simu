"""Independent stage3 CCD assembly, radiometry, sparse extraction and linearity audit.
Extraction reads only CCD/flat/calibration/settings. S0 is used after extraction
for validation and for independently replaying two forward benchmark orders.
"""
from pathlib import Path
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='4'
import json,csv,hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
p=Path(__file__).resolve().parent;t=p.parent;s=t/'stage2';d=t/'stage3';root=p.parents[3];N=2048;S0=1.2018309886183792e-12
checks={};sources=[]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def load(f):return json.loads(f.read_text(encoding='utf8'))
def cp(m):return s/('order_044_native_merged_v1.npz' if m==44 else 'order_045_native_v2p3.npz' if m==45 else f'order_{m:03d}_native_v4p3.npz')
settings=load(d/'settings_v1.json');checks['frozen_detector_settings']=settings['pixel_count']==2048 and settings['pixel_pitch_mm']==.0135 and settings['science_exposure_s']==.1 and settings['flat_exposure_s']==.1 and settings['flat_W_per_nm']==1e-12 and settings['delta_lambda_nm']==.01 and settings['n_lambda_bins']==40000
checks['extractor_frozen']=sha(root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/extract_spectrum_v7.py')=='a66ffa885cfaef9c84fc928a28e85e04aee0d0d8b11c64e72558081b245e7b9f'
with np.load(d/'comsol_pixel_transfer_v1.npz') as z:cal={k:z[k] for k in z.files}
owner=cal['owner'].ravel();pid=cal['pixel_id'].astype(np.int64);bid=cal['bin_id'].astype(np.int64);fraction=cal['fraction'];mass=np.bincount(pid,weights=fraction,minlength=N*N)+cal['underflow_fraction']+cal['overflow_fraction']
checks['transfer_unique_owner']=np.all(cal['orders'][cal['order_row']]==owner[pid]);checks['transfer_conservation']=np.max(abs(mass[owner>=0]-1))<1e-10 and np.max(abs(mass[owner<0]))<1e-12;checks['transfer_indices_weights']=(pid>=0).all() and (pid<N*N).all() and (bid>=0).all() and (bid<40000).all() and (fraction>0).all() and (fraction<=1+1e-12).all()
assembled={k:np.zeros(N*N) for k in ['coarse_power_W','fine_power_W','coarse_electrons','fine_electrons','flat_electrons']};wrong=0.;unowned=0.;source_input=0.;source_eta=0.;sample={'coarse':0,'fine':0};benchmarks=[]
for m in range(44,132):
 v='v2' if m in [44,45] else 'v1';f=d/f'forward_order_{m:03d}_{v}.npz';meta=load(d/f'forward_order_{m:03d}_{v}.json');ff=d/f'independent_flat_order_{m:03d}_v1.npz';fm=load(d/f'independent_flat_order_{m:03d}_v1.json')
 checks[f'm{m}:science_sha']=sha(f)==meta['output_sha256'];checks[f'm{m}:flat_sha']=sha(ff)==fm['sha256'];checks[f'm{m}:independent_flat_source']=fm['flat_W_per_nm']==1e-12 and fm['requested_max_step_nm']==.005 and 'no science' in fm['flat_source'];checks[f'm{m}:fixed_weights']=abs(meta['ray_weight_sum']-1)<1e-12 and meta['invalid_weight']==0
 with np.load(f) as z:
  ix=z['pixel_id'];
  for k in ['coarse_power_W','fine_power_W','coarse_electrons','fine_electrons']:assembled[k][ix]+=z[k]
  wrong+=float(z['fine_electrons'][(owner[ix]>=0)&(owner[ix]!=m)].sum());unowned+=float(z['fine_electrons'][owner[ix]<0].sum())
 with np.load(ff) as z:assembled['flat_electrons'][z['pixel_id']]+=z['expected_electrons']
 for q in meta['tables']:
  sample[q['grid']]+=q['samples']
  if q['grid']=='fine':source_input+=q['input_W'];source_eta+=q['eta_out_W']
 sources.extend([{'name':f.name,'sha256':sha(f)},{'name':ff.name,'sha256':sha(ff)}])
 # Different accumulator implementation independently replays long/short-band benchmarks.
 if m in [44,131]:
  with np.load(cp(m)) as z:fn=PchipInterpolator(z['wavelength_nm'],z['coords_mm'],axis=0,extrapolate=False);rw=z['ray_weights'];assert z['valid'].all()
  lo,hi=meta['lo_nm'],meta['hi_nm'];nn=int(np.ceil((hi-lo)/.0025));dl=(hi-lo)/nn;w=lo+(np.arange(nn)+.5)*dl;pp=np.zeros(N*N);ee=np.zeros(N*N)
  for k in range(0,nn,37):
   lam=w[k:k+37];ij=np.floor(fn(lam)/.0135+1024).astype(np.int64);ok=(ij[:,:,0]>=0)&(ij[:,:,0]<N)&(ij[:,:,1]>=0)&(ij[:,:,1]<N);ii=(ij[:,:,1]*N+ij[:,:,0])[ok];eta=.25*(1+.2*np.cos(2*np.pi*(lam-200)/400));power=S0*dl*eta[:,None]*rw[None,:];ele=power*(.8*.1*(lam*1e-9)/(6.62607015e-34*299792458.))[:,None]
   pp+=np.bincount(ii,weights=power[ok],minlength=N*N);ee+=np.bincount(ii,weights=ele[ok],minlength=N*N)
  with np.load(f) as z:
   rr=np.zeros(N*N);rr[z['pixel_id']]=z['fine_power_W'];re=np.zeros(N*N);re[z['pixel_id']]=z['fine_electrons'];pd=float(np.max(abs(pp-rr)));ed=float(np.max(abs(ee-re)));checks[f'm{m}:independent_forward_power']=pd<1e-24;checks[f'm{m}:independent_forward_e']=ed<1e-8;benchmarks.append({'order':m,'power_max_difference_W':pd,'electron_max_difference':ed})
checks['no_flux_without_owner']=abs(unowned)<1e-10;checks['no_other_order_flux']=abs(wrong)<1e-10
frames={}
for tag,key in [('fine','fine'),('coarse','coarse')]:
 f=d/f'science_frame_{tag}_v1.npz'
 with np.load(f) as z:frames[tag]={k:z[k].ravel() for k in z.files}
 checks[tag+':assembly_power']=np.max(abs(frames[tag]['pixel_power_W']-assembled[key+'_power_W']))<1e-25
 checks[tag+':assembly_e']=np.max(abs(frames[tag]['expected_electrons']-assembled[key+'_electrons']))<1e-9
 checks[tag+':readout']=np.max(abs(frames[tag]['expected_ADU']-((assembled[key+'_electrons']+.002)/2+100)))<1e-10
 sources.append({'name':f.name,'sha256':sha(f)})
with np.load(d/'flat_frame_v1.npz') as z:flat_e=z['expected_electrons'].ravel();flat_adu=z['expected_ADU'].ravel()
checks['independent_flat_assembly']=np.max(abs(flat_e-assembled['flat_electrons']))<1e-9
# Only calibration, read-out detector arrays and flat enter this inverse calculation.
flat_read=(flat_adu-100)*2-.002;flat_counts=np.bincount(bid,weights=flat_read[pid]*fraction,minlength=40000);response=flat_counts/(.1*1e-12*.01)
def inverse(adu):
 read=(adu-100)*2-.002;counts=np.bincount(bid,weights=read[pid]*fraction,minlength=40000);return counts/(.1*response*.01)
rec=inverse(frames['fine']['expected_ADU']);coarse=inverse(frames['coarse']['expected_ADU']);lam=200+(np.arange(40000)+.5)*.01;valid=np.isfinite(rec)&(response>0);mask=valid&(lam>200.1)&(lam<599.9);rel=rec/S0-1;rms=float(np.sqrt(np.mean(rel[mask]**2)));maximum=float(np.max(abs(rel[mask])));total=float(np.sum(rec*.01));totalerr=total/(S0*400)-1
checks['all40000_valid']=valid.all();checks['interior39980']=mask.sum()==39980;checks['RMS_lt2pct']=rms<.02;checks['max_lt5pct']=maximum<.05;checks['total_lt1pct']=abs(totalerr)<.01
rows=np.genfromtxt(d/'recovered_uniform_v1.csv',delimiter=',',names=True,encoding='utf8');checks['CSV_lambda_centers']=np.max(abs(rows['lambda_nm']-lam))<1e-10;checks['CSV_blind_recovery']=np.max(abs(rows['power_W_per_nm']-rec))<1e-24;checks['CSV_bin_units']=np.max(abs(rows['bin_power_W']-rows['power_W_per_nm']*.01))<1e-29
linear=[]
for amp in [0,.5,1,2]:
 adu=(assembled['fine_electrons']*amp+.002)/2+100;rr=inverse(adu);delta=float(np.max(abs(rr-amp*rec)));checks[f'linearity{amp}']=delta<1e-24;linear.append({'amplitude':amp,'max_density_difference_W_per_nm':delta,'ADU_sum':float(adu.sum())})
expected=load(p/'analytic_uniform_budget_v1.json');checks['source_power_budget']=abs(source_input/expected['input_W']-1)<1e-10;checks['eta_applied_once']=abs(assembled['fine_power_W'].sum()/expected['detector_W_before_geometric_loss']-1)<1e-10;checks['photon_energy_QE_exposure']=abs(assembled['fine_electrons'].sum()/expected['expected_photoelectrons_before_geometric_loss']-1)<1e-10;checks['dark_bias_gain']=abs(frames['fine']['expected_ADU'].sum()-expected['cases'][2]['sum_ADU_all_pixels_before_geometric_loss'])<1e-4
owner_review=load(p/'stage3_owner_audit_v1.json');checks['owner_audit_binding']=owner_review['status'].startswith('PASS') and owner_review['geometry_calibration_sha256']==sha(d/'comsol_geometry_calibration_v1.npz')
checks={k:bool(v) for k,v in checks.items()};r={'task_id':'TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01','status':'PASS_STAGE3_INDEPENDENT_NUMERICAL_AUDIT' if all(checks.values()) else 'FAIL_STAGE3_INDEPENDENT_NUMERICAL_AUDIT','checks':checks,'failed':[k for k,v in checks.items() if not v],'interpolated_wavelength_samples':sample,'valid_bins':int(valid.sum()),'interior_rms_relative':rms,'interior_max_relative':maximum,'recovered_total_W':total,'total_relative_error':float(totalerr),'readout_linearity':linear,'independent_forward_benchmarks':benchmarks,'other_order_e':wrong,'unowned_e':unowned,'data_sources':sources,'scope':'All-order data/CCD assembly and source budgets; two independent forward replays; blind sparse inverse from actualADU/independent flat; geometry-only owner recomputed separately. Fixed idealized source/response, no hardware/resolution claim.'}
f=p/'stage3_numerical_audit_v1.json';assert not f.exists();f.write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps({k:r[k] for k in ['status','failed','interpolated_wavelength_samples','valid_bins','interior_rms_relative','interior_max_relative','total_relative_error','other_order_e','unowned_e']},indent=2));raise SystemExit(0 if all(checks.values()) else 1)
