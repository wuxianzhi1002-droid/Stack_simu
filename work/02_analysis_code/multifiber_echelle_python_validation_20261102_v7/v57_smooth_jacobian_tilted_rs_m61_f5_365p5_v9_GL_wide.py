from __future__ import annotations
import importlib.util,json,hashlib,math,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def load(n,f):
 s=importlib.util.spec_from_file_location(n,HERE/f);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
w=load('wave','wavefront_huygens_pilot.py');tabpath=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(tabpath.read_text(encoding='utf-8'));src=next(x for x in tab['nodes'] if int(x['fiber'])==5 and int(x['node'])==21);origin=np.array([src['field_x_mm'],src['field_y_mm'],0.]);lamnm=365.5;lam=lamnm*1e-6;k=2*np.pi/lam;order=61;na=w.CFG['na'];det=w.SURF['Fixed_8192_detector'];cam=w.SURF['Camera_OAP'];center=w.chief_detector(origin,lamnm/1000,order);q0=det['P']+np.r_[center['xy'],0.]@det['R'].T;tr0=w.trace_path(origin,[0,0,1],lamnm/1000,order);p0=tr0['hits'][-1]['p'];d0=tr0['direction'];z=float((q0-p0)@d0);disp=(w.chief_detector(origin,(lamnm+.005)/1000,order)['xy']-w.chief_detector(origin,(lamnm-.005)/1000,order)['xy'])/.01;dhat=disp/np.linalg.norm(disp);disp_um_nm=float(np.linalg.norm(disp)*1000);cx,cy,kx,ky=w.g.curvatures(cam)
n0,nphi0=128,64;rays,wt=w.angle_rule(n0,nphi0,na);uv=rays[:,:2]/na;pup=w.pupil_data(origin,lamnm,order,n0,nphi0);P=np.asarray(pup['points']);local=np.asarray(pup['local']);W=pup['opls']+np.linalg.norm(q0[None,:]-P,axis=1);W-=np.average(W,weights=pup['weights']);terms=[(i,j) for t in range(9) for i in range(t,-1,-1) for j in [t-i]];A=np.column_stack([uv[:,0]**i*uv[:,1]**j for i,j in terms]);coefxy=np.linalg.lstsq(A,local[:,:2],rcond=None)[0];coefw=np.linalg.lstsq(A,W,rcond=None)[0]
def poly2(u,v,co):
 x=np.zeros_like(u);y=np.zeros_like(u)
 for c,(i,j) in zip(co,terms):
  t=c[0]*u**i*v**j;x+=t;y+=c[1]*u**i*v**j
 return x,y
def poly1(u,v,co):
 val=np.zeros_like(u)
 for c,(i,j) in zip(co,terms):val+=c*u**i*v**j
 return val
def deriv(u,v,co):
 xu=np.zeros_like(u);xv=np.zeros_like(u);yu=np.zeros_like(u);yv=np.zeros_like(u)
 for c,(i,j) in zip(co,terms):
  if i:xu+=c[0]*i*u**(i-1)*v**j;yu+=c[1]*i*u**(i-1)*v**j
  if j:xv+=c[0]*j*u**i*v**(j-1);yv+=c[1]*j*u**i*v**(j-1)
 return xu,xv,yu,yv
def saggrad(x,y):
 rad=1-(1+kx)*cx*cx*x*x-(1+ky)*cy*cy*y*y;s=np.sqrt(rad);N=cx*x*x+cy*y*y;den=1+s;zv=N/den;gx=(2*cx*x*den+N*(1+kx)*cx*cx*x/s)/(den*den);gy=(2*cy*y*den+N*(1+ky)*cy*cy*y/s)/(den*den);return zv,gx,gy

def fwhm(x,y):
 p=int(np.argmax(y));h=y[p]/2;L=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
off=np.arange(-1000.,1000.0001,10.);loc=center['xy'][None,:]+off[:,None]*dhat[None,:]/1000;qpts=det['P']+np.column_stack((loc,np.zeros(len(off))))@det['R'].T
levels=[]
for nr,nphi in ((128,4096),(256,4096),(512,4096)):
 t0=time.time();xg,wg=np.polynomial.legendre.leggauss(nr);rr=((xg+1)*.5)[:,None];wr=(wg*.5)[:,None];ph=np.arange(nphi)[None,:]*2*np.pi/nphi;U=np.broadcast_to(rr*np.cos(ph),(nr,nphi)).ravel();V=np.broadcast_to(rr*np.sin(ph),(nr,nphi)).ravel();X,Y=poly2(U,V,coefxy);Wq=poly1(U,V,coefw);xu,xv,yu,yv=deriv(U,V,coefxy);sv,gx,gy=saggrad(X,Y);J=np.abs(xu*yv-xv*yu)*np.sqrt(1+gx*gx+gy*gy);Rcam=np.asarray(cam['R']);Pq=np.asarray(cam['P'])+(Rcam@np.column_stack((X,Y,sv)).T).T;N=(Rcam@np.column_stack((-gx,-gy,np.ones(len(X)))).T).T;N/=np.linalg.norm(N,axis=1)[:,None];r0=np.linalg.norm(q0[None,:]-Pq,axis=1);cos0=np.abs(np.einsum('ij,ij->i',(q0[None,:]-Pq)/r0[:,None],N));cosplane=np.abs(N@d0);area_w=np.broadcast_to(rr*wr*(2*np.pi/nphi),(nr,nphi)).ravel();disk_power=float(np.sum(area_w));pupil_power=float(np.sum((1.0/J)*J*area_w));amp=np.sqrt(J)*area_w*(cos0/np.maximum(cosplane,1e-12))*(z/r0);out=np.zeros(len(off),complex)
 for qi,Q in enumerate(qpts):
  dv=Q[None,:]-Pq;R=np.linalg.norm(dv,axis=1);ob=np.abs(np.einsum('ij,ij->i',dv/R[:,None],N));phs=np.remainder(k*(Wq-r0+R),2*np.pi);out[qi]=np.sum(amp*ob*np.exp(1j*phs)/(lam*R))
 I=np.abs(out)**2;pk=int(np.argmax(I));fw=fwhm(off,I/I.max());row={'nr':nr,'nphi':nphi,'quadrature_nodes':len(U),'peak_offset_um':float(off[pk]),'fwhm_detector_um_coarse':fw,'fwhm_nm_coarse':None if fw is None else fw/disp_um_nm,'center_intensity_relative':float(I[np.argmin(abs(off))]/I.max()),'source_disk_weight_sum':disk_power,'pupil_power_identity_sum':pupil_power,'power_identity_relative_error':abs(pupil_power-disk_power)/disk_power,'elapsed_s':time.time()-t0,'profile':(I/I.max()).tolist()};levels.append(row);print(json.dumps({k:v for k,v in row.items() if k!='profile'}),flush=True)
res={'identity':'v57 f5/m61/node21 smooth map/OPD/J, direct RS on actual tilted detector plane','fit_grid':[n0,nphi0],'fit_ray_count':len(W),'fit_degree_total':8,'source_NA':na,'fit_holdout_diagnostic':'see apodization_jacobian_m61_f5_365p5_v3 and prior OPD polynomial holdout; source-angle input rays are not the dense pupil integration grid','integration_grids':levels,'line_offset_um':off.tolist(),'dispersion_um_per_nm':disp_um_nm,'detector_plane':'actual Fixed_8192 tilted sensor coordinates, exact RS distances and target obliquity','algorithm':'smooth ray-map and W(U,V) polynomial; J_surface from mapping derivative; Gauss-Legendre radial × uniform azimuth with polar area Jacobian; uniform direction-disk source power; RS field integrand sqrt(J_surface) dU dV under that illumination; phase OPL+r with OPL=W-r0','radial_quadrature':'Gauss-Legendre on r in [0,1], polar area Jacobian r, uniform midpoint azimuth; levels 128/256/512, nphi fixed 4096','runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'input_sha256':hashlib.sha256(tabpath.read_bytes()).hexdigest().upper(),'limits':['This is a 1D wide line screen for one source point; the line integral is not total detector-plane flux and does not establish 2D Parseval. FWHM is sampled every 10um and cannot qualify 0.020nm.','The smooth fitted map/OPD and equal angular illumination are assumed models; full independent output-plane and Jacobian error bounds still required.','No 400um core, 9um pixel integration, fullband, order efficiency, polarization or mechanical clipping.']}
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v8_GL_wide';out.mkdir(parents=True,exist_ok=True);p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n');print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
