from __future__ import annotations
import importlib.util,json,sys
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import Delaunay
from scipy.ndimage import map_coordinates
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
spec=importlib.util.spec_from_file_location('wavefront_pilot',HERE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
LAM=400.;ORDER=56;FIBER=int(sys.argv[1]) if len(sys.argv)>1 else 3;NODE=int(sys.argv[2]) if len(sys.argv)>2 else 21;NR=int(sys.argv[3]) if len(sys.argv)>3 else 128;NPHI=int(sys.argv[4]) if len(sys.argv)>4 else NR
GRID_N=512;GRID_DX=.15;NFFT=2048;PIX=9.;WINDOWS=[(9,.5),(15,.5),(21,.5),(31,.5),(41,.5),(51,.5),(61,1.),(81,1.),(101,1.)]

def fwhm(x,y):
 y=np.asarray(y,float);x=np.asarray(x,float);pk=int(np.argmax(y));h=y[pk]/2;L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)

def get_profiles(pixel_map,px,py,chief_um,disp_hat):
 PX,PY=np.meshgrid(px,py);cross=np.array([-disp_hat[1],disp_hat[0]]);out={}
 for name,axis in [('dispersion',disp_hat),('cross_dispersion',cross)]:
  ss=(PX-chief_um[0])*axis[0]+(PY-chief_um[1])*axis[1];bins=np.floor((ss+PIX/2)/PIX).astype(int);ids=np.arange(bins.min(),bins.max()+1);pr=np.array([pixel_map[bins==i].sum() for i in ids]);out[name]={'fwhm_um':fwhm(ids*PIX,pr),'profile':pr.tolist()}
 return out

def pupil_fft(pupil,p0,q0,d0,ex,ey,z,zero):
 lam_mm=LAM*1e-6;P=pupil['points'];N=pupil['normals'];A=pupil['area'];wt=pupil['weights'];coord=np.column_stack(((P-p0)@ex,(P-p0)@ey));r0=np.linalg.norm(q0[None,:]-P,axis=1);cos0=np.abs(np.einsum('ij,ij->i',(q0[None,:]-P)/r0[:,None],N));cosplane=np.abs(N@d0);W=np.zeros(len(P)) if zero else pupil['opls']+r0;W-=np.average(W,weights=wt)
 # Surface RS cells are mapped to projected exit-pupil area with the matched chief-ray obliquity/Jacobian.
 density=np.sqrt(wt/A)*(cos0/np.maximum(cosplane,1e-12))*(z/r0);values=density*np.exp(2j*np.pi/lam_mm*W)
 tri=Delaunay(coord);interp=LinearNDInterpolator(tri,values,fill_value=0.0);g=(np.arange(GRID_N)-GRID_N//2)*GRID_DX;X,Y=np.meshgrid(g,g,indexing='xy');field=interp(np.column_stack((X.ravel(),Y.ravel()))).reshape(GRID_N,GRID_N);field=np.nan_to_num(field,nan=0.0)
 pad=np.zeros((NFFT,NFFT),complex);s=(NFFT-GRID_N)//2;pad[s:s+GRID_N,s:s+GRID_N]=field*GRID_DX**2;F=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(pad)));freq=np.fft.fftshift(np.fft.fftfreq(NFFT,d=GRID_DX));out=lam_mm*z*freq;step=float(out[1]-out[0]);I=np.abs(F)**2/(lam_mm*z)**2;return F,I,out,step,float(I.sum()*step**2),field

def window_map(I,out_axis,det,chief_xy,q0,ex,ey,d0,disp_hat,n,sub):
 detmin=-w.DET_HALF*1000.;c=chief_xy*1000.;ix0=int(np.floor((c[0]-detmin)/PIX));iy0=int(np.floor((c[1]-detmin)/PIX));offs=np.arange(-(n//2),n//2+1);ix=ix0+offs;iy=iy0+offs;ns=int(round(PIX/sub));sv=np.arange(ns)+.5;xs=detmin+ix[:,None]*PIX+sv[None,:]*sub;ys=detmin+iy[:,None]*PIX+sv[None,:]*sub;XX,YY=np.meshgrid(xs.ravel(),ys.ravel());loc=np.column_stack((XX.ravel()/1000,YY.ravel()/1000,np.zeros(XX.size)));qpts=det['P']+loc@det['R'].T;trans=np.column_stack(((qpts-q0)@ex,(qpts-q0)@ey))*1000.;step_um=out_axis[1]*0+float(out_axis[1]-out_axis[0])*1000;ixf=trans[:,0]/step_um+NFFT/2;iyf=trans[:,1]/step_um+NFFT/2
 sample=map_coordinates(I,np.vstack((iyf,ixf)),order=1,mode='constant',cval=0).reshape(len(ys.ravel()),len(xs.ravel()));cosdet=abs(float(np.dot(det['R'][:,2],d0)));pix=sample.reshape(n,ns,n,ns).sum(axis=(1,3))*((sub/1000)**2)*cosdet;px=detmin+(ix+.5)*PIX;py=detmin+(iy+.5)*PIX;edge=np.zeros(pix.shape,bool);edge[[0,-1],:]=1;edge[:,[0,-1]]=1;return pix,{'pixel_indices_x':ix.tolist(),'pixel_indices_y':iy.tolist(),'subpixel_um':sub,'captured_flux':float(pix.sum()),'capture_fraction_parseval':None,'edge_fraction':float(pix[edge].sum()/max(pix.sum(),1e-300)),'profiles':get_profiles(pix,px,py,c,disp_hat),'patch':[n,n]},qpts,cosdet

def rs_pixel_map(pupil,qpts,q0,zero,n,sub,cosdet):
 pd=dict(pupil)
 if zero:pd['opls']=-np.linalg.norm(q0[None,:]-pd['points'],axis=1)
 U=w.rs_field(pd,qpts,LAM,chunk=32);ns=int(round(PIX/sub));p=np.abs(U.reshape(n*ns,n*ns))**2;pix=p.reshape(n,ns,n,ns).sum(axis=(1,3))*((sub/1000)**2)*cosdet;return pix

def run():
 src=next(q for q in w.g.load(ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json')['nodes'] if q['fiber']==FIBER and q['node']==NODE);origin=np.array([src['field_x_mm'],src['field_y_mm'],0.]);chief=w.chief_detector(origin,LAM/1000,ORDER);det=w.SURF['Fixed_8192_detector'];q0=det['P']+np.r_[chief['xy'],0.]@det['R'].T;q=w.trace_path(origin,[0,0,1],LAM/1000,ORDER);p0=q['hits'][-1]['p'];d0=q['direction'];z=float(np.dot(q0-p0,d0));ex=det['R'][:,0]-np.dot(det['R'][:,0],d0)*d0;ex/=np.linalg.norm(ex);ey=np.cross(d0,ex)
 lo=w.chief_detector(origin,(LAM-.005)/1000,ORDER)['xy']*1000;hi=w.chief_detector(origin,(LAM+.005)/1000,ORDER)['xy']*1000;disp=(hi-lo)/.01;disp_hat=disp/np.linalg.norm(disp);pupil=w.pupil_data(origin,LAM,ORDER,NR,NPHI);cosdet=abs(float(np.dot(det['R'][:,2],d0)))
 base={'wavelength_nm':LAM,'order':ORDER,'fiber':FIBER,'node':NODE,'source_xy_mm':origin.tolist(),'angular_grid':[NR,NPHI],'ray_count':len(pupil['points']),'accepted_fraction':pupil['accepted_fraction'],'ray_failures':pupil['fail'],'pupil_area_surface_mm2':float(pupil['area'].sum()),'detector_projection_cosine':cosdet,'pupil_raster_spacing_mm':GRID_DX,'pupil_raster_shape':[GRID_N,GRID_N],'fft_zero_pad_shape':[NFFT,NFFT],'fft_image_spacing_um':float(LAM*1e-6*z/(NFFT*GRID_DX)*1000),'chief_detector_xy_mm':chief['xy'].tolist(),'dispersion_um_per_nm':float(np.linalg.norm(disp)),'window_convention':'fixed global detector pixel indices centered on the pixel containing the chief ray; 0.5 um subpixels through 51x51, 1 um thereafter','plane_airy_control_json':'plane_ellipse_fft_airy_control_400nm.json'}
 result={'metadata':base,'variants':{}};arrays={}
 for name,zero in [('zero_opd',True),('actual_opd',False)]:
  F,I,axis,step,total,field=pupil_fft(pupil,p0,q0,d0,ex,ey,z,zero);arrays[name+'_field_fft']=F.astype(np.complex64);arrays[name+'_intensity']=I.astype(np.float32);arrays[name+'_output_axis_mm']=axis.astype(np.float64)
  windows=[];direct21=None
  for n,sub in WINDOWS:
   pix,meta,qpts,cosdet=window_map(I,axis,det,chief['xy'],q0,ex,ey,d0,disp_hat,n,sub);meta['parseval_total_power']=total;meta['capture_fraction_parseval']=meta['captured_flux']/max(total,1e-300);meta['normalized_fwhm_nm']={k:(None if v['fwhm_um'] is None else v['fwhm_um']/np.linalg.norm(disp)) for k,v in meta['profiles'].items()}
   meta['power_increment_from_previous_window']=None if not windows else float(meta['captured_flux']-windows[-1]['captured_flux']);meta['power_increment_fraction']=None if not windows else float((meta['captured_flux']-windows[-1]['captured_flux'])/max(total,1e-300));windows.append(meta)
   if n==21 and sub==1.0:direct21=(pix,qpts)
   if n in (21,41,51):arrays[f'{name}_pixel_map_{n}']=pix.astype(np.float64)
  rec={'parseval_total_power':total,'windows':windows,'full_fft_samples':[NFFT,NFFT],'full_grid_captured_fraction_sum':float(I.sum()*step**2),'FFT_zero_padding_applied':True,'periodic_wrap_risk':'field-of-view is about 1.01 mm; 101x9um detector patch spans 0.909 mm and remains inside half-field 0.504 mm'}
  # Dedicated 21x21, 1 um-subpixel direct-RS holdout, separate from the 0.5 um window series.
  dpix,rs_meta,qpts,cosdet=window_map(I,axis,det,chief['xy'],q0,ex,ey,d0,disp_hat,21,1.0)
  rsmap=rs_pixel_map(pupil,qpts,q0,zero,21,1.0,cosdet)
  arrays[name+'_direct_RS_21_pixel_map']=rsmap.astype(np.float64)
  detmin=-w.DET_HALF*1000.0
  ix0=int(np.floor((chief['xy'][0]*1000.0-detmin)/PIX));iy0=int(np.floor((chief['xy'][1]*1000.0-detmin)/PIX))
  offs=np.arange(-10,11);px=detmin+(ix0+offs+0.5)*PIX;py=detmin+(iy0+offs+0.5)*PIX
  fftnorm=dpix/max(float(dpix.max()),1e-300);rsnorm=rsmap/max(float(rsmap.max()),1e-300)
  rec={'parseval_total_power':total,'windows':windows,'full_fft_samples':[NFFT,NFFT],'full_grid_captured_fraction_sum':float(I.sum()*step**2),'FFT_zero_padding_applied':True,'periodic_wrap_risk':'field-of-view is about 1.01 mm; 101x9um detector patch spans 0.909 mm and remains inside half-field 0.504 mm'}
  rec['direct_RS_16k_21x21_1um']={'FFT_pixel_map':dpix.tolist(),'RS_pixel_map':rsmap.tolist(),'FFT_captured_fraction':float(dpix.sum()/max(total,1e-300)),'RS_patch_power':float(rsmap.sum()),'FFT_profiles':get_profiles(dpix,px,py,chief['xy']*1000,disp_hat),'RS_profiles':get_profiles(rsmap,px,py,chief['xy']*1000,disp_hat),'normalized_map_max_abs_difference':float(np.max(np.abs(rsnorm-fftnorm))),'normalized_map_rms_difference':float(np.sqrt(np.mean((rsnorm-fftnorm)**2)))}
  result['variants'][name]=rec;(RES/f'v57_pupil_fft_fullwindow_400nm_f{FIBER:02d}_n{NODE:02d}_partial.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(name,json.dumps({'total':total,'windows':[(x['patch'][0],x['capture_fraction_parseval'],x['edge_fraction'],x['normalized_fwhm_nm']) for x in windows],'direct21':rec.get('direct_RS_16k_21x21_1um',{}).get('normalized_map_rms_difference')},ensure_ascii=False),flush=True)
 np.savez_compressed(RES/f'v57_pupil_fft_fullwindow_2048_400nm_f{FIBER:02d}_n{NODE:02d}.npz',**arrays)
 (RES/f'v57_pupil_fft_fullwindow_400nm_f{FIBER:02d}_n{NODE:02d}.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print('saved final',flush=True)
if __name__=='__main__':run()
