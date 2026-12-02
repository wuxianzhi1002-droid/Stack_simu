"""Analytic uniform-ellipse PSF against v57 zero-OPD pilot, in detector pixel geometry."""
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
ex=det['R'][:,0]-np.dot(det['R'][:,0],d0)*d0;ex=ex/np.linalg.norm(ex);ey=np.cross(d0,ex);P=pt['points'];N=pt['normals'];coord=np.column_stack(((P-p0)@ex,(P-p0)@ey));projarea=pt['area']*np.abs(N@d0);wgt=projarea/projarea.sum();cen=np.sum(coord*wgt[:,None],axis=0);centered=coord-cen;cov=(centered*wgt[:,None]).T@centered;eigval,eigvec=np.linalg.eigh(cov);major=eigvec[:,1];minor=eigvec[:,0];ratio=np.sqrt(eigval[1]/eigval[0]);a_cov=2*np.sqrt(eigval[1]);b_cov=2*np.sqrt(eigval[0]);a_area=np.sqrt(projarea.sum()*ratio/np.pi);b_area=np.sqrt(projarea.sum()/(ratio*np.pi))
# Original direct zero-OPD result, used for observed two-axis LSF.
zd=json.loads((RES/'rs_zero_opd_control_v57_400nm_f01_n21_1024rays_patch21.json').read_text(encoding='utf-8'));actual=np.asarray(zd['pixel_patch_integrated_power_yx'],float);c0=chief*1000;ixc=int(np.floor((c0[0]-detmin)/pix));iyc=int(np.floor((c0[1]-detmin)/pix));ii=np.arange(-nside//2+1,nside//2+1);pixix=ixc+ii;pixiy=iyc+ii;px=detmin+(pixix+.5)*pix;py=detmin+(pixiy+.5)*pix;PX,PY=np.meshgrid(px,py);actual_profiles={}
def fwhm(x,y):
 y=np.asarray(y);x=np.asarray(x);k=int(y.argmax());h=y[k]/2;L=next((i for i in range(k-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(k,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xL=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xR=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xR-xL)
for label,axis in [('dispersion',dhat),('cross_dispersion',crosshat)]:
 ss=(PX-c0[0])*axis[0]+(PY-c0[1])*axis[1];bb=np.floor((ss+pix/2)/pix).astype(int);ids=np.arange(bb.min(),bb.max()+1);pr=np.array([actual[bb==b].sum() for b in ids]);actual_profiles[label]={'fwhm_um':fwhm(ids*pix,pr),'profile':pr.tolist()}
# Airy intensity for ellipse: evaluate on actual fixed detector 9um pixels with 18x18 0.5um samples.
out=[];Npix=41;ioff=np.arange(-Npix//2+1,Npix//2+1);ix=ixc+ioff;iy=iyc+ioff;xs=detmin+ix[:,None]*pix+(np.arange(ns)[None,:]+.5)*sub;ys=detmin+iy[:,None]*pix+(np.arange(ns)[None,:]+.5)*sub;X,Y=np.meshgrid(xs.ravel(),ys.ravel());coords3=(np.column_stack(((X.ravel()-c0[0])/1000,(Y.ravel()-c0[1])/1000))@np.vstack((det['R'][:,0],det['R'][:,1])))+Q0
# Project detector-plane offsets onto propagation plane and rotate into pupil covariance axes.
rel=coords3-Q0;uv=np.column_stack((rel@ex,rel@ey));maj=uv@major;minr=uv@minor;RHO=np.hypot((a_cov*maj),(b_cov*minr));u=2*np.pi*RHO/(lam_mm*z);amp=np.ones_like(u);nz=u!=0;amp[nz]=2*j1(u[nz])/u[nz];I=(amp*amp).reshape(Npix*ns,Npix*ns);pixel=I.reshape(Npix,ns,Npix,ns).sum(axis=(1,3))*sub**2
# Pixel-centre profiles along dispersion and cross-dispersion for the analytic ellipse.
PXc,PYc=np.meshgrid(detmin+(ixc+np.arange(-20,21)+.5)*pix,detmin+(iyc+np.arange(-20,21)+.5)*pix);ell_profiles={}
for label,axis in [('dispersion',dhat),('cross_dispersion',crosshat)]:
 ss=(PXc-c0[0])*axis[0]+(PYc-c0[1])*axis[1];bb=np.floor((ss+pix/2)/pix).astype(int);ids=np.arange(bb.min(),bb.max()+1);pr=np.array([pixel[bb==b].sum() for b in ids]);ell_profiles[label]={'fwhm_um':fwhm(ids*pix,pr),'profile':pr.tolist()}
# Capture fraction normalized to exact Airy-plane integral for the covariance-matched ellipse.
detector_projection_jacobian=abs(float(np.dot(d0,det['R'][:,2])));exact_total=lam_mm**2*z**2/(np.pi*a_cov*b_cov)*1e6/detector_projection_jacobian
for n in (9,15,21,31,41):
 st=(Npix-n)//2;qpx=pixel[st:st+n,st:st+n];ed=np.zeros(qpx.shape,bool);ed[[0,-1],:]=1;ed[:,[0,-1]]=1;out.append({'patch':[n,n],'power':float(qpx.sum()),'capture_fraction_exact_ellipse_integral':float(qpx.sum()/exact_total),'edge_fraction':float(qpx[ed].sum()/qpx.sum())})
res={'model':'uniform elliptical pupil with exact analytic Airy transform; semiaxes from projected area-weighted covariance of v57 32x128 pupil; detector pixel boundaries fixed to 8192x9um grid; no v57 apodization/OPD','source':{'fiber':1,'node':21,'wavelength_nm':lam_nm,'order':order},'exit_pupil_projected_area_mm2':float(projarea.sum()),'weighted_centroid_mm':cen.tolist(),'covariance_eigenvalues_mm2':eigval.tolist(),'aspect_ratio':float(ratio),'covariance_matched_semiaxes_mm':[float(a_cov),float(b_cov)],'ellipse_area_mm2':float(np.pi*a_cov*b_cov),'area_plus_aspect_matched_semiaxes_mm':[float(a_area),float(b_area)],'chief_to_detector_distance_mm':z,'detector_projection_jacobian_abs_cos':detector_projection_jacobian,'ellipse_control_FWHM':ell_profiles,'dispersion_unit_vector_detector':[float(x) for x in dhat],'observed_v57_zero_opd_21x21_FWHM':actual_profiles,'analytic_ellipse_capture':out,'note':'Ellipse control tests whether a smooth anisotropic aperture explains the observed 2D width/wing behavior. It is not the final v57 PSF because actual pupil boundary, apodization, curvature, polarization and wavefront are not represented.'}
(RES/'ellipse_pupil_control_v57_400nm_f01_n21.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(res,ensure_ascii=False))
