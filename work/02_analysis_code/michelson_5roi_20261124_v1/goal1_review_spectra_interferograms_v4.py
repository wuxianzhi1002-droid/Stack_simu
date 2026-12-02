"""Render stage-1 stored FFT and sampled AC interferograms, no synthesized data."""
import json,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_review_spectra_interferograms_03'
if O.exists():raise FileExistsError(O)
names=['goal1_line_200_01','goal1_line_00400p000_01','goal1_line_00600p000_01','goal1_two_line_physical_inside_600_01'];constituents=['goal1_pair_inside_line_0_01','goal1_angle_0055_600_01'];data=[];reports=[];inputs=[]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
for n in names:
 path=R/n/'data.npz';rep=R/n/'report.json';inputs.extend([{'path':str(path.relative_to(ROOT)).replace(chr(92),'/'),'sha256':sha(path)},{'path':str(rep.relative_to(ROOT)).replace(chr(92),'/'),'sha256':sha(rep)}]);
 with np.load(path) as z:data.append({k:z[k].copy() for k in z.files})
 reports.append(json.loads(rep.read_text()))
lineparts=[]
for n in constituents:
 path=R/n/'data.npz';inputs.append({'path':str(path.relative_to(ROOT)).replace(chr(92),'/'),'sha256':sha(path)})
 with np.load(path) as z:lineparts.append({k:z[k].copy() for k in ('opd_m','interferogram','dc','fringe')})
if any(not np.array_equal(data[2]['opd_m'],z['opd_m']) for z in lineparts+[data[3]]):raise ValueError('OPD mismatch')
# Reproduce paired AC from the two saved, physically independent AC arrays.
pair_ac=.5*(lineparts[0]['fringe'].astype(float)+lineparts[1]['fringe'].astype(float));pair_dc=.5*(lineparts[0]['dc'].astype(float)+lineparts[1]['dc'].astype(float));pair_I=data[3]['interferogram'].astype(float);pairclosure=float(np.max(abs(pair_I-(pair_dc+pair_ac)))/np.max(abs(pair_I)))
if pairclosure>5e-7:raise ValueError('paired interferogram/DC/AC mismatch')
for d in data:
 if len(d['opd_m'])!=200001 or not np.allclose(np.diff(d['opd_m']),80e-9,rtol=0,atol=2e-18):raise ValueError('unexpected OPD sampling')
O.mkdir();fig,axes=plt.subplots(4,5,figsize=(16,10),sharey=True);titles=['200 nm single; λref = 200 nm','400 nm single; λref = 400 nm','600 nm single; λref = 600 nm','599.94 / 600.00 nm pair; λref = 600 nm'];centers=[200.,400.,600.,600.];ranges=[.018,.045,.09,.12];display={}
for row,(d,rep,center,span) in enumerate(zip(data,reports,centers,ranges)):
 x=d['wavelength_nm']-center;Y=d['spectrum'];sel=abs(x)<span;xn=x[sel];yn=Y[sel]/np.max(Y[sel],axis=0,keepdims=True);display[f'spectrum_x_{row}_nm']=xn;display[f'spectrum_norm_{row}']=yn
 for ch,ax in enumerate(axes[row]):
  ax.plot(xn,yn[:,ch],color='#205b9e',lw=1);ax.axvline(0,color='gray',lw=.6,ls='--')
  if row==3:ax.axvline(-.06,color='gray',lw=.6,ls='--');small=f"valley {rep['rows'][ch]['valley_over_smaller_peak']:.3f}"
  else:small=f"FWHM {rep['rows'][ch]['fwhm_nm']:.5f} nm"
  ax.text(.03,.92,small,transform=ax.transAxes,va='top',fontsize=7);ax.set_ylim(-.03,1.12);ax.grid(alpha=.2)
  if row==0:ax.set_title(f'ROI {ch}',fontsize=10)
  if ch==0:ax.set_ylabel(titles[row]+'\nnormalized amplitude',fontsize=8)
  ax.set_xlabel('Wavelength offset λ − λref (nm)',fontsize=7)
fig.suptitle('Five recovered FFT spectra: saved finite-scan data',fontsize=13);fig.tight_layout(rect=(0,0,1,.97));fig.savefig(O/'five_channel_spectra.png',dpi=180);fig.savefig(O/'five_channel_spectra.svg');plt.close(fig)
acs=[d['fringe'].astype(float) for d in data[:3]]+[pair_ac];labels=['200 nm single','400 nm single','600 nm single','599.94 / 600.00 nm pair'];opd=data[0]['opd_m'];
for kind in ('full','zpd'):
 fig,axes=plt.subplots(4,5,figsize=(16,9),sharey=True)
 for row,fr in enumerate(acs):
  norm=np.max(abs(fr),axis=0);fr=fr/norm[None,:]
  if kind=='full':
   chunks=np.array_split(np.arange(len(opd)),400);xp=np.array([opd[z].mean() for z in chunks])*1e3;lo=np.stack([fr[z].min(axis=0) for z in chunks]);hi=np.stack([fr[z].max(axis=0) for z in chunks]);display[f'full_opd_mm_{row}']=xp;display[f'full_min_{row}']=lo;display[f'full_max_{row}']=hi
  else:
   sel=abs(opd)<=2e-6;xp=opd[sel]*1e6;line=fr[sel];display[f'zpd_opd_um_{row}']=xp;display[f'zpd_ac_{row}']=line
  for ch,ax in enumerate(axes[row]):
   if kind=='full':ax.fill_between(xp,lo[:,ch],hi[:,ch],color='#205b9e',alpha=.65,lw=0)
   else:ax.plot(xp,line[:,ch],'-o',color='#205b9e',lw=.8,ms=1.5)
   ax.set_ylim(-1.08,1.08);ax.grid(alpha=.2)
   if row==0:ax.set_title(f'ROI {ch}',fontsize=10)
   if ch==0:ax.set_ylabel(labels[row]+'\nAC / max |AC|',fontsize=8)
   if row==3:ax.set_xlabel('OPD (mm)' if kind=='full' else 'OPD (µm)',fontsize=8)
 fig.suptitle('Full scan: min/max of actual samples per display bin' if kind=='full' else 'ZPD detail: every 80 nm OPD sample',fontsize=13);fig.tight_layout(rect=(0,0,1,.97));fig.savefig(O/f'five_channel_interferograms_{kind}.png',dpi=180);fig.savefig(O/f'five_channel_interferograms_{kind}.pdf');plt.close(fig)
with (O/'display_data.npz').open('xb') as f:np.savez_compressed(f,**display)
r={'scope':'Plots only stored stage-1 simulated FFT and interferograms; no optical rerun, no synthetic carrier replacement. Five channels individually normalized. Full-scan min/max uses all raw samples grouped into 400 display bins; FFT results remain original 200001 points. Pair AC equals half the sum of the two independently saved per-line AC arrays.','opd_count':len(opd),'opd_step_nm':80,'full_scan_bins':400,'pair_dc_ac_closure_max_abs_over_global_peak':pairclosure,'inputs':inputs,'output_data_sha256':sha(O/'display_data.npz'),'outputs':['five_channel_spectra.png','five_channel_spectra.svg','five_channel_interferograms_full.png','five_channel_interferograms_full.pdf','five_channel_interferograms_zpd.png','five_channel_interferograms_zpd.pdf','display_data.npz']};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='inputs'},indent=2))
