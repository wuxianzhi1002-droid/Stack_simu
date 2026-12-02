import json,csv
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3]; O=R/'work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1'; base=R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1'; B=np.array(json.loads((R/'work/04_results_and_datasets/michelson_5roi_20261124_v1/folded_plate_mapping_02/mapping.json').read_text())['fold_frame_basis']); cases=json.loads((base/'ray_traces.json').read_text()); rows=list(csv.DictReader((O/'snr_v2/monochromatic_results.csv').open())); checks=[]
import importlib.util,sys
p=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py'; spec=importlib.util.spec_from_file_location('frozen',p); it=importlib.util.module_from_spec(spec);sys.modules[spec.name]=it;spec.loader.exec_module(it)
for w in [200,400,600]:
 n=np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320)))); ns=it.indices([w],reference=float(n)); rw=it.rt([w],ns[1:],[30,10,40,40],polarization='s')[0][0]; tout=4*n/(1+n)**2; cp=.5*tout*(n-1)/(n+1); cb=.5*tout*(4*n/(1+n)**2)*rw
 for j in range(5):
  C=np.zeros(2,complex)
  for z,weight in enumerate([1/3,1/6,1/6,1/6,1/6]):
   c=next(c for c in cases if c['wavelength_nm']==w and c['roi']==j and c['pupil']==z); pp={p['path']:p for p in c['paths'] if p['path']!='reference' or p['shift_mm']==0};
   def vals(name):
    p=pp[name];return p['relay'][-1]['opl_mm'],np.array(p['fiber_xy_mm']),np.array(p['relay'][-1]['direction'])@B
   o0,x0,v0=vals('reference'); k=2*np.pi/(w*1e-6)
   for i,(name,amp) in enumerate([('prompt',cp),('cavity',cb)]):
    o,x,v=vals(name); dm=x-x0; ds=v[:2]-v0[:2]; mid=(x+x0)/2; ph=(o-o0)+np.dot(v[:2],mid-x)-np.dot(v0[:2],mid-x0); overlap=np.exp(-dm@dm/(2*.035**2)-k*k*.035**2*(ds@ds)/8+1j*k*ph); C[i]+=weight*amp*(-.5)*overlap
  for i,name in enumerate(['prompt','back']):
   row=next(r for r in rows if r['wavelength_nm']==str(w) and r['roi']==str(j) and r['case']==name); numerical=complex(float(row['C_real']),float(row['C_imag'])); checks.append(abs(C[i]-numerical))
rng=np.random.default_rng(20261130); reps=200000; qe=.8; N=1000.; Ps=.07784236; Pr=.24999997; C=.10285707; A=2*C; phase=.31; t=.01; dark=.02; read=3.; phi=np.array([0,np.pi/2,np.pi,3*np.pi/2]); mean=qe*N*(Ps+Pr+A*np.cos(phi+phase))+dark*t; Y=rng.poisson(mean,size=(reps,4))+rng.normal(0,read,size=(reps,4)); X=(Y[:,0]-Y[:,2])/2; Yq=(Y[:,3]-Y[:,1])/2; proj=X*np.cos(phase)+Yq*np.sin(phase); theory=np.sqrt((qe*N*(Ps+Pr)+dark*t+read**2)/2)
result={'analytic_infinite_plane_vs_disk_max_abs_C':max(checks),'monte_carlo_seed':20261130,'samples':reps,'quadrature_projected_std_measured':float(proj.std()),'quadrature_std_theory':float(theory),'relative_std_error':float(abs(proj.std()/theory-1)),'snr_v1_was_factor_2_conservative_in_std':True}
(O/'snr_v2'/'independent_controls.json').write_text(json.dumps(result,indent=2),encoding='utf8'); print(json.dumps(result,indent=2))
