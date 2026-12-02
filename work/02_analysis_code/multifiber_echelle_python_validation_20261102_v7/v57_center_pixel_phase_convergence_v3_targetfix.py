from __future__ import annotations
import importlib.util,json,hashlib,math,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
def load(name,file):
 spec=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
w=load('wave','wavefront_huygens_pilot.py')
TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
tab=json.loads(TABLE.read_text(encoding='utf-8'));src=[x for x in tab['nodes'] if int(x['fiber'])==5]
origin=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in src]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in src]),0.])
LAM=365.5;ORDER=61;NA=w.CFG['na'];lam=LAM*1e-6;wl=LAM/1000;k=2*np.pi/lam;FIT_NR,FIT_NPHI,DEG=128,64,8
center=w.chief_detector(origin,wl,ORDER);det=w.SURF['Fixed_8192_detector'];cam=w.SURF['Camera_OAP'];qchief=det['P']+np.r_[center['xy'],0.]@det['R'].T
lo=w.chief_detector(origin,(LAM-.005)/1000,ORDER)['xy'];hi=w.chief_detector(origin,(LAM+.005)/1000,ORDER)['xy'];disp=(hi-lo)/.01;dhat=disp/np.linalg.norm(disp)
pup=w.pupil_data(origin,LAM,ORDER,FIT_NR,FIT_NPHI);P=np.asarray(pup['points']);loc=np.asarray(pup['local']);dirs=np.asarray(pup['directions']);rays,_=w.angle_rule(FIT_NR,FIT_NPHI,NA);uv=rays[:,:2]/NA
if len(uv)!=len(P):raise RuntimeError('source rays do not align')
r0=np.linalg.norm(qchief[None,:]-P,axis=1);W=np.asarray(pup['opls'])+r0;W-=np.average(W,weights=np.asarray(pup['weights']))
terms=[(i,j) for t in range(DEG+1) for i in range(t,-1,-1) for j in [t-i]]
def D(u,v):return np.column_stack([u**i*v**j for i,j in terms])
A=D(uv[:,0],uv[:,1]);keep=np.arange(len(uv))%5!=0;hold=~keep;cx=np.linalg.lstsq(A[keep],loc[:,:2][keep],rcond=None)[0];cw=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0][:,None]
camc1,camc2,camk1,camk2=w.g.curvatures(cam)
def poly(u,v,C):
 out=np.zeros((len(u),C.shape[1]))
 for (i,j),c in zip(terms,C):out+=((u**i)*(v**j))[:,None]*c
 return out
def dxy(u,v):
 dxdu=np.zeros_like(u);dxdv=np.zeros_like(u);dydu=np.zeros_like(u);dydv=np.zeros_like(u)
 for (i,j),c in zip(terms,cx):
  if i:dxdu+=c[0]*i*u**(i-1)*v**j;dydu+=c[1]*i*u**(i-1)*v**j
  if j:dxdv+=c[0]*j*u**i*v**(j-1);dydv+=c[1]*j*u**i*v**(j-1)
 return dxdu,dxdv,dydu,dydv
def map_nodes(nr,nphi):
 # Legendre-Gauss radial integral on rho in [0,1] with rho*d rho; uniform azimuth.
 gx,gw=np.polynomial.legendre.leggauss(nr);rho=(gx+1)*.5;wr=gw*.5*rho
 ph=np.arange(nphi)*2*np.pi/nphi;U=(rho[:,None]*np.cos(ph)[None,:]).ravel();V=(rho[:,None]*np.sin(ph)[None,:]).ravel();RW=np.repeat(wr,nphi)*(2*np.pi/nphi)
 xy=poly(U,V,cx);X=xy[:,0];Y=xy[:,1];Wq=poly(U,V,cw)[:,0]
 du,dv,eu,ev=dxy(U,V);rad=1-(1+camk1)*camc1*camc1*X*X-(1+camk2)*camc2*camc2*Y*Y;root=np.sqrt(rad);N=camc1*X*X+camc2*Y*Y;sag=N/(1+root);gx=(2*camc1*X*(1+root)+N*(1+camk1)*camc1*camc1*X/root)/(1+root)**2;gy=(2*camc2*Y*(1+root)+N*(1+camk2)*camc2*camc2*Y/root)/(1+root)**2
 J=np.abs(du*ev-dv*eu)*np.sqrt(1+gx*gx+gy*gy);Rcam=np.asarray(cam['R']);Pq=np.asarray(cam['P'])+(Rcam@np.column_stack((X,Y,sag)).T).T;Ns=(Rcam@np.column_stack((-gx,-gy,np.ones(len(X)))).T).T;Ns/=np.linalg.norm(Ns,axis=1)[:,None]
 cosg=np.sqrt(1-(NA*U)**2-(NA*V)**2);omega=2*np.pi*(1-math.sqrt(1-NA**2));base=NA/np.sqrt(J*cosg*omega)*J*RW
 return Pq,Ns,Wq,base
# Detector-local pixel containing physical fiber-center chief ray.
detmin=-w.DET_HALF*1000.;cxy=center['xy']*1000.;ix=int(np.floor((cxy[0]-detmin)/9.));iy=int(np.floor((cxy[1]-detmin)/9.));pix_center=np.array([detmin+(ix+.5)*9,detmin+(iy+.5)*9]);offs=((np.arange(3)+.5)/3-.5)*9
q=[]
for oy in offs:
 for ox in offs:
  local=np.array([[(pix_center[0]+ox)/1000.,(pix_center[1]+oy)/1000.,0.]])
  q.append(det['P']+(det['R']@local.T).T[0])
q=np.asarray(q);detnormal=np.asarray(det['R'])[:,2];cosdet=abs(float(detnormal@np.asarray(w.trace_path(origin,[0,0,1],wl,ORDER)['direction'])))
levels=[]
for nr,nphi in ((256,1024),(512,2048),(512,4096),(1024,4096)):
 t=time.time();Pq,Ns,Wq,base=map_nodes(nr,nphi);rref=np.linalg.norm(qchief[None,:]-Pq,axis=1);vals=[]
 for target in q:
  dv=target[None,:]-Pq;R=np.linalg.norm(dv,axis=1);cosout=np.abs(np.einsum('ij,ij->i',dv/R[:,None],Ns));phase=np.remainder(k*(Wq-rref+R),2*np.pi);E=np.sum(base*cosout*np.exp(1j*phase)/(lam*R));vals.append(abs(E)**2)
 vals=np.array(vals);power=float(np.mean(vals)*(0.009/3)**2*cosdet*9);levels.append({'nr':nr,'nphi':nphi,'rays':nr*nphi,'subpixel_intensity':vals.tolist(),'pixel_area_integrated_power':power,'peak_subpixel':int(np.argmax(vals)),'max_phase_nyquist_at_center_expected':'necessary criterion from phase audit: NR about 368, Nphi about 990 for 0.5px vicinity','elapsed_s':time.time()-t});print('LEVEL',levels[-1],flush=True)
res={'identity':'v57 actual tilted-detector one-pixel direct RS convergence; corrected target XYZ vector assembly; old v2 target-vector bug retained as failed checkpoint','source_center_mm':origin.tolist(),'fiber':5,'wavelength_nm':LAM,'order':ORDER,'NA':NA,'pixel_global_index_xy':[ix,iy],'pixel_pitch_um':9,'subpixel_rule':'3x3 midpoint; fixed same detector pixel for all levels','target_xyz_mm':q.tolist(),'target_vector_fix':'use full (R @ local.T).T[0] three-vector; v2 used [:,0] and broadcast only its x component','fit_input_grid':[FIT_NR,FIT_NPHI],'fit_degree':DEG,'holdout_rule':'direction-grid index modulo 5','heldout_xy_p95_mm':float(np.quantile(np.linalg.norm(D(uv[hold,0],uv[hold,1])@cx-loc[hold,:2],axis=1),.95)),'heldout_opd_p95_nm':float(np.quantile(np.abs(((D(uv[hold,0],uv[hold,1])@cw).ravel()-W[hold])*1e6),.95)),'amplitude_model':'uniform solid-angle radiance over NA; v5 Jacobian/sqrt(cos_gamma) source field; source-surface RS obliquity only','levels':levels,'limits':['One pixel only; no LSF/FWHM inference.','Actual source angular radiance/coherence may differ from uniform-solid-angle assumption.','Propagation levels are numerical convergence diagnostics; fit input ray sampling itself remains approximate.'],'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'source_table_sha256':hashlib.sha256(TABLE.read_bytes()).hexdigest().upper()}
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_center_pixel_phase_convergence_v2';out.mkdir(parents=True,exist_ok=True);p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper(),flush=True)
