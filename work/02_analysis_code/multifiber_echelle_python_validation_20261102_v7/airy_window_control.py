"""Analytic Airy image-plane control for pixel/window bookkeeping (not a Zemax substitute)."""
from __future__ import annotations
import importlib.util,json,sys
from pathlib import Path
import numpy as np
from scipy.special import j1
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
PILOT=HERE/'wavefront_huygens_pilot.py'
spec=importlib.util.spec_from_file_location('wavefront_pilot',PILOT); w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
# v57 same point: fiber 1 / source node 21 / 400 nm / order 56
nd=next(q for q in w.g.load(ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json')['nodes'] if q['fiber']==1 and q['node']==21)
origin=np.array([nd['field_x_mm'],nd['field_y_mm'],0.])
lam_nm=400.;order=56;lam_mm=lam_nm*1e-6
chief=w.chief_detector(origin,lam_nm/1000,order)['xy']
lo=w.chief_detector(origin,(lam_nm-.005)/1000,order)['xy'];hi=w.chief_detector(origin,(lam_nm+.005)/1000,order)['xy'];disp=(hi-lo)/.01*1000.; axis=disp/np.linalg.norm(disp)
# Circular-aperture equivalent: use max radius in the independently traced 16x64 exit pupil.
pupil=w.pupil_data(origin,lam_nm,order,16,64);xy=pupil['local'][:,:2];pc=xy.mean(0);a=float(np.percentile(np.linalg.norm(xy-pc,axis=1),99.8))
# Propagation distance: axial detector-plane distance after the chief ray hits Camera_OAP.
last=pupil['points'][0]; # use chief ray separately to avoid selecting an off-axis pupil ray
q=w.trace_path(origin,[0,0,1],lam_nm/1000.,order);det=w.SURF['Fixed_8192_detector'];v=q['hits'][-1]['direction_after'];t=np.dot(det['P']-q['hits'][-1]['p'],det['R'][:,2])/np.dot(v,det['R'][:,2]);z_mm=float(t*np.dot(v,det['R'][:,2]))
# keep propagation positive; exact q ray hits detector plane at projected distance z
z_mm=abs(z_mm);SUB=.5;PIX=9.;NSUB=18;DET_HALF=36.864;center=chief*1000.;
# Align every 9um square to the fixed detector grid, with the chief at its actual subpixel phase.
N=101;detmin=-DET_HALF*1000;ixcenter=int(np.floor((center[0]-detmin)/PIX));iycenter=int(np.floor((center[1]-detmin)/PIX));ioff=np.arange(-N//2+1,N//2+1);pixix=ixcenter+ioff;pixiy=iycenter+ioff;xs=detmin+pixix[:,None]*PIX+(np.arange(NSUB)[None,:]+.5)*SUB;ys=detmin+pixiy[:,None]*PIX+(np.arange(NSUB)[None,:]+.5)*SUB;xx,yy=np.meshgrid(xs.ravel(),ys.ravel());rho=np.hypot(xx-center[0],yy-center[1])*1e-3
u=2*np.pi*a*rho/(lam_mm*z_mm); amp=np.ones_like(u);nz=u!=0;amp[nz]=2*j1(u[nz])/u[nz];intensity=(amp*amp).reshape(N*NSUB,N*NSUB)
pixel=intensity.reshape(N,NSUB,N,NSUB).sum(axis=(1,3))*SUB**2
# intensity is in arbitrary on-axis units; Airy plane integral is lambda^2 z^2/(pi a^2).
analytic_total=lam_mm**2*z_mm**2/(np.pi*a*a)*1e6 # mm^2 -> um^2
# Pixel-center projection and 9um-bin LSF. Use a broad fixed extraction of all available rows.
pixx=detmin+(pixix+.5)*PIX;pixy=detmin+(pixiy+.5)*PIX;PX,PY=np.meshgrid(pixx,pixy);scoord=(PX-center[0])*axis[0]+(PY-center[1])*axis[1];bins=np.floor((scoord+PIX/2)/PIX).astype(int);ids=np.arange(bins.min(),bins.max()+1);profile=np.array([pixel[bins==b].sum() for b in ids])
def fw(x,y):
 k=int(y.argmax());h=y[k]/2;L=next((j for j in range(k-1,-1,-1) if y[j]<h<=y[j+1]),None);R=next((j for j in range(k,len(y)-1) if y[j]>=h>y[j+1]),None)
 if L is None or R is None:return None
 xL=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xR=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xR-xL)
out=[]
for n in (9,15,21,31,41,51,71,101):
 c=N//2;h=n//2; q=pixel[c-h:c+h+1,c-h:c+h+1];edge=np.zeros(q.shape,bool);edge[[0,-1],:]=1;edge[:,[0,-1]]=1
 ii=np.arange(-h,h+1);x=center[0]+(ii+.5)*PIX;y=center[1]+(ii+.5)*PIX;X,Y=np.meshgrid(x,y);sc=(X-center[0])*axis[0]+(Y-center[1])*axis[1];bb=np.floor((sc+PIX/2)/PIX).astype(int);bi=np.arange(bb.min(),bb.max()+1);pr=np.array([q[bb==b].sum() for b in bi]);wmm=np.linalg.norm(disp)
 out.append({'patch_pixels':[n,n],'side_um':n*PIX,'raw_sum':float(q.sum()),'capture_fraction_analytic_total':float(q.sum()/analytic_total),'incremental_vs_previous':None if not out else float(q.sum()/out[-1]['raw_sum']-1),'patch_edge_pixel_fraction':float(q[edge].sum()/q.sum()),'pixel_integrated_lsf_fwhm_um':fw(bi*PIX,pr),'pixel_integrated_lsf_fwhm_nm':None if fw(bi*PIX,pr) is None else fw(bi*PIX,pr)/wmm})
result={'control':'analytic circular-aperture Airy image evaluated on the same 0.5um subpixel raster and 9um pixel integration; bookkeeping control only','wavelength_nm':lam_nm,'order':order,'fiber':1,'node':21,'exit_pupil_equivalent_radius_mm':a,'chief_to_detector_axial_mm':z_mm,'dispersion_um_per_nm':float(np.linalg.norm(disp)),'airylimit_total_integral_um2':analytic_total,'patches':out}
outpath=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/airy_window_control_v57_400nm_f01_n21.json';outpath.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
