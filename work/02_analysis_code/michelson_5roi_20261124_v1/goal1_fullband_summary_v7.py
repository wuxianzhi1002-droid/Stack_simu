"""Summarize COMPLETE stage-1 fixed-beam line-node controls and real-mode anchors."""
import argparse,csv,json,hashlib
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';p=argparse.ArgumentParser();p.add_argument('--run',required=True);a=p.parse_args();O=R/a.run
if O.exists():raise FileExistsError(O)
waves=sorted(float(x.stem.split('_')[1]) for x in D.glob('field_*.json') if 200<=float(x.stem.split('_')[1])<=600)
def tag(w):return ('%09.3f'%w).replace('.','p')
def path(w):return R/('goal1_line_200_01' if w==200 else 'goal1_line_'+tag(w)+'_01')
missing=[w for w in waves if not (path(w)/'report.json').exists()]
if missing:raise FileNotFoundError('missing controlled wavelengths: '+str(missing))
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for b in iter(lambda:x.read(1048576),b''):h.update(b)
 return h.hexdigest()
rows=[];nodes=[]
for w in waves:
 q=path(w);rep=json.loads((q/'report.json').read_text());data=q/'data.npz'
 if rep['wavelength_nm']!=w or sha(data)!=rep['data_sha256']:raise ValueError('input mismatch '+str(q))
 nodes.append({'wavelength_nm':w,'directory':q.name,'report_sha256':sha(q/'report.json'),'data_sha256':rep['data_sha256'],'local_gate_pass':rep['local_gate_0p001_pass'],'max_cross_error':rep['cross_check_max_abs_over_arm_a'],'max_power_error':rep['power_check_max_abs_over_arm_a']})
 for c in rep['rows']:rows.append({'wavelength_nm':w,**c})
angles=[]
for w in (200,299,400,499,600):
 q=R/f'goal1_angle_0055_{w}_01';rep=json.loads((q/'report.json').read_text());angles.append({'wavelength_nm':w,'directory':q.name,'local_gate_pass':rep['local_gate_0p001_pass'],'channels':rep['rows']})
angles_y=[json.loads((R/f'goal1_angle_y0055_{w}_01/report.json').read_text()) for w in (200,400,600)];anchors=json.loads((R/'goal1_real_field_anchors_01/report.json').read_text());pec=[json.loads((R/f'goal1_pec_{w}_mode{mode}_01/report.json').read_text()) for w in (299,499) for mode in ('22','00')];pair=json.loads((R/'goal1_two_line_physical_inside_600_01/report.json').read_text());dtft=json.loads((R/'goal1_direct_dtft_01/report.json').read_text());opd_audit=json.loads((R/'goal1_opd_window_audit_01/report.json').read_text());mixture=json.loads((R/'goal1_angular_mixture_01/report.json').read_text());polarizations=json.loads((R/'goal1_pol_ils_audit_01/report.json').read_text());ensemble={}
for w in (400,600):ensemble[str(w)]=json.loads((R/f'goal1_reused_gh5_{w}_ils_01/report.json').read_text())
O.mkdir();fields=list(rows[0])
with (O/'per_channel.csv').open('x',newline='',encoding='utf8') as f:
 writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
fig,axes=plt.subplots(2,1,figsize=(8,8),sharex=True)
for c in range(5):
 rr=[z for z in rows if z['channel']==c];axes[0].plot([z['wavelength_nm'] for z in rr],[z['fwhm_nm'] for z in rr],label=f'ROI {c}');axes[1].plot([z['wavelength_nm'] for z in rr],[z['min_visibility'] for z in rr])
axes[0].axhline(.06,color='red',linestyle='--',label='0.06 nm limit');axes[0].set_ylabel('FWHM (nm)');axes[1].set_ylabel('Minimum modulation');axes[1].set_xlabel('Wavelength (nm)');axes[0].legend(ncol=3,fontsize=8);axes[0].grid(alpha=.3);axes[1].grid(alpha=.3);fig.suptitle('Fixed P0 controlled beam: calculated line response');fig.tight_layout();fig.savefig(O/'resolution_visibility.png',dpi=180);plt.close(fig)
config=json.loads((ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/code/config.json').read_text());holdouts=np.array(config['native_holdout_nm'],float);base=[w for w in waves if not any(abs(w-h)<1e-7 for h in holdouts)];holdchecks=[]
for ch in range(5):
 br=[next(z for z in rows if z['wavelength_nm']==w and z['channel']==ch) for w in base];f=CubicSpline(base,[z['fwhm_nm'] for z in br]);visfit=CubicSpline(base,[z['min_visibility'] for z in br])
 for w in holdouts:
  z=next(z for z in rows if abs(z['wavelength_nm']-w)<1e-7 and z['channel']==ch);holdchecks.append({'wavelength_nm':float(w),'channel':ch,'fwhm_error_nm':float(f(w)-z['fwhm_nm']),'visibility_error':float(visfit(w)-z['min_visibility'])})
worst=max(rows,key=lambda z:z['fwhm_nm']);maxshift=max(rows,key=lambda z:abs(z['center_shift_nm']));vis=min(rows,key=lambda z:z['min_visibility']);results={'scope':'Stage-1 working numerical control: same fixed P0 Gaussian at all saved wavelengths, finite 13mm numerical pupil and approximate relay. Frozen actual frontend not fully qualified; sampled finite mode anchors and five pupil-edge controls do not prove all possible angular distributions, ghost or measured hardware.','nodes':len(waves),'wavelength_min_nm':min(waves),'wavelength_max_nm':max(waves),'max_neighbor_step_nm':float(np.max(np.diff(waves))),'all_nodes_slow_gate_pass':all(x['local_gate_pass'] for x in nodes),'every_controlled_line_less_0p06':all(x['fwhm_nm']<.06 for x in rows),'worst':worst,'max_abs_center_shift':maxshift,'minimum_visibility':vis,'angle_0055_controls':angles,'orthogonal_angle_0055_controls':angles_y,'actual_frontend_anchors':anchors,'actual_frontend_pec_independent_modes':pec,'physical_two_line_600':pair,'finite_scan_dtft_check':dtft,'physical_opd_window_audit':opd_audit,'two_angle_incoherent_stress':mixture,'separate_polarization_anchors':polarizations,'previous_ensemble_400_600':ensemble,'fwhm_visibility_holdout_checks':holdchecks,'max_holdout_fwhm_abs_error_nm':max(abs(x['fwhm_error_nm']) for x in holdchecks),'max_holdout_visibility_abs_error':max(abs(x['visibility_error']) for x in holdchecks),'nodes_manifest':nodes,'limitations':['Dense response uses a controlled narrow angular input, not every GH5 mode.','5.5mrad tests cover five discrete wavelengths only; cannot deduce a strict all-input worst case from them.','13mm finite numerical pupil, tangent-plane mirror and plate approximations; fold aperture, ghost, real coatings and absorption not fully qualified.','The original OAP grid and source quadrature remain unqualified.','Absolute received optical power and SNR are not measured.']}
(O/'report.json').write_text(json.dumps(results,indent=2),encoding='utf8');print(json.dumps({k:results[k] for k in ('nodes','max_neighbor_step_nm','all_nodes_slow_gate_pass','every_controlled_line_less_0p06','worst','max_abs_center_shift','minimum_visibility')},indent=2))
