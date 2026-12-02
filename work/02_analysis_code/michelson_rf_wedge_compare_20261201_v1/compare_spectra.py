import json,csv
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';cases=['wedge','parallel_aligned'];tab={};rows=[]
for name in cases:
 d=B/name/'full13_scan';s=np.load(d/'eq_band/spectral_integrands.npz');nu=s['nu'];w=1e6/nu;C=s['cross_paths_zeroshift'];Ps=s['Ps'];Pr=s['Pr'];n=np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))));r=(n-1)/(n+1);std=-C[:,:,0]/r[:,None];coh=abs(std)/np.sqrt(s['Ps_mirror']*Pr);full=C.sum(axis=2);cn=abs(full)/np.sqrt(Ps*Pr);z=np.load(d/'eq_band_dc/truth_noise_thresholds_diagnostic.npz');tab[name]=(w,std,coh,cn,z)
 for target in [200,204,206,207,209,224,400,600]:
  k=np.argmin(abs(w-target))
  for j in range(5):rows.append(dict(case=name,requested_nm=target,actual_nm=w[k],spectral_source='interpolated' if target in [206,207] else 'native-node constrained',roi=j,core=[0,1,2,4,3][j],standard_cross_real=std[k,j].real,standard_cross_imag=std[k,j].imag,standard_coherence=coh[k,j],sample_coherence=cn[k,j],sample_power=Ps[k,j],reference_power=Pr[k,j]))
with (B/'spectral_compare_nodes.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
fig,ax=plt.subplots(2,1,figsize=(12,7),sharex=True)
for c in cases:
 w,std,coh,cn,z=tab[c]
 for j in range(5):ax[0].plot(w,coh[:,j],alpha=.6,lw=.7,label=c+f' ROI{j}');ax[1].plot(w,abs(std[:,j]),alpha=.6,lw=.7)
ax[0].legend(ncol=5,fontsize=7);ax[0].set_ylabel('standard |C| / sqrt(Ps Pr)');ax[1].set_ylabel('standard |C| per source');ax[1].set_xlabel('Wavelength (nm)');ax[1].set_xlim(200,230);fig.tight_layout();fig.savefig(B/'uv_standard_coherence_compare.png',dpi=160);print('saved comparable standard spectra')
