import json, hashlib, platform, sys, csv, os
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3]; BASEOUT=ROOT/'work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1'; OUT=BASEOUT/os.environ.get('ROI_OUTPUT_SUBDIR',''); OUT.mkdir(parents=True,exist_ok=True)
base=ROOT/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1'; frozen=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py'
# Read frozen definitions only: prysm is present in the specified project environment.
import importlib.util
spec=importlib.util.spec_from_file_location('frozen_interfaces',frozen); it=importlib.util.module_from_spec(spec); sys.modules[spec.name]=it; spec.loader.exec_module(it)
g=json.loads((base/'geometry.json').read_text(encoding='utf8')); mapping=json.loads((ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/folded_plate_mapping_02/mapping.json').read_text(encoding='utf8')); basis=np.array(mapping['fold_frame_basis'])
cases=json.loads((base/'ray_traces.json').read_text(encoding='utf8'))+json.loads((BASEOUT/'independent_500nm_ray_traces.json').read_text(encoding='utf8'))
case={(x['wavelength_nm'],x['roi'],x['pupil']):x for x in cases}; centers=np.array(g['fiber_centers_mm']); modes=np.array([1/3,1/6,1/6,1/6,1/6]); radius=.1; waist=float(os.environ.get('ROI_WAIST_MM','0.035')); na=.0125

def calc(grid):
 x=np.linspace(-radius,radius,grid); dx=x[1]-x[0]; X,Y=np.meshgrid(x,x); mask=(X*X+Y*Y<=radius**2); area=dx*dx
 rows=[]; matrix=np.zeros((4,5,5)); comps=np.zeros((4,5,4),complex); results={}
 for wi,w in enumerate([200,400,500,600]):
  wl=w*1e-6; k=2*np.pi/wl; u=(w/1000)**2; n=np.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
  nr=it.indices(np.array([w]),reference=float(n)); rp=(n-1)/(n+1); tout=4*n/(1+n)**2; rw=it.rt(np.array([w]),nr[1:],[30,10,40,40],polarization='s')[0][0]; rback=4*n/(n+1)**2*rw
  coef={'reference':-.5,'prompt':.5*tout*rp,'cavity':.5*tout*rback,'mirror':-.5*tout}
  for j in range(5):
   P=np.zeros(3); C=np.zeros(3,complex); sampleP=0.; cross_paths=0j
   for z,weight in enumerate(modes):
    c=case[w,j,z]; paths={p['path']:p for p in c['paths'] if p['path']!='reference' or p['shift_mm']==0}; ref=paths['reference']; opl0=ref['relay'][-1]['opl_mm']; xyref=np.array(ref['fiber_xy_mm']);
    def field(path, target):
     pp=paths[path]; xy=np.array(pp['fiber_xy_mm']); direction=np.array(pp['relay'][-1]['direction']); sl=(direction@basis)[:2];
     # phase at each ray hit derives from its Optiland optical path; transverse phase referenced there
     Xg=X+target[0]; Yg=Y+target[1]; phase=k*((pp['relay'][-1]['opl_mm']-opl0)+sl[0]*(Xg-xy[0])+sl[1]*(Yg-xy[1]));
     return np.sqrt(2/np.pi)/waist*np.exp(-((Xg-xy[0])**2+(Yg-xy[1])**2)/waist**2)*np.exp(1j*phase)
    f={p:field(p,centers[j]) for p in ('reference','prompt','cavity')}; Eref=coef['reference']*f['reference']; Es=[coef['mirror']*f['prompt'],coef['prompt']*f['prompt'],coef['cavity']*f['cavity']];
    # two orthogonal equally weighted polarization modes have same near-normal coefficients in this proxy
    integ=lambda a: np.sum(a[mask])*area
    for t,e in enumerate(Es):
     P[t]+=weight*integ(abs(e)**2).real; C[t]+=weight*integ(e*np.conj(Eref))
    cross_paths+=weight*integ(Es[1]*np.conj(Es[2]));
    for dest in range(5):
     fp=field('prompt',centers[dest]); matrix[wi,j,dest]+=weight*integ(abs(coef['prompt']*fp)**2).real
   pr=0.
   for z,weight in enumerate(modes):
    c=case[w,j,z]; p=next(p for p in c['paths'] if p['path']=='reference' and p['shift_mm']==0); xy=np.array(p['fiber_xy_mm']); Xg=X+centers[j,0]; Yg=Y+centers[j,1]; f2=2/np.pi/waist**2*np.exp(-2*((Xg-xy[0])**2+(Yg-xy[1])**2)/waist**2); pr+=weight*abs(coef['reference'])**2*np.sum(f2[mask])*area
   Psum=P[1]+P[2]+2*cross_paths.real; Csum=C[1]+C[2]; P=np.r_[P,Psum]; C=np.r_[C,Csum]
   for t,name in enumerate(['mirror','prompt','back','sample_sum']):
    A=2*abs(C[t]); V=A/(P[t]+pr); assert abs(C[t])**2 <= P[t]*pr*(1+1e-9)
    rows.append(dict(wavelength_nm=w,roi=j,physical_core=g['physical_core_ids'][j],case=name,Ps=P[t],Pr=pr,C_real=C[t].real,C_imag=C[t].imag,fringe_amplitude=A,V=V))
   comps[wi,j,:]=C; results[w,j]=(P,pr,C)
 return rows,matrix,results
rows,mat,res=calc(101); rows2,mat2,_=calc(151)
with (OUT/'monochromatic_results.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0]); wr.writeheader(); wr.writerows(rows)
np.savez_compressed(OUT/'numerical_outputs.npz',response=mat,wavelength_nm=[200,400,500,600],roi_core=g['physical_core_ids'])
with (OUT/'crosstalk.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.writer(f); wr.writerow(['wavelength_nm','illuminated_roi','detector_roi','detector_physical_core','fraction_of_illuminated_roi_own_core'])
 for wi,w in enumerate([200,400,500,600]):
  for i in range(5):
   for j in range(5):wr.writerow([w,i,j,g['physical_core_ids'][j],mat[wi,i,j]/mat[wi,i,i]])
fig,ax=plt.subplots(2,2,figsize=(10,7)); shifts=np.linspace(-.001,.001,1001)
for a,w in zip(ax.flat,[200,400,500,600]):
 for j in range(5):
  P,pr,C=res[w,j]; a.plot(shifts*1000,(P[3]+pr+2*np.real(C[3]*np.exp(-1j*4*np.pi*shifts/(w*1e-6)))),label=f'ROI {j} / core {g["physical_core_ids"][j]}')
 a.set_title(f'{w} nm'); a.set_xlabel('Mirror displacement (um)'); a.set_ylabel('Output / input photons'); a.grid(alpha=.25)
ax.flat[0].legend(fontsize=7); fig.tight_layout(); fig.savefig(OUT/'monochromatic_fringe.png',dpi=160); plt.close(fig)
# Four phase steps, each exposure t. Phase known, quadratures from opposing frames; amplitude uncertainty sqrt(2*(mean+dark*t+read^2)).
t=.01; dark=.02; read=3.; qe=.8
with (OUT/'snr_photons.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.writer(f); wr.writerow(['wavelength_nm','roi','case','phase_exposure_s','incident_photons_per_phase_for_SNR5','incident_power_W','mean_detected_e_per_phase','visibility'])
 for r in rows:
  A=r['fringe_amplitude']; B=r['Ps']+r['Pr']; q=qe*A; b=12.5*qe*B; D=dark*t+read**2; N=(b+np.sqrt(b*b+50*q*q*D))/(2*q*q); w=r['wavelength_nm']; wr.writerow([w,r['roi'],r['case'],t,N,N*6.62607015e-34*299792458/(w*1e-9)/t,qe*B*N,r['V']])
delta=max(abs(a['fringe_amplitude']-b['fringe_amplitude']) for a,b in zip(rows,rows2)); maxratio=max(mat[wi,i,j]/mat[wi,i,i] for wi in range(4) for i in range(5) for j in range(5) if i!=j)
# Controls for finite disk: identical and a displaced/tilted pair; common normalized Gaussian.
x=np.linspace(-.1,.1,301); dx=x[1]-x[0]; X,Y=np.meshgrid(x,x); disk=X*X+Y*Y<=.1**2; f=np.sqrt(2/np.pi)/waist*np.exp(-(X*X+Y*Y)/waist**2); h=np.sqrt(2/np.pi)/waist*np.exp(-((X-.04)**2+Y*Y)/waist**2)*np.exp(1j*2*np.pi/.0004*.003*X); integ=lambda a:np.sum(a[disk])*dx*dx
controls={'grid_101_vs_151_max_abs_amplitude':delta,'identical_normalized_overlap':float(abs(integ(f*np.conj(f)))/integ(abs(f)**2)),'shift40um_tilt3mrad_normalized_overlap':float(abs(integ(f*np.conj(h)))/np.sqrt(integ(abs(f)**2)*integ(abs(h)**2))),'max_offdiag_prompt_ratio':maxratio,'gaussian_divergence_200nm_rad':.0002/(np.pi*waist),'na':na,'waist_mm':waist,'detector_scenario_source':'work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/final_config.json','qe':qe,'dark_e_per_s':dark,'read_noise_e_rms':read,'background_assumed_e_per_s':0.,'exposure_s_per_phase':t,'environment':platform.platform(),'python':sys.version,'numpy':np.__version__}
(OUT/'controls.json').write_text(json.dumps(controls,indent=2),encoding='utf8')
print(json.dumps(controls,indent=2)); print('weakest example',max((r for r in rows if r['case']=='sample_sum'),key=lambda r:1/max(r['fringe_amplitude'],1e-30)))

# Power/time requirement for each monochromatic case and exposure, input refers to one isolated ROI proxy.
times=np.logspace(-4,0,41)
fig,axs=plt.subplots(2,2,figsize=(10,7))
with (OUT/'power_time.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.writer(f); wr.writerow(['wavelength_nm','roi','case','exposure_s_per_phase','input_W_per_isolated_roi','core_dc_W','background_e_per_s'])
 for ax,w in zip(axs.flat,[200,400,500,600]):
  for j in range(5):
   r=next(r for r in rows if r['wavelength_nm']==w and r['roi']==j and r['case']=='sample_sum'); A=r['fringe_amplitude']; B=r['Ps']+r['Pr']; q=qe*A; b=12.5*qe*B
   N=(b+np.sqrt(b*b+50*q*q*(dark*times+read**2)))/(2*q*q); PW=N*6.62607015e-34*299792458/(w*1e-9)/times
   for t0,pw in zip(times,PW): wr.writerow([w,j,'sample_sum',t0,pw,pw*B,0.])
   ax.loglog(times,PW,label=f'ROI {j}')
  ax.set_title(f'{w} nm'); ax.set_xlabel('Exposure per phase (s), 4 phases'); ax.set_ylabel('Isolated ROI input (W)'); ax.grid(alpha=.25)
axs.flat[0].legend(fontsize=7); fig.tight_layout(); fig.savefig(OUT/'power_time.png',dpi=160); plt.close(fig)
