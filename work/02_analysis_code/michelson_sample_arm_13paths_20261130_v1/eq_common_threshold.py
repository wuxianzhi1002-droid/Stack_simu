import csv,json,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_sample_arm_13paths_20261130_v1';J=O/'eq99x_65536';J.mkdir(exist_ok=True);src=R/'wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv';tbl=np.genfromtxt(src,delimiter=',',names=True,encoding='utf-8-sig');take=(tbl['wavelength_nm']>=200)&(tbl['wavelength_nm']<=600);wave=tbl['wavelength_nm'][take];L=tbl['approx_spectral_radiance_mW_mm2_sr_nm'][take];assert len(wave)==81 and wave[0]==200 and wave[-1]==600;fine=np.linspace(200,600,40001);radiance=np.interp(fine,wave,L);h=6.62607015e-34;c0=299792458;photons_per_s_etendue=np.trapz(radiance*1e-3*fine*1e-9/(h*c0),fine);watts_per_etendue=np.trapz(radiance*1e-3,fine);print('flux per mm2 sr',photons_per_s_etendue,'watts',watts_per_etendue,flush=True)
with (J/'shared_source_nodes.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.writer(f);wr.writerow(['wavelength_nm','radiance_mW_per_mm2_sr_nm','radiant_power_W_per_nm_per_mm2_sr','photons_s_per_nm_per_mm2_sr','shape_normalized_at_500nm']);
 for l,r in zip(wave,L):wr.writerow([l,r,r*1e-3,r*1e-3*l*1e-9/(h*c0),r/L[60]])
q=np.load(J/'broadband_spectral_terms.npz');nu=q['nu_per_mm'];weights=q['weight'];cross=q['crosses'];dc=q['dc'];dn=nu[1]-nu[0];pad=2**20;x=np.fft.fftshift(np.fft.fftfreq(pad,dn))/2;mask=abs(x)<4;x=x[mask];carrier=np.exp(-4j*np.pi*nu[0]*x);C=[]
for j in range(5):
 a=np.fft.fftshift(np.fft.fft(cross[j]*weights,n=pad,axis=-1),axes=-1)[:,mask]*carrier[None,:];C.append(a)
C=np.array(C);peaks=np.array([x[np.argmax(abs(C[0,i]))] for i in range(3)]);axis=np.arange(-100000,100001)*.00004;rows=[];Areq=[]
for j in range(5):
 for group,orders in [('two_window',[0,1]),('three_window',[0,1,2])]:
  sel=np.zeros(len(axis),bool)
  for i in orders:sel |= abs(axis-peaks[i])<=.005
  t=axis[sel];H=np.stack([2*np.interp(t,x,C[j,i].real) for i in range(13)],axis=1);A=np.column_stack((np.ones(len(t)),H[:,orders]));D=.02*.01+9.
  def metrics(N):
   var=.8*N*(dc[j]+np.sum(H,axis=1))+D;cov=np.linalg.inv(A.T@(A/var[:,None]));bias=cov@A.T@(np.sum(H[:,[i for i in range(13) if i not in orders]],axis=1)/var);return cov,bias
  for z,i in enumerate(orders,1):
   def delta(logN):
    N=np.exp(logN);cov,_=metrics(N);return .8*N/np.sqrt(cov[z,z])-5
   Nreq=np.exp(brentq(delta,-10,35));cov,bias=metrics(Nreq);G=Nreq/(photons_per_s_etendue*.01);rows.append(dict(roi=j,core=[0,1,2,4,3][j],windows=group,order=i,points=len(t),seconds=len(t)*.01,photons_per_roi_per_point_SNR5=Nreq,effective_etendue_mm2_sr=G,relative_model_bias=bias[z],dc_fraction=dc[j],peak_mirror_mm=peaks[i]))
  if group=='two_window':Areq.append(max(r['effective_etendue_mm2_sr'] for r in rows if r['roi']==j and r['windows']==group))
with (J/'common_etendue_thresholds.csv').open('w',newline='',encoding='utf8') as f:wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
# Single source: G_i = eta_i * G, eta_i >= 0 and sum eta_i <= 1.
summary=dict(source_path=src.as_posix(),source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),band_nm=[200,600],source_nodes=81,quadrature='piecewise linear radiance per nm, photon weight L*lambda/(h*c), wavenumber Jacobian d_lambda/d_nu=1/nu^2',power_W_per_mm2_sr=watts_per_etendue,photons_s_per_mm2_sr=photons_per_s_etendue,common_source_definition='G_i=eta_i*G; eta_i nonnegative with sum<=1; fixed wavelength-independent effective allocation, unknown in real optical system',G_i_min_mm2_sr=Areq,shared_G_best_possible_lower_bound_mm2_sr=sum(Areq),note='Lower bound assumes unit throughput except explicit branch model and freely optimizable achromatic ROI allocation; actual allocation and throughput unknown. Not an absolute measured power.')
(J/'shared_source_audit.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps(summary,indent=2),flush=True)
