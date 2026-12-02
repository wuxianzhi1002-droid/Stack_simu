import numpy as np,csv,json
from pathlib import Path
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];D=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v4/eq_band_dc_corrected_v4';z=np.load(D/'truth_noise_thresholds_diagnostic.npz');w=z['wavelength_nm'];t=z['truth_r'];r=z['recovered_r'];req=z['required_throughput_SNR5'];rows=[]
for j in range(5):
 for name,mask in [('full',(w>=200)&(w<=600)),('core',(w>=205)&(w<=595)),('short_edge',(w>=200)&(w<205)),('long_edge',(w>595)&(w<=600))]:
  a=t[0,j];b=t[1,j];mask=mask&(abs(a)>=.05)&(abs(b)>=.05);da=abs(a)-abs(b);dp=np.angle(a*np.conj(b));th=req[0,j];rows.append(dict(roi=j,core=[0,1,2,4,3][j],domain=name,points=mask.sum(),truth_amp_13_minus_two_rms=np.sqrt(np.mean(da[mask]**2)),truth_phase_13_minus_two_rms_rad=np.sqrt(np.mean(dp[mask]**2)),throughput_SNR5_median=np.median(th[mask]),throughput_SNR5_p95=np.quantile(th[mask],.95),throughput_SNR5_max=np.max(th[mask])))
with (D/'model_difference_and_noise.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
fig,axs=plt.subplots(3,1,figsize=(12,9),sharex=True);s=slice(None,None,8)
for j in range(5):
 axs[0].plot(w[s],abs(r[0,j,s]),lw=.55,label=f'ROI {j}');axs[1].plot(w[s],np.angle(r[0,j,s]*np.conj(t[0,j,s])),lw=.55);axs[2].semilogy(w[s],req[0,j,s],lw=.55)
axs[0].set_ylabel('Recovered |r|');axs[0].legend(ncol=5);axs[1].set_ylabel('Phase error (rad)');axs[2].set_ylabel('Required common T / bin');axs[2].set_xlabel('Wavelength (nm)');axs[2].set_xlim(200,600);fig.tight_layout();fig.savefig(D/'five_roi_complex_recovery_noise.png',dpi=150)
for dom in ['full','core','short_edge','long_edge']:
 v=[x for x in rows if x['domain']==dom];print(dom,'largest truth 13-2 amp rms',max(x['truth_amp_13_minus_two_rms'] for x in v),'phase rms',max(x['truth_phase_13_minus_two_rms_rad'] for x in v),'worst SNR throughput p95',max(x['throughput_SNR5_p95'] for x in v),'max',max(x['throughput_SNR5_max'] for x in v))
