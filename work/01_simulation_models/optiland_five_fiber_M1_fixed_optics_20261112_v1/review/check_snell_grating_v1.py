from pathlib import Path
import numpy as np,json,sys
ROOT=Path.cwd();R=Path(__file__).resolve().parent;E=R.parent/'executor';b=json.loads((R.parent/'dispatch/baseline_M1_fixed_v1.json').read_text());sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'));import build_camera_model as cm
pp,dp,mat,mapping,ints=cm.upstream.load_inputs();F=cm.upstream.build_frames(mapping,dp);T=np.array(F['T']);N=np.array(F['N']);G=np.cross(N,T);d=1/b['spectral_system']['line_density_per_mm'];rows=[]
for mode in ['formal','virtual']:
 for m in [44,45,65,90,131]:
  z=np.load(E/'raw'/f'M1_m{m:03d}_{mode}_v1.npz');wl=z['wavelength_nm'];di=z['direction'];w=z['weight'];n=np.array([cm.upstream.sellmeier_nm(x,mat) for x in wl]);alive=w[:,:,1]>0;res=abs((di[:,:,1]-di[:,:,0])@T-m*wl[:,None]*1e-6/d);keep=abs((di[:,:,1]-di[:,:,0])@G);r=dict(mode=mode,order=m,grating_period_tangent_max=float(res[alive].max()),grating_groove_tangent_max=float(keep[alive].max()),grating_out_normal_min=float((di[:,:,1]@N)[alive].min()))
  for k,face in enumerate(b['spectral_system']['prism_pose'],2):
   h=np.array(face['normal_design']);h=h/np.linalg.norm(h);a=di[:,:,k-1];o=di[:,:,k];ni=np.ones_like(n) if k==2 else n;no=n if k==2 else np.ones_like(n);ta=a-(a@h)[:,:,None]*h;to=o-(o@h)[:,:,None]*h;diff=ni[:,None,None]*ta-no[:,None,None]*to;good=w[:,:,k]>0;r['prism_'+str(k)+'_Snell_tangent_max']=float(np.linalg.norm(diff[good],axis=-1).max())
  assert r['grating_period_tangent_max']<1e-10 and r['grating_groove_tangent_max']<1e-10 and r['grating_out_normal_min']>0 and r['prism_2_Snell_tangent_max']<1e-10 and r['prism_3_Snell_tangent_max']<1e-10;rows.append(r)
res=dict(task_id=b['task_id'],scope='Independent vector grating and Snell checks of five representative orders in cached M1 formal/virtual arrays. No new native propagation, no PSF or convergence claim.',rows=rows,pass_checks=True);(R/'cached_grating_snell_check_v1.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps(res,indent=2))
