from __future__ import annotations
import importlib.util, json, hashlib, time, sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
def load(name,file):
    s=importlib.util.spec_from_file_location(name,HERE/file); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
w=load('wavefront','wavefront_huygens_pilot.py')
TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
OUT=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/tilted_RS_fixed_pixel_v5'
OUT.mkdir(parents=True,exist_ok=True)
LAM=float(sys.argv[1]) if len(sys.argv)>1 else 365.5
ORDER=int(sys.argv[2]) if len(sys.argv)>2 else 61
NR=int(sys.argv[3]) if len(sys.argv)>3 else 128
NPHI=int(sys.argv[4]) if len(sys.argv)>4 else 64
PATCH=int(sys.argv[5]) if len(sys.argv)>5 else 21
SUB=float(sys.argv[6]) if len(sys.argv)>6 else 3.0
PIX=9.0; DEG=8; FIT_NR=128; FIT_NPHI=64

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def terms_upto(deg): return [(i,j) for t in range(deg+1) for i in range(t,-1,-1) for j in [t-i]]
def design(u,v,terms): return np.column_stack([u**i*v**j for i,j in terms])
def fwhm(x,y):
    y=np.asarray(y,float);x=np.asarray(x,float);p=int(np.argmax(y));h=y[p]/2
    L=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None); R=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
    if L is None or R is None:return None
    xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]); xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]); return float(xr-xl)

t0=time.time(); tab=json.loads(TABLE.read_text(encoding='utf-8')); src=[x for x in tab['nodes'] if int(x['fiber'])==5]
bx=float(np.median([x['field_x_mm']-x['offset_x_mm'] for x in src])); by=float(np.median([x['field_y_mm']-x['offset_y_mm'] for x in src])); origin=np.array([bx,by,0.])
lam_um=LAM/1000.; lam_mm=LAM*1e-6; k=2*np.pi/lam_mm; na=w.CFG['na']; center=w.chief_detector(origin,lam_um,ORDER); det=w.SURF['Fixed_8192_detector']; cam=w.SURF['Camera_OAP']
q0=det['P']+np.r_[center['xy'],0.]@det['R'].T
tr0=w.trace_path(origin,[0,0,1],lam_um,ORDER); p0=tr0['hits'][-1]['p']; d0=tr0['direction']; z=float((q0-p0)@d0)
lo=w.chief_detector(origin,(LAM-.005)/1000.,ORDER)['xy']; hi=w.chief_detector(origin,(LAM+.005)/1000.,ORDER)['xy']; disp=(hi-lo)/.01; dhat=disp/np.linalg.norm(disp); disp_um_nm=float(np.linalg.norm(disp)*1000.)
pup=w.pupil_data(origin,LAM,ORDER,FIT_NR,FIT_NPHI); P=np.asarray(pup['points']); loc=np.asarray(pup['local']); wt=np.asarray(pup['weights']); uv=np.asarray(pup['directions'])[:,:2]/na
# Recreate input direction disk in the same row order as pupil_data; only successful rays are kept.
rays,_=w.angle_rule(FIT_NR,FIT_NPHI,na); uv=rays[:,:2]/na
if len(uv)!=len(P): raise RuntimeError('ray failures prevent deterministic direction/source alignment')
r0=np.linalg.norm(q0[None,:]-P,axis=1); W=np.asarray(pup['opls'])+r0; W-=np.average(W,weights=wt)
terms=terms_upto(DEG); A=design(uv[:,0],uv[:,1],terms); keep=np.arange(len(uv))%5!=0; hold=~keep
cx,cy,kx,ky=w.g.curvatures(cam)
coefxy=np.linalg.lstsq(A[keep],loc[:,:2][keep],rcond=None)[0]; coefw=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0]
def polyval(u,v,coef): return design(np.asarray(u).ravel(),np.asarray(v).ravel(),terms)@coef
def deriv(u,v,coef):
    xu=np.zeros_like(u);xv=np.zeros_like(u);yu=np.zeros_like(u);yv=np.zeros_like(u)
    for c,(i,j) in zip(coef,terms):
        if i: xu+=c[0]*i*u**(i-1)*v**j; yu+=c[1]*i*u**(i-1)*v**j
        if j: xv+=c[0]*j*u**i*v**(j-1); yv+=c[1]*j*u**i*v**(j-1)
    return xu,xv,yu,yv
def saggrad(x,y):
    rad=1-(1+kx)*cx*cx*x*x-(1+ky)*cy*cy*y*y; s=np.sqrt(rad); N=cx*x*x+cy*y*y; den=1+s
    zv=N/den; gx=(2*cx*x*den+N*(1+kx)*cx*cx*x/s)/(den*den); gy=(2*cy*y*den+N*(1+ky)*cy*cy*y/s)/(den*den); return zv,gx,gy
# Held-out fit residuals in wavelength-independent OPD and surface coordinates.
xyhat=design(uv[hold,0],uv[hold,1],terms)@coefxy; what=design(uv[hold,0],uv[hold,1],terms)@coefw
xyerr=np.linalg.norm(xyhat-loc[hold,:2],axis=1)*1000.; werr=(what-W[hold])*1e6 # mm to nm
# Exact tilted-detector pixel subpoints, centered on the pixel containing the physical fiber-center chief ray.
detmin=-w.DET_HALF*1000.; cxy=center['xy']*1000.; ix0=int(np.floor((cxy[0]-detmin)/PIX)); iy0=int(np.floor((cxy[1]-detmin)/PIX)); offs=np.arange(-(PATCH//2),PATCH//2+1); ix=ix0+offs; iy=iy0+offs
ns=int(round(PIX/SUB)); sv=(np.arange(ns)+.5)*SUB-PIX/2; xs=detmin+(ix[:,None]+.5)*PIX+sv[None,:]; ys=detmin+(iy[:,None]+.5)*PIX+sv[None,:]
XX,YY=np.meshgrid(xs.ravel(),ys.ravel()); local_det=np.column_stack((XX.ravel()/1000.,YY.ravel()/1000.,np.zeros(XX.size))); qpts=det['P']+(det['R']@local_det.T).T
# Smooth fitted pupil map, OPD and analytic surface Jacobian; GL r*dr dphi integrates the equal-solid-angle NA disk.
xg,wg=np.polynomial.legendre.leggauss(NR); rr=((xg+1)*.5)[:,None]; wr=(wg*.5)[:,None]; ph=np.arange(NPHI)[None,:]*2*np.pi/NPHI
U=np.broadcast_to(rr*np.cos(ph),(NR,NPHI)).ravel(); V=np.broadcast_to(rr*np.sin(ph),(NR,NPHI)).ravel(); X,Y=(design(U,V,terms)@coefxy).T; Wq=design(U,V,terms)@coefw
xu,xv,yu,yv=deriv(U,V,coefxy); sag,gx,gy=saggrad(X,Y); J=np.abs(xu*yv-xv*yu)*np.sqrt(1+gx*gx+gy*gy)
Rcam=np.asarray(cam['R']); Pq=np.asarray(cam['P'])+(Rcam@np.column_stack((X,Y,sag)).T).T; N=(Rcam@np.column_stack((-gx,-gy,np.ones(len(X)))).T).T; N/=np.linalg.norm(N,axis=1)[:,None]
rref=np.linalg.norm(q0[None,:]-Pq,axis=1); cos0=np.abs(np.einsum('ij,ij->i',(q0[None,:]-Pq)/rref[:,None],N)); cosp=np.abs(N@d0)
area_w=np.broadcast_to(rr*wr*(2*np.pi/NPHI),(NR,NPHI)).ravel(); cos_gamma=np.sqrt(1.0-(na*U)**2-(na*V)**2); omega_total=2*np.pi*(1-np.sqrt(1-na**2)); source_norm=1.0/np.sqrt(omega_total); base_amp=source_norm*na*np.sqrt(J/np.maximum(cos_gamma,1e-14))*area_w; input_power_quadrature=float(source_norm**2*np.sum((na**2/np.maximum(cos_gamma,1e-14))*area_w)); pupil_power_identity=float(source_norm**2*np.sum((na**2/np.maximum(cos_gamma,1e-14))*area_w))
# Blocked exact RS evaluation at every detector subpixel; block size bounds memory.
field=np.empty(len(qpts),np.complex128); block=4
for st in range(0,len(qpts),block):
    Q=qpts[st:st+block]; dv=Q[:,None,:]-Pq[None,:,:]; R=np.linalg.norm(dv,axis=2); ob=np.abs(np.einsum('bij,ij->bi',dv/R[:,:,None],N)); phs=np.remainder(k*(Wq[None,:]-rref[None,:]+R),2*np.pi)
    field[st:st+len(Q)]=np.sum(base_amp[None,:]*ob*np.exp(1j*phs)/(lam_mm*R),axis=1)
I=np.abs(field.reshape(len(ys.ravel()),len(xs.ravel())))**2; cosdet=abs(float(np.dot(det['R'][:,2],d0))); pix_raw=I.reshape(len(iy),ns,len(ix),ns).sum(axis=(1,3))*(SUB/1000.)**2*cosdet
active_x=(ix>=0)&(ix<8192); active_y=(iy>=0)&(iy<8192); active_mask=np.outer(active_y,active_x); pix=pix_raw*active_mask
# Dispersion-coordinate profile from fixed detector pixels, summed in the orthogonal pixel direction.
px=detmin+(ix+.5)*PIX; py=detmin+(iy+.5)*PIX; PX,PY=np.meshgrid(px,py); c_um=cxy; bins=np.floor(((PX-c_um[0])*dhat[0]+(PY-c_um[1])*dhat[1])/PIX+.5).astype(int); ids=np.arange(bins.min(),bins.max()+1); profile=np.array([pix[bins==b].sum() for b in ids]); fwhm_um=fwhm(ids*PIX,profile); fwhm_nm=None if fwhm_um is None else fwhm_um/disp_um_nm
result={'identity':'v57 physical fiber center, smooth fitted OPD/J, direct RS on actual tilted detector, area-integrated fixed pixels','fiber':5,'source_center_mm':[bx,by],'wavelength_nm':LAM,'order':ORDER,'fit_input_grid':[FIT_NR,FIT_NPHI],'fit_rays':len(P),'fit_degree':DEG,'holdout_rule':'input direction-grid index modulo 5 equals zero','holdout_xy_p95_um':float(np.quantile(xyerr,.95)),'holdout_xy_max_um':float(xyerr.max()),'holdout_opd_rms_nm':float(np.sqrt(np.mean(werr*werr))),'holdout_opd_p95_nm':float(np.quantile(abs(werr),.95)),'holdout_opd_max_nm':float(abs(werr).max()),'propagation_quadrature':[NR,NPHI],'detector_plane':'v57 Fixed_8192_detector tilted local surface; exact RS distances and detector pixel areas','amplitude_model':'uniform source radiance over solid angle; J=dA/d(U,V), dOmega=NA^2/cos_gamma dU dV; pupil field magnitude proportional to NA/sqrt(J cos_gamma)','source_NA_solid_angle_sr':float(omega_total),'incident_power_quadrature':input_power_quadrature,'pupil_flux_identity':pupil_power_identity,'incident_power_identity_relative_error':abs(input_power_quadrature-1.0),'pixel_patch_shape':[PATCH,PATCH],'pixel_pitch_um':PIX,'subpixel_um':SUB,'chief_global_pixel_xy':[ix0,iy0],'valid_active_shape':[int(active_y.sum()),int(active_x.sum())],'active_mask_rule':'pixels outside global ix/iy 0..8191 set to zero without renormalization','pixel_integrated_power_before_mask':float(pix_raw.sum()),'pixel_integrated_power':float(pix.sum()),'pixel_power_unit':'fraction of unit-normalized incident uniform-solid-angle NA disk under scalar RS model','edge_fraction':float((pix[0,:].sum()+pix[-1,:].sum()+pix[1:-1,0].sum()+pix[1:-1,-1].sum())/max(pix.sum(),1e-300)),'dispersion_um_per_nm':disp_um_nm,'extracted_profile_bins':ids.tolist(),'extracted_profile_power':profile.tolist(),'fwhm_um':fwhm_um,'fwhm_nm':fwhm_nm,'limits':['single point at physical fiber center; not full 400um core','window and pupil quadrature must converge; no fullband or order efficiency','smooth fitted map/OPD/J carries held-out ray error; model is not yet qualified against dense direct-ray cells','scalar unit-response model; mechanics/QE/polarization omitted'],'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'source_table_sha256':sha(TABLE)}
out=OUT/f'f{5}_c_{LAM:g}nm_m{ORDER}_fit{NR}x{NPHI}_patch{PATCH}_sub{SUB:g}.json'; out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
npz=out.with_suffix('.npz'); np.savez_compressed(npz,pixel_map=pix,raw_pixel_map=pix_raw,active_mask=active_mask,profile=profile,pixel_ix=ix,pixel_iy=iy,subpixel_intensity=I)
print(json.dumps({'json':str(out),'json_sha256':sha(out),'npz':str(npz),'npz_sha256':sha(npz),'fwhm_nm':fwhm_nm,'edge_fraction':result['edge_fraction'],'holdout_opd_p95_nm':result['holdout_opd_p95_nm']},ensure_ascii=False),flush=True)
