from __future__ import annotations
import importlib.util, json
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import Delaunay
from scipy.ndimage import map_coordinates

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
spec=importlib.util.spec_from_file_location('wavefront_pilot',HERE/'wavefront_huygens_pilot.py')
w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
LAM_NM=400.0; ORDER=56; FIBER=1; NODE=21
NR=128; NPHI=128; PATCH=9; PIX_UM=9.0; SUB_UM=1.0
GRID_N=512; GRID_DX_MM=0.15; PAD_N=2048

def fwhm(x,y):
    y=np.asarray(y,float);x=np.asarray(x,float);pk=int(np.argmax(y));h=y[pk]/2
    left=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None)
    right=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
    if left is None or right is None:return None
    xl=x[left]+(h-y[left])*(x[left+1]-x[left])/(y[left+1]-y[left])
    xr=x[right]+(h-y[right])*(x[right+1]-x[right])/(y[right+1]-y[right])
    return float(xr-xl)

def profiles(pixel_map,px,py,chief_um,disp_hat):
    cross_hat=np.array([-disp_hat[1],disp_hat[0]])
    center=chief_um
    PX,PY=np.meshgrid(px,py)
    out={}
    for label,axis in [('dispersion',disp_hat),('cross_dispersion',cross_hat)]:
        ss=(PX-center[0])*axis[0]+(PY-center[1])*axis[1]
        bins=np.floor((ss+PIX_UM/2)/PIX_UM).astype(int)
        ids=np.arange(bins.min(),bins.max()+1)
        pr=np.array([pixel_map[bins==b].sum() for b in ids])
        out[label]={'fwhm_um':fwhm(ids*PIX_UM,pr),'profile':pr.tolist()}
    return out

def fft_map(pupil, p0, q0, d0, ex, ey, detector, chief_xy, zero_opd=False):
    lam_mm=LAM_NM*1e-6; z=float(np.dot(q0-p0,d0)); P=pupil['points'];N=pupil['normals'];A=pupil['area'];wt=pupil['weights']
    coords=np.column_stack(((P-p0)@ex,(P-p0)@ey))
    r0=np.linalg.norm(q0[None,:]-P,axis=1);cos0=np.abs(np.einsum('ij,ij->i',(q0[None,:]-P)/r0[:,None],N));cosplane=np.abs(N@d0)
    phase=np.zeros(len(P)) if zero_opd else pupil['opls']+r0
    phase=phase-np.average(phase,weights=wt)
    density=np.sqrt(wt/A)*(cos0/np.maximum(cosplane,1e-12))*(z/r0)
    vals=density*np.exp(2j*np.pi/lam_mm*phase)
    tri=Delaunay(coords)
    interp=LinearNDInterpolator(tri,vals,fill_value=0.0)
    gx=(np.arange(GRID_N)-GRID_N//2)*GRID_DX_MM
    X,Y=np.meshgrid(gx,gx,indexing='xy');sample=interp(np.column_stack((X.ravel(),Y.ravel()))).reshape(GRID_N,GRID_N)
    sample=np.nan_to_num(sample,nan=0.0)
    pad=np.zeros((PAD_N,PAD_N),dtype=np.complex128);st=(PAD_N-GRID_N)//2
    pad[st:st+GRID_N,st:st+GRID_N]=sample*GRID_DX_MM**2
    F=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(pad)))
    freq=np.fft.fftshift(np.fft.fftfreq(PAD_N,d=GRID_DX_MM));out_mm=lam_mm*z*freq;dxout=float(out_mm[1]-out_mm[0])
    I=np.abs(F)**2/(lam_mm*z)**2
    # Fixed detector patch and true chief-ray subpixel phase.
    detmin=-w.DET_HALF*1000.;center_um=chief_xy*1000.
    ix0=int(round((center_um[0]-detmin)/PIX_UM-.5));iy0=int(round((center_um[1]-detmin)/PIX_UM-.5))
    off=np.arange(-PATCH//2+1,PATCH//2+1);ix=ix0+off;iy=iy0+off
    valsub=np.arange(int(PIX_UM/SUB_UM))+.5
    xs=detmin+ix[:,None]*PIX_UM+valsub[None,:]*SUB_UM
    ys=detmin+iy[:,None]*PIX_UM+valsub[None,:]*SUB_UM
    XX,YY=np.meshgrid(xs.ravel(),ys.ravel())
    local=np.column_stack((XX.ravel()/1000.,YY.ravel()/1000.,np.zeros(XX.size)))
    qpts=detector['P']+local@detector['R'].T
    trans=np.column_stack(((qpts-q0)@ex,(qpts-q0)@ey))*1000.
    ix_fft=trans[:,0]/(dxout*1000.)+PAD_N/2
    iy_fft=trans[:,1]/(dxout*1000.)+PAD_N/2
    sampled=map_coordinates(I,np.vstack((iy_fft,ix_fft)),order=1,mode='constant',cval=0.0).reshape(len(ys.ravel()),len(xs.ravel()))
    pix=sampled.reshape(PATCH,len(valsub),PATCH,len(valsub)).sum(axis=(1,3))*((SUB_UM/1000.)**2)
    total=float(I.sum()*dxout**2)
    captured=float(pix.sum()/max(total,1e-300))
    return {'pixel_map':pix,'captured_fraction_patch':captured,'total_power_parseval_grid':total,'raw_patch_power':float(pix.sum()),'fft_image_step_um':dxout*1000.,'pupil_raster_step_mm':GRID_DX_MM,'pupil_grid_samples':GRID_N,'fft_padded_samples':PAD_N,'pupil_hull_sample_fraction':float(np.count_nonzero(np.abs(sample)>0)/sample.size)}

def direct_map(pupil,qpoints,zero_opd,q0):
    pd=dict(pupil)
    if zero_opd:pd['opls']=-np.linalg.norm(q0[None,:]-pd['points'],axis=1)
    U=w.rs_field(pd,qpoints,LAM_NM,chunk=32)
    return np.abs(U)**2

def run():
    src=next(q for q in w.g.load(ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json')['nodes'] if q['fiber']==FIBER and q['node']==NODE)
    origin=np.array([src['field_x_mm'],src['field_y_mm'],0.])
    chief=w.chief_detector(origin,LAM_NM/1000.,ORDER);det=w.SURF['Fixed_8192_detector']
    q0=det['P']+np.r_[chief['xy'],0.]@det['R'].T
    qchief=w.trace_path(origin,[0,0,1],LAM_NM/1000.,ORDER);p0=qchief['hits'][-1]['p'];d0=qchief['direction']
    ex=det['R'][:,0]-np.dot(det['R'][:,0],d0)*d0;ex/=np.linalg.norm(ex);ey=np.cross(d0,ex)
    if np.dot(ey,det['R'][:,1])<0:ey=-ey
    cminus=w.chief_detector(origin,(LAM_NM-.005)/1000.,ORDER)['xy']*1000.;cplus=w.chief_detector(origin,(LAM_NM+.005)/1000.,ORDER)['xy']*1000.
    disp=(cplus-cminus)/.01;disp_hat=disp/np.linalg.norm(disp)
    pupil=w.pupil_data(origin,LAM_NM,ORDER,NR,NPHI)
    lam_mm=LAM_NM*1e-6
    detmin=-w.DET_HALF*1000.;center_um=chief['xy']*1000.
    ix0=int(round((center_um[0]-detmin)/PIX_UM-.5));iy0=int(round((center_um[1]-detmin)/PIX_UM-.5))
    off=np.arange(-PATCH//2+1,PATCH//2+1);ix=ix0+off;iy=iy0+off;sv=np.arange(int(PIX_UM/SUB_UM))+.5
    xs=detmin+ix[:,None]*PIX_UM+sv[None,:]*SUB_UM;ys=detmin+iy[:,None]*PIX_UM+sv[None,:]*SUB_UM
    XX,YY=np.meshgrid(xs.ravel(),ys.ravel());local=np.column_stack((XX.ravel()/1000.,YY.ravel()/1000.,np.zeros(XX.size)));qpts=det['P']+local@det['R'].T
    base={'wavelength_nm':LAM_NM,'order':ORDER,'fiber':FIBER,'node':NODE,'source_xy_mm':origin.tolist(),'angular_grid':[NR,NPHI],'ray_count':len(pupil['points']),'accepted_fraction':pupil['accepted_fraction'],'ray_failures':pupil['fail'],'pixel_patch':[PATCH,PATCH],'pixel_um':PIX_UM,'subpixel_um':SUB_UM,'chief_detector_xy_mm':chief['xy'].tolist(),'dispersion_um_per_nm':float(np.linalg.norm(disp)),'pupil_area_surface_mm2':float(pupil['area'].sum()),'fft_assumptions':['scalar field','uniform unpolarized unit-reflectivity pupil','Fresnel/Fourier propagation from projected Camera_OAP exit pupil plane','ray-cell amplitudes mapped from source angular weights and Delaunay surface areas','linear interpolation of complex pupil field to uniform grid','FFT output intensity bilinearly sampled at fixed detector subpixels'],'native_anchor':json.loads((RES/'wavefront_pilot_v57_400nm_f01_n21_1024rays_patch21.json').read_text())}
    out={'metadata':base,'variants':{}}
    for label,zero in [('zero_opd',True),('actual_opd',False)]:
        ff=fft_map(pupil,p0,q0,d0,ex,ey,det,chief['xy'],zero_opd=zero)
        dm=direct_map(pupil,qpts,zero,q0).reshape(len(ys.ravel()),len(xs.ravel()))
        dmap=dm.reshape(PATCH,len(sv),PATCH,len(sv)).sum(axis=(1,3))*((SUB_UM/1000.)**2)
        px=detmin+(ix+.5)*PIX_UM;py=detmin+(iy+.5)*PIX_UM
        fprof=profiles(ff['pixel_map'],px,py,center_um,disp_hat);dprof=profiles(dmap,px,py,center_um,disp_hat)
        fn=ff['pixel_map']/max(ff['pixel_map'].max(),1e-300);dn=dmap/max(dmap.max(),1e-300)
        rec={'fft':{k:v for k,v in ff.items() if k!='pixel_map'},'fft_pixel_map':ff['pixel_map'].tolist(),'direct_rs_pixel_map':dmap.tolist(),'fft_profiles':fprof,'direct_rs_profiles':dprof,'direct_rs_patch_power_raw':float(dmap.sum()),'normalized_map_max_abs_difference':float(np.max(np.abs(fn-dn))),'normalized_map_rms_difference':float(np.sqrt(np.mean((fn-dn)**2)))}
        out['variants'][label]=rec
        (RES/'v57_pupil_fft_crosscheck_400nm_f01_n21_partial.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print(label,json.dumps({'fft_FWHM_um':{k:v['fwhm_um'] for k,v in fprof.items()},'rs_FWHM_um':{k:v['fwhm_um'] for k,v in dprof.items()},'fft_capture_fraction':ff['captured_fraction_patch'],'map_max_error':rec['normalized_map_max_abs_difference'],'map_rms_error':rec['normalized_map_rms_difference']},ensure_ascii=False),flush=True)
    (RES/'v57_pupil_fft_crosscheck_400nm_f01_n21.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('saved final',flush=True)

if __name__=='__main__':run()
