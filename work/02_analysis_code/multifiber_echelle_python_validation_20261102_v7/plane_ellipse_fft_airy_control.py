from __future__ import annotations
import importlib.util,json
from pathlib import Path
import numpy as np
from scipy.special import j1
from scipy.ndimage import map_coordinates
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
spec=importlib.util.spec_from_file_location('wavefront_pilot',HERE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
LAM=400.;LM=400e-6;ORDER=56;NR=32;NPHI=128;DX=.15;GIN=512;NFFT=2048;PIX=9.;SUB=.5;MAXPATCH=51
src=next(q for q in w.g.load(ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json')['nodes'] if q['fiber']==1 and q['node']==21);origin=np.array([src['field_x_mm'],src['field_y_mm'],0.])
chief=w.chief_detector(origin,LAM/1000,ORDER);det=w.SURF['Fixed_8192_detector'];q0=det['P']+np.r_[chief['xy'],0.]@det['R'].T;q=w.trace_path(origin,[0,0,1],LAM/1000,ORDER);p0=q['hits'][-1]['p'];d0=q['direction'];z=float(np.dot(q0-p0,d0));ex=det['R'][:,0]-np.dot(det['R'][:,0],d0)*d0;ex/=np.linalg.norm(ex);ey=np.cross(d0,ex)
pt=w.pupil_data(origin,LAM,ORDER,NR,NPHI);coord=np.column_stack(((pt['points']-p0)@ex,(pt['points']-p0)@ey));pa=pt['area']*np.abs(pt['normals']@d0);ww=pa/pa.sum();cen=np.sum(coord*ww[:,None],axis=0);cc=coord-cen;cov=(cc*ww[:,None]).T@cc;ev,E=np.linalg.eigh(cov);major=E[:,1];minor=E[:,0];a=2*np.sqrt(ev[1]);b=2*np.sqrt(ev[0]);detcos=abs(float(np.dot(det['R'][:,2],d0)))
gx=(np.arange(GIN)-GIN//2)*DX;X,Y=np.meshgrid(gx,gx,indexing='xy');uv=np.column_stack(((X.ravel()-cen[0])*major[0]+(Y.ravel()-cen[1])*major[1],(X.ravel()-cen[0])*minor[0]+(Y.ravel()-cen[1])*minor[1]));mask=((uv[:,0]/a)**2+(uv[:,1]/b)**2<=1).reshape(GIN,GIN);field=mask.astype(np.complex128);field/=np.sqrt(mask.sum()*DX*DX)
pad=np.zeros((NFFT,NFFT),complex);st=(NFFT-GIN)//2;pad[st:st+GIN,st:st+GIN]=field*DX**2;F=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(pad)));freq=np.fft.fftshift(np.fft.fftfreq(NFFT,d=DX));out=LM*z*freq;dout=out[1]-out[0];I=np.abs(F)**2/(LM*z)**2;total=float(I.sum()*dout*dout)
# fixed detector subpixel samples for a 51x51-pixel window
c_um=chief['xy']*1000;dmin=-w.DET_HALF*1000;ixc=int(np.floor((c_um[0]-dmin)/PIX));iyc=int(np.floor((c_um[1]-dmin)/PIX));off=np.arange(-(MAXPATCH//2),MAXPATCH//2+1);ix=ixc+off;iy=iyc+off;sv=np.arange(int(PIX/SUB))+.5;xs=dmin+ix[:,None]*PIX+sv[None,:]*SUB;ys=dmin+iy[:,None]*PIX+sv[None,:]*SUB;XX,YY=np.meshgrid(xs.ravel(),ys.ravel());loc=np.column_stack((XX.ravel()/1000,YY.ravel()/1000,np.zeros(XX.size)));qpts=det['P']+loc@det['R'].T;tr=np.column_stack(((qpts-q0)@ex,(qpts-q0)@ey))*1000;ixf=tr[:,0]/(dout*1000)+NFFT/2;iyf=tr[:,1]/(dout*1000)+NFFT/2
fft_samples=map_coordinates(I,np.vstack((iyf,ixf)),order=1,mode='constant',cval=0).reshape(len(ys.ravel()),len(xs.ravel()));fft_map=fft_samples.reshape(MAXPATCH,len(sv),MAXPATCH,len(sv)).sum(axis=(1,3))*SUB**2*detcos
# analytic Airy sampled on the same fixed detector subpixels
maj_im=(tr[:,0]*major[0]+tr[:,1]*major[1])/1000.;min_im=(tr[:,0]*minor[0]+tr[:,1]*minor[1])/1000.;arg=2*np.pi*np.hypot(a*maj_im,b*min_im)/(LM*z);amp=np.ones_like(arg);nz=arg!=0;amp[nz]=2*j1(arg[nz])/arg[nz];airy_samples=(amp*amp).reshape(len(ys.ravel()),len(xs.ravel()));airy_map=airy_samples.reshape(MAXPATCH,len(sv),MAXPATCH,len(sv)).sum(axis=(1,3))*SUB**2*detcos
# Calibration direction and FWHM profiles
lo=w.chief_detector(origin,(LAM-.005)/1000,ORDER)['xy']*1000;hi=w.chief_detector(origin,(LAM+.005)/1000,ORDER)['xy']*1000;disp=(hi-lo)/.01;dh=disp/np.linalg.norm(disp);ch=np.array([-dh[1],dh[0]])
def getprof(A,ixsel,iysel):
 px=dmin+(ixsel+.5)*PIX;py=dmin+(iysel+.5)*PIX;PX,PY=np.meshgrid(px,py);res={}
 for name,ax in [('dispersion',dh),('cross_dispersion',ch)]:
  ss=(PX-c_um[0])*ax[0]+(PY-c_um[1])*ax[1];bins=np.floor((ss+PIX/2)/PIX).astype(int);ids=np.arange(bins.min(),bins.max()+1);pr=np.array([A[bins==k].sum() for k in ids]);pk=int(pr.argmax());hh=pr[pk]/2;L=next((i for i in range(pk-1,-1,-1) if pr[i]<hh<=pr[i+1]),None);R=next((i for i in range(pk,len(pr)-1) if pr[i]>=hh>pr[i+1]),None)
  fw=None if L is None or R is None else float((ids[R]*PIX+(hh-pr[R])*(ids[R+1]-ids[R])*PIX/(pr[R+1]-pr[R]))-(ids[L]*PIX+(hh-pr[L])*(ids[L+1]-ids[L])*PIX/(pr[L+1]-pr[L])))
  res[name]={'fwhm_um':fw,'profile':pr.tolist()}
 return res
windows=[]
for n in (9,15,21,31,41,51):
 sl=(MAXPATCH-n)//2;A=fft_map[sl:sl+n,sl:sl+n];B=airy_map[sl:sl+n,sl:sl+n];edge=np.zeros(A.shape,bool);edge[[0,-1],:]=1;edge[:,[0,-1]]=1
 windows.append({'patch':[n,n],'fft_power':float(A.sum()),'fft_capture_fraction_total_parseval':float(A.sum()*1e-6/total),'fft_edge_fraction':float(A[edge].sum()/A.sum()),'fft_fwhm':getprof(A,ix[sl:sl+n],iy[sl:sl+n]),'airy_power':float(B.sum()),'airy_capture_fraction_exact':float(B.sum()/(LM**2*z**2/(np.pi*a*b)*1e6)),'airy_edge_fraction':float(B[edge].sum()/B.sum()),'airy_fwhm':getprof(B,ix[sl:sl+n],iy[sl:sl+n])})
np.savez_compressed(RES/'plane_ellipse_fft_image_2048_400nm.npz',intensity_yx=I.astype(np.float32),field_fft_yx=F.astype(np.complex64),output_axis_mm=out.astype(np.float64),pupil_field_yx=field.astype(np.complex64),pupil_axis_mm=gx.astype(np.float64))
res={'control':'uniform zero-OPD covariance ellipse; raster FFT against analytic Airy reference','source':{'fiber':1,'node':21,'wavelength_nm':LAM,'order':ORDER},'pupil_grid':{'shape':[GIN,GIN],'spacing_mm':DX,'fft_padding':[NFFT,NFFT],'output_spacing_um':float(dout*1000),'ellipse_semiaxes_mm':[float(a),float(b)],'ellipse_center_projected_mm':cen.tolist()},'detector_projection_cosine':detcos,'parseval_total_power':total,'windows':windows,'limits':['Raster pupil boundary and linear FFT interpolation are sampled controls.','No actual v57 wavefront/apodization is included.','Pixel sampling is 0.5 um and each detector pixel is integrated over 9 um square.']}
(RES/'plane_ellipse_fft_airy_control_400nm.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'output_spacing_um':float(dout*1000),'parseval_total_power':total,'windows':windows},ensure_ascii=False))
