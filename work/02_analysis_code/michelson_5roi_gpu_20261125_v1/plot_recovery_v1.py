"""Render validated recovery arrays; this does not declare scientific acceptance."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();O=a.output
if O.exists():raise FileExistsError(O)
r=json.loads((a.input/'report.json').read_text());z=np.load(a.input/'data.npz');o=z['opd_m'];assert len(o)==200001 and np.allclose(np.diff(o),80e-9,rtol=0,atol=2e-18);f=z['rfft_frequency_m_inv'];lam=np.divide(1e9,f,out=np.full_like(f,np.inf),where=f>0);lo,hi=r['report_band_nm'];band=(lam>=lo)&(lam<=hi);order=np.argsort(lam[band]);wave=lam[band][order];mask=z['reference_mask'][:,band][:,order];O.mkdir(parents=True);fig,ax=plt.subplots(3,1,figsize=(11,10),sharex=True)
for i in range(5):
 for j,kind in enumerate(('sample','reference')):
  spec=abs(z[f'{kind}_spectrum_4x'][i,band][order]);ax[j].plot(wave,spec/max(np.max(spec),1e-300),label=f'ROI {i}',lw=.8)
 q=z['ratio_phase_calibrated_4x'][i,band][order];ax[2].plot(wave,np.where(mask[i],q,np.nan),lw=.8,label=f'ROI {i}')
for j in range(3):ax[j].grid(alpha=.2);ax[j].legend(ncol=5,fontsize=7)
ax[0].set_ylabel('sample FFT / own peak');ax[1].set_ylabel('PEC FFT / own peak');ax[2].set(ylabel='PEC phase-projected ratio',xlabel='wavelength (nm)');fig.suptitle('Five-channel engineering recovery; nominal source/QE');fig.tight_layout();fig.savefig(O/'spectra.png',dpi=160);fig.savefig(O/'spectra.svg');plt.close(fig)
fig,ax=plt.subplots(2,2,figsize=(12,7));bins=np.array_split(np.arange(len(o)),500);xx=np.array([o[b].mean() for b in bins])*1e3;sel=abs(o)<=2e-6
for j,kind in enumerate(('sample','reference')):
 for i in range(5):
  ac=z[f'{kind}_ac_4x'][i];ac=ac/max(np.max(abs(ac)),1e-300);low=np.array([ac[b].min() for b in bins]);high=np.array([ac[b].max() for b in bins]);ax[j,0].fill_between(xx,low,high,alpha=.12,label=f'ROI {i}');ax[j,1].plot(o[sel]*1e6,ac[sel],lw=.7,label=f'ROI {i}')
 ax[j,0].set(ylabel=kind+' AC / own peak',xlabel='OPD (mm)');ax[j,1].set(xlabel='OPD (µm)',ylabel=kind+' AC / own peak')
for x in ax.flat:x.grid(alpha=.2)
ax[0,1].legend(ncol=5,fontsize=7);fig.suptitle('Full scans (binned extrema) and ZPD samples (80 nm step)');fig.tight_layout();fig.savefig(O/'interferograms.png',dpi=160);fig.savefig(O/'interferograms.pdf');plt.close(fig)
report={'scope':'Figures from supplied recovery; normalized lines obscure absolute relative flux; phase ratio masked where PEC response is weak.','input_report_sha256':hashlib.sha256((a.input/'report.json').read_bytes()).hexdigest(),'input_data_sha256':hashlib.sha256((a.input/'data.npz').read_bytes()).hexdigest(),'boundary':r['boundary'],'report_band_nm':r['report_band_nm']};(O/'report.json').write_text(json.dumps(report,indent=2))
