from __future__ import annotations
import importlib.util,json,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
def load(n,f):
 s=importlib.util.spec_from_file_location(n,HERE/f);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
w=load('wave','wavefront_huygens_pilot.py')
tabpath=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
tab=json.loads(tabpath.read_text(encoding='utf-8'));src=next(x for x in tab['nodes'] if int(x['fiber'])==5 and int(x['node'])==21)
origin=np.array([src['field_x_mm'],src['field_y_mm'],0.]);lam_nm=365.5;lam=lam_nm*1e-6;k=2*np.pi/lam;order=61;na=w.CFG['na'];det=w.SURF['Fixed_8192_detector'];cam=w.SURF['Camera_OAP']
center=w.chief_detector(origin,lam_nm/1000,order);q0=det['P']+np.r_[center['xy'],0.]@det['R'].T
tr0=w.trace_path(origin,[0,0,1],lam_nm/1000,order);p0=tr0['hits'][-1]['p'];d0=tr0['direction'];z=float((q0-p0)@d0)
disp=(w.chief_detector(origin,(lam_nm+.005)/1000,order)['xy']-w.chief_detector(origin,(lam_nm-.005)/1000,order)['xy'])/.01;dhat=disp/np.linalg.norm(disp);disp_um_nm=float(np.linalg.norm(disp)*1000)
cx,cy,kx,ky=w.g.curvatures(cam)
# Fit the ray map and W=OPL+distance to the chief focus as functions of source direction-cosine coordinates U=u/NA,V=v/NA.
nr0,nphi0=128,64;rays,raywt=w.angle_rule(nr0,nphi0,na);uv=rays[:,:2]/na
pup=w.pupil_data(origin,lam_nm,order,nr0,nphi0);P=np.asarray(pup['points']);local=np.asarray(pup['local']);wt=np.asarray(pup['weights'])
W=pup['opls']+np.linalg.norm(q0[None,:]-P,axis=1);W-=np.average(W,weights=wt)
T=[(i,j) for total in range(9) for i in range(total,-1,-1) for j in [total-i]]
def design(U,V): return np.column_stack([U**i*V**j for i,j in T])
A=design(uv[:,0],uv[:,1]);coef_xy=np.linalg.lstsq(A,local[:,:2],rcond=None)[0];coef_W=np.linalg.lstsq(A,W,rcond=None)[0]
hold=np.arange(len(W))%5==0;train=~hold
coef_xy_h=np.linalg.lstsq(A[train],local[train,:2],rcond=None)[0];coef_W_h=np.linalg.lstsq(A[train],W[train],rcond=None)[0]
xyerr=(A[hold]@coef_xy_h-local[hold,:2])*1000;Werr=(A[hold]@coef_W_h-W[hold])*1e6

def eval_xy(U,V):return (design(U.ravel(),V.ravel())@coef_xy).reshape(U.shape+(2,))
def eval_w(U,V):return (design(U.ravel(),V.ravel())@coef_W).reshape(U.shape)
def eval_j(U,V,X,Y):
 dxdu=np.zeros_like(U);dxdv=np.zeros_like(U);dydu=np.zeros_like(U);dydv=np.zeros_like(U)
 for c,(i,j) in zip(coef_xy,T):
  if i:dxdu+=c[0]*i*U**(i-1)*V**j;dydu+=c[1]*i*U**(i-1)*V**j
  if j:dxdv+=c[0]*j*U**i*V**(j-1);dydv+=c[1]*j*U**i*V**(j-1)
 sl=np.asarray([w.g.sag_gradient(float(x),float(y),cx,cy,kx,ky)[1:3] for x,y in zip(X,Y)])
 return np.abs(dxdu*dydv-dxdv*dydu)*np.sqrt(1+np.sum(sl*sl,axis=1))
def surface(X,Y):
 sv=[];gx=[];gy=[]
 for x,y in zip(X,Y):
  s,dx,dy,_=w.g.sag_gradient(float(x),float(y),cx,cy,kx,ky);sv.append(s);gx.append(dx);gy.append(dy)
 v=np.column_stack((X,Y,np.asarray(sv)));pts=np.asarray(cam['P'])+(np.asarray(cam['R'])@v.T).T
 n=(np.asarray(cam['R'])@np.column_stack((-np.asarray(gx),-np.asarray(gy),np.ones(len(X)))).T).T;n/=np.linalg.norm(n,axis=1)[:,None]
 return pts,n

def fwhm(x,y):
 p=int(np.argmax(y));h=y[p]/2;L=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
off=np.arange(-500.,500.0001,2.5);locdet=center['xy'][None,:]+off[:,None]*dhat[None,:]/1000;qpts=det['P']+np.column_stack((locdet,np.zeros(len(off))))@det['R'].T
levels=[]
for nr,nphi in ((64,128),(128,256),(256,512)):
 rad=np.sqrt((np.arange(nr)+.5)/nr);ph=np.arange(nphi)*2*np.pi/nphi;rr,pp=np.meshgrid(rad,ph,indexing='ij');U=(rr*np.cos(pp)).ravel();V=(rr*np.sin(pp)).ravel()
 xy=eval_xy(U,V);X,Y=xy[:,0],xy[:,1];Wq=eval_w(U,V);J=eval_j(U,V,X,Y);Pq,N=surface(X,Y)
 r0=np.linalg.norm(q0[None,:]-Pq,axis=1);cos0=np.abs(np.einsum('ij,ij->i',(q0[None,:]-Pq)/r0[:,None],N));cosplane=np.abs(N@d0);correction=(cos0/np.maximum(cosplane,1e-12))*(z/r0)
 # Equal-area disk quadrature: integrated field weight is sqrt(J) dU dV, up to a common source-power constant.
 weights=np.sqrt(np.maximum(J,0))*correction*(np.pi/(nr*nphi));out=np.zeros(len(off),complex)
 for st in range(0,len(off),2):
  sl=slice(st,min(st+2,len(off)));dv=qpts[sl,None,:]-Pq[None,:,:];R=np.linalg.norm(dv,axis=2);obl=np.abs(np.einsum('bni,ni->bn',dv/R[:,:,None],N));phase=np.remainder(k*(Wq[None,:]-r0[None,:]+R),2*np.pi);out[sl]=np.sum(weights[None,:]*obl*np.exp(1j*phase)/(lam*R),axis=1)
 I=np.abs(out)**2;pk=int(np.argmax(I));fw=fwhm(off,I/I.max());row={'nr':nr,'nphi':nphi,'quadrature_nodes':len(U),'peak_offset_um':float(off[pk]),'fwhm_detector_um':fw,'fwhm_nm_using_local_dispersion':None if fw is None else fw/disp_um_nm,'center_intensity_relative':float(I[np.argmin(abs(off))]/I.max()),'profile':(I/I.max()).tolist()};levels.append(row);print(json.dumps({k:v for k,v in row.items() if k!='profile'}),flush=True)
res={'identity':'v57 f5/m61/node21 smooth ray-map/OPD, direct RS on actual tilted detector','source_xy_mm':origin.tolist(),'wavelength_nm':lam_nm,'order':order,'source_NA':na,'fit_ray_grid':[nr0,nphi0],'fit_holdout_every_5th':{'n':int(hold.sum()),'xy_rms_um':float(np.sqrt(np.mean(xyerr**2))),'xy_p95_um':float(np.percentile(np.linalg.norm(xyerr,axis=1),95)),'xy_max_um':float(np.max(np.linalg.norm(xyerr,axis=1))),'W_rms_nm':float(np.sqrt(np.mean(Werr**2))),'W_p95_abs_nm':float(np.percentile(abs(Werr),95)),'W_max_abs_nm':float(np.max(abs(Werr)))} ,'model':'degree-8 total polynomial in normalized source direction cosines U=u/NA,V=v/NA for camera local x,y and W=OPL+|q0-P|; J=|det d(x,y)/d(U,V)| 脳 surface sag area factor','detector_plane':'exact fixed tilted Fixed_8192 detector; output points directly formed in detector local coordinates; no normal-plane FFT image mapping','illumination':'conditional uniform equal-power source direction-cosine disk; smooth sqrt(J) aperture integral; scalar, unit reflectivity; exact RS target obliquity and 1/(lambda R)','dispersion_um_per_nm':disp_um_nm,'line_offsets_um':off.tolist(),'levels':levels,'source_table_sha256':hashlib.sha256(tabpath.read_bytes()).hexdigest().upper(),'ray_model_sha256':hashlib.sha256((HERE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'limits':['One source point/fiber/order/wavelength only; does not establish a finite 400um core, pixel-area integration, or fullband.','Equal angular illumination and scalar optics are assumptions; actual fiber radiance, polarization, coating/order efficiency and physical obscuration are not defined.','Shown quadrature sequence tests integration of the fitted smooth model; model adequacy requires both OPD and Jacobian/amplitude validation.']}
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v2';out.mkdir(parents=True,exist_ok=True);p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n');print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
