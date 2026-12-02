from __future__ import annotations
import sys,json,hashlib,importlib.util,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
spec=importlib.util.spec_from_file_location('fft_core',HERE/'v57_pupil_fft_fullwindow.py');fft=importlib.util.module_from_spec(spec);spec.loader.exec_module(fft)
w=fft.w
TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
N=int(sys.argv[1]) if len(sys.argv)>1 else 37;FIBER=int(sys.argv[2]) if len(sys.argv)>2 else 1;LAM=float(sys.argv[3]) if len(sys.argv)>3 else 400.;ORDER=int(sys.argv[4]) if len(sys.argv)>4 else 56;SUB=float(sys.argv[5]) if len(sys.argv)>5 else .5;NR=int(sys.argv[6]) if len(sys.argv)>6 else 32;NPHI=int(sys.argv[7]) if len(sys.argv)>7 else 64;PATCH=51
fft.LAM=LAM;fft.ORDER=ORDER;fft.FIBER=FIBER;fft.NR=NR;fft.NPHI=NPHI;fft.PIX=9.
SRC=json.loads(TABLE.read_text(encoding='utf-8'))['nodes'];native=[x for x in SRC if int(x['fiber'])==FIBER]
base_x=float(np.median([x['field_x_mm']-x['offset_x_mm'] for x in native]));base_y=float(np.median([x['field_y_mm']-x['offset_y_mm'] for x in native]))
if N==37:
 sources=[{'node':int(x['node']),'source_xy_mm':[float(x['field_x_mm']),float(x['field_y_mm'])],'area_weight':float(x['area_weight']),'source_rule':'v60 actual 37-node disk quadrature'} for x in native]
else:
 # Equal-area sunflower points in the 0.2 mm radius source disk, with equal weights.
 k=np.arange(N,dtype=float);rr=.2*np.sqrt((k+.5)/N);phi=k*(math.pi*(3-math.sqrt(5)));xx=rr*np.cos(phi);yy=rr*np.sin(phi)
 sources=[{'node':int(i+1),'source_xy_mm':[base_x+float(xx[i]),base_y+float(yy[i])],'area_weight':1./N,'source_rule':f'equal-area sunflower disk {N}'} for i in range(N)]
center_origin=np.array([base_x,base_y,0.]);center_chief=w.chief_detector(center_origin,LAM/1000.,ORDER)
if center_chief['status']!='ok':raise RuntimeError(center_chief)
lo=w.chief_detector(center_origin,(LAM-.005)/1000.,ORDER)['xy']*1000.;hi=w.chief_detector(center_origin,(LAM+.005)/1000.,ORDER)['xy']*1000.;disp=(hi-lo)/.01;dhat=disp/np.linalg.norm(disp);center_xy=center_chief['xy']*1000.
det=w.SURF['Fixed_8192_detector'];acc=None;source_meta=[];maps=[];total_weighted=0.;capture_weighted=0.
OUT=RES/'v57_fullcore_runs_20261103'/f'f{FIBER:02d}_{LAM:g}nm_m{ORDER}_N{N}_nr{NR}x{NPHI}_sub{SUB:g}';OUT.mkdir(parents=True,exist_ok=True)
for j,s in enumerate(sources,1):
 origin=np.array([s['source_xy_mm'][0],s['source_xy_mm'][1],0.]);chief=w.chief_detector(origin,LAM/1000.,ORDER)
 if chief['status']!='ok':source_meta.append({'node':s['node'],'status':'chief_fail'});continue
 q0=det['P']+np.r_[chief['xy'],0.]@det['R'].T;q=w.trace_path(origin,[0,0,1],LAM/1000.,ORDER)
 if q['status']!='ok':source_meta.append({'node':s['node'],'status':q['status'],'at':q.get('at')});continue
 p0=q['hits'][-1]['p'];d0=q['direction'];z=float(np.dot(q0-p0,d0));ex=det['R'][:,0]-np.dot(det['R'][:,0],d0)*d0;ex/=np.linalg.norm(ex);ey=np.cross(d0,ex)
 pupil=w.pupil_data(origin,LAM,ORDER,NR,NPHI);F,I,axis,step,total,field=fft.pupil_fft(pupil,p0,q0,d0,ex,ey,z,False)
 pix,meta,qpts,cosdet=fft.window_map(I,axis,det,center_chief['xy'],q0,ex,ey,d0,dhat,PATCH,SUB)
 weight=float(s['area_weight']);
 if acc is None:acc=np.zeros_like(pix,dtype=np.float64)
 acc+=weight*pix;total_weighted+=weight*total;capture_weighted+=weight*float(pix.sum())
 maps.append(weight*pix.astype(np.float32))
 source_meta.append({'node':s['node'],'source_xy_mm':s['source_xy_mm'],'area_weight':weight,'status':'ok','accepted_fraction':pupil['accepted_fraction'],'ray_count':len(pupil['points']),'parseval_power':total,'patch_power':float(pix.sum()),'patch_capture_fraction':float(pix.sum()/max(total,1e-300)),'chief_detector_xy_mm':chief['xy'].tolist(),'dispersion_um_per_nm':float(np.linalg.norm(disp)),'patch_edge_fraction':meta['edge_fraction']})
 nodefile=OUT/f'v57_corepsf_checkpoint_{LAM:g}nm_f{FIBER:02d}_m{ORDER}_N{N}_nr{NR}x{NPHI}_sub{SUB:g}_node{j:03d}.npz'
 np.savez_compressed(nodefile,pixel_map=(weight*pix).astype(np.float32),source_xy_mm=np.asarray(s['source_xy_mm'],dtype=np.float64),area_weight=weight,parseval_power=total,accepted_fraction=pupil['accepted_fraction'],chief_detector_xy_mm=chief['xy'],dispersion_um_per_nm=np.linalg.norm(disp))
 print(f'checkpoint {j}/{N} {nodefile.name}',flush=True)
# Fixed global detector-pixel window, centered on source-center chief ray. The PCHIP calibration is only used to define branch geometry; conversion here uses the independently differentiated chief dispersion.
pxidx=np.asarray(meta['pixel_indices_x'] if 'meta' in locals() else [])
if acc is None:raise RuntimeError('no source PSFs succeeded')
# window_map pixels are centered around the fixed center chief, yielding a single fixed pixel origin.
ix0=int(np.floor((center_xy[0]+w.DET_HALF*1000.)/9.));iy0=int(np.floor((center_xy[1]+w.DET_HALF*1000.)/9.));detmin=-w.DET_HALF*1000.;ix=ix0+np.arange(-(PATCH//2),PATCH//2+1);iy=iy0+np.arange(-(PATCH//2),PATCH//2+1);PX,PY=np.meshgrid(detmin+(ix+.5)*9.,detmin+(iy+.5)*9.)
def profile_fwhm(x,y):
 y=np.asarray(y,float);x=np.asarray(x,float);pk=int(np.argmax(y));h=y[pk]/2;L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
windows=[]
for n in (9,15,21,31,41,51):
 h=n//2;sub=acc[PATCH//2-h:PATCH//2+h+1,PATCH//2-h:PATCH//2+h+1];xx=PX[PATCH//2-h:PATCH//2+h+1,PATCH//2-h:PATCH//2+h+1];yy=PY[PATCH//2-h:PATCH//2+h+1,PATCH//2-h:PATCH//2+h+1];s=(xx-center_xy[0])*dhat[0]+(yy-center_xy[1])*dhat[1];bins=np.floor((s+4.5)/9.).astype(int);ids=np.arange(bins.min(),bins.max()+1);prof=np.asarray([sub[bins==b].sum() for b in ids]);cross=np.array([-dhat[1],dhat[0]]);sc=(xx-center_xy[0])*cross[0]+(yy-center_xy[1])*cross[1];bc=np.floor((sc+4.5)/9.).astype(int);idc=np.arange(bc.min(),bc.max()+1);prc=np.asarray([sub[bc==b].sum() for b in idc]);edge=np.zeros(sub.shape,bool);edge[[0,-1],:]=1;edge[:,[0,-1]]=1
 windows.append({'window_pixels':[n,n],'captured_power':float(sub.sum()),'capture_fraction_parseval':float(sub.sum()/max(total_weighted,1e-300)),'edge_power_fraction':float(sub[edge].sum()/max(sub.sum(),1e-300)),'dispersion_fwhm_um':profile_fwhm(ids*9.,prof),'dispersion_fwhm_nm':None if profile_fwhm(ids*9.,prof) is None else profile_fwhm(ids*9.,prof)/np.linalg.norm(disp),'cross_dispersion_fwhm_um':profile_fwhm(idc*9.,prc),'profile_power':prof.tolist(),'profile_bins':ids.tolist()})
inputs={'v57_zmx_sha256':'DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB','v53_surface_table_sha256':'66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5','source_node_table_sha256':hashlib.sha256(TABLE.read_bytes()).hexdigest().upper(),'wavefront_code_sha256':hashlib.sha256((HERE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'fft_runner_sha256':hashlib.sha256((HERE/'v57_pupil_fft_fullwindow.py').read_bytes()).hexdigest().upper(),'core_runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper()}
out={'identity':'v57 fixed candidate, wavelength/order supplied as command-line parameters, independent Python scalar RS pupil field propagated via zero-padded FFT','source_rule':sources[0]['source_rule'],'fiber':FIBER,'order':ORDER,'wavelength_nm':LAM,'fiber_core_diameter_mm':.4,'area_quadrature_nodes':N,'pupil_node_count':NR*NPHI,'area_weight_rule':'equal area weights; v60 actual 37-node table when N=37, deterministic equal-area sunflower when N=91 or 181','angular_grid':[NR,NPHI],'detector_pixel_um':9.,'subpixel_sampling_um':SUB,'global_fixed_window_center_detector_xy_mm':center_chief['xy'].tolist(),'global_dispersion_um_per_nm':float(np.linalg.norm(disp)),'source_count_successful':sum(x['status']=='ok' for x in source_meta),'source_meta':source_meta,'weighted_parseval_power':total_weighted,'weighted_51x51_captured_power':capture_weighted,'window_convergence':windows,'pixel_map_weighted':acc.tolist(),'weighted_source_pixel_maps':np.asarray(maps,dtype=np.float32).tolist(),'input_sha256':inputs,'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'limits':['one supplied wavelength/order per run; centerline spatial samples and modeled NA only, not the complete 200–600nm band','uniform source-area radiance; NA angular weights are those in current v57 pupil model','scalar unit-reflectivity model; no polarization/coating/unknown solid obstruction','source discretization convergence still to be checked; 37-node v60 weights and synthetic 91/181 rules are not proven exact continuous integrals','FWHM is global fixed-window, 9um pixel-integrated LSF along center dispersion direction; no physical per-order efficiency/assignment'], 'status':'CORE AREA INTEGRATION PROTOTYPE; not full-band acceptance'}
outp=OUT/f'v57_fullcore_psf_fft_{LAM:g}nm_f{FIBER:02d}_m{ORDER}_N{N}_nr{NR}x{NPHI}_sub{SUB:g}.json';outp.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
np.savez_compressed(OUT/f'v57_fullcore_psf_fft_{LAM:g}nm_f{FIBER:02d}_m{ORDER}_N{N}_nr{NR}x{NPHI}_sub{SUB:g}.npz',pixel_map=acc.astype(np.float64),source_pixel_maps=np.asarray(maps,dtype=np.float32),pixel_x_index=ix,pixel_y_index=iy)
print(json.dumps({'fiber':FIBER,'order':ORDER,'N':N,'success':out['source_count_successful'],'windows':[(x['window_pixels'],x['capture_fraction_parseval'],x['edge_power_fraction'],x['dispersion_fwhm_nm']) for x in windows],'json':str(outp)},ensure_ascii=False),flush=True)
