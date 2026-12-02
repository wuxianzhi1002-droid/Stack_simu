from __future__ import annotations
import importlib.util,json,hashlib,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def load(name,file):
 s=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
w=load('wave','wavefront_huygens_pilot.py');tabpath=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(tabpath.read_text(encoding='utf-8'))
nodes=[x for x in tab['nodes'] if int(x['fiber'])==5];origin=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in nodes]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in nodes]),0.])
LAM=365.5;ORDER=61;NA=w.CFG['na'];lammm=LAM*1e-6;k=2*np.pi/lammm;FIT_NR,FIT_NPHI=128,64;DEG=8
src=w.pupil_data(origin,LAM,ORDER,FIT_NR,FIT_NPHI);rays,_=w.angle_rule(FIT_NR,FIT_NPHI,NA);uv=rays[:,:2]/NA;loc=np.asarray(src['local']);P=np.asarray(src['points']);wt=np.asarray(src['weights']);terms=[(i,j) for t in range(DEG+1) for i in range(t,-1,-1) for j in [t-i]]
def D(u,v):return np.column_stack([u**i*v**j for i,j in terms])
cam=w.SURF['Camera_OAP'];det=w.SURF['Fixed_8192_detector'];center=w.chief_detector(origin,LAM/1000.,ORDER);q0=det['P']+np.r_[center['xy'],0.]@det['R'].T;r0=np.linalg.norm(q0[None,:]-P,axis=1);W=np.asarray(src['opls'])+r0;W-=np.average(W,weights=wt);A=D(uv[:,0],uv[:,1]);keep=np.arange(len(uv))%5!=0;cx=np.linalg.lstsq(A[keep],loc[:,:2][keep],rcond=None)[0];cw=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0]
def sag(x,y):
 c1,c2,k1,k2=w.g.curvatures(cam);rad=1-(1+k1)*c1*c1*x*x-(1+k2)*c2*c2*y*y;s=np.sqrt(rad);return (c1*x*x+c2*y*y)/(1+s)
def eval_phase(nr,nphi,q):
 gx,gw=np.polynomial.legendre.leggauss(nr);rr=(gx+1)*.5;phi=np.arange(nphi)*2*np.pi/nphi;R,PH=np.meshgrid(rr,phi,indexing='ij');U=(R*np.cos(PH)).ravel();V=(R*np.sin(PH)).ravel();Qxy=D(U,V)@cx;X=Qxy[:,0];Y=Qxy[:,1];Z=sag(X,Y);Pq=np.asarray(cam['P'])+(np.asarray(cam['R'])@np.column_stack((X,Y,Z)).T).T;Wq=D(U,V)@cw;dist0=np.linalg.norm(q0[None,:]-Pq,axis=1);dist=np.linalg.norm(q[None,:]-Pq,axis=1);phase=(k*(Wq-dist0+dist)).reshape(nr,nphi);return phase
# local dispersion/cross basis and exact tilted detector target points
dlo=w.chief_detector(origin,(LAM-.005)/1000.,ORDER)['xy'];dhi=w.chief_detector(origin,(LAM+.005)/1000.,ORDER)['xy'];disp=(dhi-dlo)/.01;dh=disp/np.linalg.norm(disp);cross=np.array([-dh[1],dh[0]])
targets=[]
for name,vec in [('disp',dh),('cross',cross)]:
 for pix in (0.5,1,5,10,25,50):
  xy=center['xy']+vec*(pix*9e-3);targets.append((f'{name}_{pix:g}px',det['P']+np.r_[xy,0.]@det['R'].T))
levels=[]
for nr,nphi in ((64,128),(64,256),(128,256),(128,512),(256,512),(256,1024)):
 glx,glw=np.polynomial.legendre.leggauss(nr);dr=np.diff((glx+1)*.5)
 for name,q in targets:
  ph=eval_phase(nr,nphi,q);dpr=np.diff(ph,axis=0);dpp=np.roll(ph,-1,axis=1)-ph
  gr=np.abs(dpr)/dr[:,None];gp=np.abs(dpp)*(nphi/(2*np.pi))
  levels.append({'nr':nr,'nphi':nphi,'target':name,'max_abs_radial_increment_rad':float(np.max(abs(dpr))),'fraction_radial_intervals_gt_pi':float(np.mean(np.abs(dpr)>np.pi)),'max_abs_dphase_dr_rad_per_unit_r':float(np.max(gr)),'radial_samples_lower_bound_uniform':int(math.ceil(np.max(gr)/np.pi)),'max_abs_azimuth_increment_rad':float(np.max(abs(dpp))),'fraction_azimuth_intervals_gt_pi':float(np.mean(np.abs(dpp)>np.pi)),'max_abs_dphase_dphi_rad_per_rad':float(np.max(gp)),'azimuth_samples_lower_bound':int(math.ceil(2*np.max(gp))),'radial_total_variation_max_rad':float(np.max(np.sum(np.abs(dpr),axis=0)))})
res={'identity':'v57 fitted smooth OPD/geometry phase sampling Nyquist diagnostic','source_center_mm':origin.tolist(),'fiber':5,'wavelength_nm':LAM,'order':ORDER,'NA':NA,'fit_ray_grid':[FIT_NR,FIT_NPHI],'fit_degree':DEG,'phase':'k*(W(U,V)-R0(U,V)+R(U,V,Q)) at exact actual tilted-detector points','target_points_px':[x[0] for x in targets],'levels':levels,'interpretation':'Local phase increment below pi is a necessary sampling condition only, not proof of integral convergence; target points do not yet replace full pixel-area integration.','runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'source_table_sha256':hashlib.sha256(tabpath.read_bytes()).hexdigest().upper()}
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/phase_sampling_audit_v1';out.mkdir(parents=True,exist_ok=True);p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print(json.dumps({'output':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'records':len(levels)},ensure_ascii=False))
