from __future__ import annotations
import importlib.util,json,hashlib,math,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def load(name,file):
 sp=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
w=load('wave','wavefront_huygens_pilot.py');TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(TABLE.read_text(encoding='utf-8'));src=[x for x in tab['nodes'] if int(x['fiber'])==5];origin=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in src]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in src]),0.])
LAM=365.5;ORDER=61;NA=w.CFG['na'];lam=LAM*1e-6;wl=LAM/1000;k=2*np.pi/lam;FIT_NR,FIT_NPHI,DEG=128,64,8
center=w.chief_detector(origin,wl,ORDER);det=w.SURF['Fixed_8192_detector'];cam=w.SURF['Camera_OAP'];qchief=det['P']+np.r_[center['xy'],0.]@det['R'].T
pup=w.pupil_data(origin,LAM,ORDER,FIT_NR,FIT_NPHI);P=np.asarray(pup['points']);loc=np.asarray(pup['local']);rays,_=w.angle_rule(FIT_NR,FIT_NPHI,NA);uv=rays[:,:2]/NA
r0=np.linalg.norm(qchief[None,:]-P,axis=1);W=np.asarray(pup['opls'])+r0;W-=np.average(W,weights=np.asarray(pup['weights']))
terms=[(i,j) for t in range(DEG+1) for i in range(t,-1,-1) for j in [t-i]];A=np.column_stack([uv[:,0]**i*uv[:,1]**j for i,j in terms]);keep=np.arange(len(uv))%5!=0;cx=np.linalg.lstsq(A[keep],loc[:,:2][keep],rcond=None)[0];cw=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0]
c1,c2,k1,k2=w.g.curvatures(cam);Rcam=np.asarray(cam['R']);Pcam=np.asarray(cam['P']);omega=2*np.pi*(1-math.sqrt(1-NA**2));detmin=-w.DET_HALF*1000.;cxy=center['xy']*1000.;ix=int(np.floor((cxy[0]-detmin)/9));iy=int(np.floor((cxy[1]-detmin)/9));pc=np.array([detmin+(ix+.5)*9,detmin+(iy+.5)*9]);local=np.array([pc[0]/1000.,pc[1]/1000.,0.]);target=det['P']+det['R']@local
ray=w.trace_path(origin,[0,0,1],wl,ORDER);cosdet=abs(float(np.asarray(det['R'])[:,2]@np.asarray(ray['direction'])))
def one_rho(rho,radw,nphi,target):
 ph=np.arange(nphi)*2*np.pi/nphi;U=rho*np.cos(ph);V=rho*np.sin(ph);D=np.column_stack([U**i*V**j for i,j in terms]);xy=D@cx;X=xy[:,0];Y=xy[:,1];Wq=D@cw
 # Map derivative in direction disk; camera OAP sag and Jacobian.
 dux=np.zeros(nphi);dvx=np.zeros(nphi);duy=np.zeros(nphi);dvy=np.zeros(nphi)
 for (i,j),cc in zip(terms,cx):
  if i:dux+=cc[0]*i*U**(i-1)*V**j;duy+=cc[1]*i*U**(i-1)*V**j
  if j:dvx+=cc[0]*j*U**i*V**(j-1);dvy+=cc[1]*j*U**i*V**(j-1)
 radic=1-(1+k1)*c1*c1*X*X-(1+k2)*c2*c2*Y*Y;sq=np.sqrt(radic);N0=c1*X*X+c2*Y*Y;sag=N0/(1+sq);gx=(2*c1*X*(1+sq)+N0*(1+k1)*c1*c1*X/sq)/(1+sq)**2;gy=(2*c2*Y*(1+sq)+N0*(1+k2)*c2*c2*Y/sq)/(1+sq)**2;J=np.abs(dux*dvy-dvx*duy)*np.sqrt(1+gx*gx+gy*gy)
 Pq=Pcam+(Rcam@np.column_stack((X,Y,sag)).T).T;N=(Rcam@np.column_stack((-gx,-gy,np.ones(nphi))).T).T;N/=np.linalg.norm(N,axis=1)[:,None];rref=np.linalg.norm(qchief[None,:]-Pq,axis=1);dv=target[None,:]-Pq;R=np.linalg.norm(dv,axis=1);cosout=np.abs(np.einsum('ij,ij->i',dv/R[:,None],N));cg=np.sqrt(1-(NA*U)**2-(NA*V)**2);base=NA/np.sqrt(J*cg*omega)*J*radw*(2*np.pi/nphi);phase=np.remainder(k*(Wq-rref+R),2*np.pi);return np.sum(base*cosout*np.exp(1j*phase)/(lam*R))
levels=[]
nr,nphi=512,4096
t=time.time();gx,gw=np.polynomial.legendre.leggauss(nr);rho=(gx+1)*.5;rw=(gw*.5)*rho
field_ring=0j
for ir in range(nr):field_ring+=one_rho(float(rho[ir]),float(rw[ir]),nphi,target)
# Independently reproduce the old flattened vector path using the exact same coefficients, quadrature nodes and target.
ph=np.arange(nphi)*2*np.pi/nphi;U=(rho[:,None]*np.cos(ph)[None,:]).ravel();V=(rho[:,None]*np.sin(ph)[None,:]).ravel();RW=np.repeat(rw,nphi)*(2*np.pi/nphi)
D=np.column_stack([U**i*V**j for i,j in terms]);xy=D@cx;X=xy[:,0];Y=xy[:,1];Wq=D@cw
ux=np.zeros_like(U);vx=np.zeros_like(U);uy=np.zeros_like(U);vy=np.zeros_like(U)
for (i,j),cc in zip(terms,cx):
 if i:ux+=cc[0]*i*U**(i-1)*V**j;uy+=cc[1]*i*U**(i-1)*V**j
 if j:vx+=cc[0]*j*U**i*V**(j-1);vy+=cc[1]*j*U**i*V**(j-1)
radic=1-(1+k1)*c1*c1*X*X-(1+k2)*c2*c2*Y*Y;sq=np.sqrt(radic);N0=c1*X*X+c2*Y*Y;sag=N0/(1+sq);gx2=(2*c1*X*(1+sq)+N0*(1+k1)*c1*c1*X/sq)/(1+sq)**2;gy2=(2*c2*Y*(1+sq)+N0*(1+k2)*c2*c2*Y/sq)/(1+sq)**2
J=np.abs(ux*vy-vx*uy)*np.sqrt(1+gx2*gx2+gy2*gy2);Pq=Pcam+(Rcam@np.column_stack((X,Y,sag)).T).T;N=(Rcam@np.column_stack((-gx2,-gy2,np.ones(len(U)))).T).T;N/=np.linalg.norm(N,axis=1)[:,None];rref=np.linalg.norm(qchief[None,:]-Pq,axis=1);dv=target[None,:]-Pq;R=np.linalg.norm(dv,axis=1);cosout=np.abs(np.einsum('ij,ij->i',dv/R[:,None],N));cg=np.sqrt(1-(NA*U)**2-(NA*V)**2);base=NA/np.sqrt(J*cg*omega)*J*RW;phase=np.remainder(k*(Wq-rref+R),2*np.pi);field_vec=np.sum(base*cosout*np.exp(1j*phase)/(lam*R))
rows=[]
for name,z in [('ring',field_ring),('vectorized',field_vec)]:rows.append({'method':name,'real':float(z.real),'imag':float(z.imag),'abs':float(abs(z)),'intensity':float(abs(z)**2),'pixel_power':float(abs(z)**2*0.009**2*cosdet)})
res={'identity':'same-node implementation comparison: radial-ring sum vs flattened vectorized RS integral','fiber':5,'wavelength_nm':LAM,'order':ORDER,'pixel_global_index_xy':[ix,iy],'grid':[nr,nphi],'rows':rows,'complex_abs_difference':float(abs(field_ring-field_vec)),'relative_complex_difference':float(abs(field_ring-field_vec)/max(abs(field_ring),1e-300)),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper()}
outdir=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_center_subpoint_vectorized_vs_ring_v1';outdir.mkdir(parents=True,exist_ok=True);p=outdir/'result.json';p.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print(json.dumps(res,indent=2),flush=True);print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper(),flush=True)
res={'identity':'v57 actual f5 center/m61 single detector pixel center exact RS with source-normal obliquity; radial/angular nested one-point oscillatory quadrature','source_center_mm':origin.tolist(),'fiber':5,'wavelength_nm':LAM,'order':ORDER,'NA':NA,'pixel_global_index_xy':[ix,iy],'pixel_center_local_um':pc.tolist(),'pixel_pitch_um':9,'target':'same detector pixel center for each pupil level','pupil_fit_grid':[FIT_NR,FIT_NPHI],'OPD_fit_degree':DEG,'quadrature':'Gauss-Legendre in rho with rho dr weights, uniform periodic trapezoid in phi; loop by radial ring to bound memory','solid_angle_radiance_model':'uniform L over NA disk; amplitude proportional to NA/sqrt(J*cosgamma); source-surface cosout once in RS kernel','levels':levels,'previous_full_3x3_pixel_sequence_reference':[{'nr':256,'nphi':1024,'power':1.728869182961944e-05},{'nr':512,'nphi':2048,'power':8.816909038564e-06},{'nr':512,'nphi':4096,'power':3.7129557216931873e-06},{'nr':1024,'nphi':4096,'power':1.2259664228588045e-06}],'limits':['One subpixel only, not the nine-point pixel integral or any LSF.','A stable nested sum is needed before any FWHM calculation.','Scalar model and input source distribution remain conditional.'],'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'source_table_sha256':hashlib.sha256(TABLE.read_bytes()).hexdigest().upper()}
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_center_subpoint_oscillatory_radial_phi_v1';out.mkdir(parents=True,exist_ok=True);p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper(),flush=True)
