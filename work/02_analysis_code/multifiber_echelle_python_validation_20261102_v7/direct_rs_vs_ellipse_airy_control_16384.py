"""Direct RS discrete quadrature versus high-density analytic Airy for the same ideal ellipse."""
from __future__ import annotations
import importlib.util,json
from pathlib import Path
import numpy as np
from scipy.special import j1
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
spec=importlib.util.spec_from_file_location('wavefront_pilot',HERE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
g=w.g;nd=next(q for q in g.load(ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json')['nodes'] if q['fiber']==1 and q['node']==21);origin=np.array([nd['field_x_mm'],nd['field_y_mm'],0.]);lam_nm=400.;lam_mm=lam_nm*1e-6;order=56;pix=9.;sub=.5;ns=18;nside=21;detmin=-36.864*1000
chief=w.chief_detector(origin,lam_nm/1000.,order)['xy'];lo=w.chief_detector(origin,(lam_nm-.005)/1000.,order)['xy'];hi=w.chief_detector(origin,(lam_nm+.005)/1000.,order)['xy'];disp=(hi-lo)/.01*1000.;dhat=disp/np.linalg.norm(disp);crosshat=np.array([-dhat[1],dhat[0]])
pt=w.pupil_data(origin,lam_nm,order,32,128);q=w.trace_path(origin,[0,0,1],lam_nm/1000.,order);d0=q['direction'];p0=q['hits'][-1]['p'];det=w.SURF['Fixed_8192_detector'];Q0=det['P']+np.array([chief[0],chief[1],0.])@det['R'].T;z=float(np.dot(Q0-p0,d0))
ex=det['R'][:,0]-np.dot(det['R'][:,0],d0)*d0;ex=ex/np.linalg.norm(ex);ey=np.cross(d0,ex);P=pt['points'];N=pt['normals'];coord=np.column_stack(((P-p0)@ex,(P-p0)@ey));projarea=pt['area']*np.abs(N@d0);wgt=projarea/projarea.sum();cen=np.sum(coord*wgt[:,None],axis=0);cov=((coord-cen)*wgt[:,None]).T@(coord-cen);ev,E=np.linalg.eigh(cov);major=E[:,1];minor=E[:,0];ratio=np.sqrt(ev[1]/ev[0]);a=np.sqrt(projarea.sum()*ratio/np.pi);b=np.sqrt(projarea.sum()/(ratio*np.pi));Emajor=major[0]*ex+major[1]*ey;Eminor=minor[0]*ex+minor[1]*ey
# Fixed physical detector pixels around the true chief-ray subpixel phase.
ixc=int(np.floor((chief[0]*1000-detmin)/pix));iyc=int(np.floor((chief[1]*1000-detmin)/pix));ioff=np.arange(-nside//2+1,nside//2+1);ix=ixc+ioff;iy=iyc+ioff;xs=detmin+ix[:,None]*pix+(np.arange(ns)[None,:]+.5)*sub;ys=detmin+iy[:,None]*pix+(np.arange(ns)[None,:]+.5)*sub;XX,YY=np.meshgrid(xs.ravel(),ys.ravel());qpts=(np.column_stack(((XX.ravel()-chief[0]*1000)/1000,(YY.ravel()-chief[1]*1000)/1000))@np.vstack((det['R'][:,0],det['R'][:,1])))+Q0
# High-density continuous elliptical Airy reference on the same subpixel sample locations.
relative=qpts-Q0;uv=np.column_stack((relative@ex,relative@ey));maj=uv@major;minr=uv@minor;arg=2*np.pi*np.hypot(a*maj,b*minr)/(lam_mm*z);airamp=np.ones_like(arg);nz=arg!=0;airamp[nz]=2*j1(arg[nz])/arg[nz];airy=(airamp*airamp).reshape(nside*ns,nside*ns).reshape(nside,ns,nside,ns).sum(axis=(1,3))*sub**2
# Uniform-disk quadrature mapped to the matched ellipse; exact cell power weights sum to ellipse area.
nr,nphi=64,256;rr=np.sqrt((np.arange(nr)+.5)/nr);phi=np.arange(nphi)*2*np.pi/nphi;Rr,Pp=np.meshgrid(rr,phi,indexing='ij');u=(a*Rr*np.cos(Pp)).ravel();v=(b*Rr*np.sin(Pp)).ravel();Nray=len(u);cell=np.pi*a*b/Nray;raypts=p0[None,:]+u[:,None]*Emajor[None,:]+v[:,None]*Eminor[None,:];normal=np.tile(d0,(Nray,1));opl=-np.sqrt(z*z+u*u+v*v);amp=np.full(Nray,cell)
k=2*np.pi/lam_mm;F=np.empty(len(qpts),complex)
for st in range(0,len(qpts),128):
 Q=qpts[st:st+128];dv=Q[:,None,:]-raypts[None,:,:];r=np.linalg.norm(dv,axis=2);cos=np.abs(np.einsum('bij,ij->bi',dv/r[:,:,None],normal));F[st:st+len(Q)]=np.sum(amp[None,:]*cos*np.exp(1j*k*(opl[None,:]+r))/(lam_mm*r),axis=1)
direct=np.abs(F.reshape(nside*ns,nside*ns))**2;directpix=direct.reshape(nside,ns,nside,ns).sum(axis=(1,3))*sub**2
# profile summaries on the same fixed 9um pixel centres
cent=chief*1000;px=detmin+(ix+.5)*pix;py=detmin+(iy+.5)*pix;PX,PY=np.meshgrid(px,py)
def fw(x,y):
 y=np.asarray(y);x=np.asarray(x);p=int(np.argmax(y));h=y[p]/2;L=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
def profiles(A):
 out={}
 for label,axis in [('dispersion',dhat),('cross_dispersion',crosshat)]:
  ss=(PX-cent[0])*axis[0]+(PY-cent[1])*axis[1];bb=np.floor((ss+pix/2)/pix).astype(int);ids=np.arange(bb.min(),bb.max()+1);pr=np.array([A[bb==b].sum() for b in ids]);out[label]={'fwhm_um':fw(ids*pix,pr),'profile':pr.tolist()}
 return out
an=airy/airy.max();dn=directpix/directpix.max();edge=np.zeros(directpix.shape,bool);edge[[0,-1],:]=1;edge[:,[0,-1]]=1
res={'test':'same fitted ellipse, same zero-OPD target, uniform amplitude; direct Huygens RS uses 16384 deterministic polar cells, reference is continuous analytic ellipse Airy sampled/integrated on identical fixed detector pixels','wavelength_nm':lam_nm,'fiber':1,'node':21,'order':order,'ellipse_semiaxes_mm':[float(a),float(b)],'ellipse_area_mm2':float(np.pi*a*b),'propagation_distance_mm':z,'direct_rays':Nray,'subpixel_um':sub,'pixel_patch':[nside,nside],'direct_RS_profiles':profiles(directpix),'analytic_Airy_profiles':profiles(airy),'direct_RS_edge_power_fraction':float(directpix[edge].sum()/directpix.sum()),'analytic_Airy_edge_power_fraction':float(airy[edge].sum()/airy.sum()),'normalized_map_max_abs_difference':float(np.max(np.abs(dn-an))),'normalized_map_rms_difference':float(np.sqrt(np.mean((dn-an)**2))),'direct_patch_integral_raw':float(directpix.sum()),'analytic_patch_integral_raw':float(airy.sum()),'arrays':{'direct_RS_pixel_yx':directpix.tolist(),'analytic_Airy_pixel_yx':airy.tolist()}}
(RES/'direct_rs_vs_ellipse_airy_control_16384.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in res.items() if k!='arrays'},ensure_ascii=False))
