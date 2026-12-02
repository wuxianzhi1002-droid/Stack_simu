from __future__ import annotations
import sys,json,hashlib,importlib.util,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
spec=importlib.util.spec_from_file_location('fft_core',HERE/'v57_pupil_fft_fullwindow.py');fft=importlib.util.module_from_spec(spec);spec.loader.exec_module(fft);w=fft.w
TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
N=int(sys.argv[1]) if len(sys.argv)>1 else 37;FIBER=int(sys.argv[2]) if len(sys.argv)>2 else 5;LAM=float(sys.argv[3]) if len(sys.argv)>3 else 365.5;ORDER=int(sys.argv[4]) if len(sys.argv)>4 else 61;SUB=float(sys.argv[5]) if len(sys.argv)>5 else .5;NR=int(sys.argv[6]) if len(sys.argv)>6 else 32;NPHI=int(sys.argv[7]) if len(sys.argv)>7 else 64;PATCH=101;PIX=9.
fft.LAM=LAM;fft.ORDER=ORDER;fft.FIBER=FIBER;fft.NR=NR;fft.NPHI=NPHI;fft.PIX=PIX
TABLE_DATA=json.loads(TABLE.read_text(encoding='utf-8'));SRC=TABLE_DATA['nodes'];native=[x for x in SRC if int(x['fiber'])==FIBER];bx=float(np.median([x['field_x_mm']-x['offset_x_mm'] for x in native]));by=float(np.median([x['field_y_mm']-x['offset_y_mm'] for x in native]))
if N==37:
 nodes=[{'node':int(x['node']),'field_x_mm':float(x['field_x_mm']),'field_y_mm':float(x['field_y_mm']),'area_weight':float(x['area_weight'])} for x in native];source_rule='v60 actual 37-node quadrature, original equal weights'
else:
 k=np.arange(N,dtype=float);rr=.2*np.sqrt((k+.5)/N);phi=k*(math.pi*(3-math.sqrt(5)));nodes=[{'node':int(i+1),'field_x_mm':bx+float(rr[i]*np.cos(phi[i])),'field_y_mm':by+float(rr[i]*np.sin(phi[i])),'area_weight':1./N} for i in range(N)];source_rule=f'equal-area sunflower disk quadrature N={N}, uniform 0.4mm diameter core'
center_origin=np.array([bx,by,0.]);center=w.chief_detector(center_origin,LAM/1000.,ORDER)
if center['status']!='ok':raise RuntimeError(center)
lo=w.chief_detector(center_origin,(LAM-.005)/1000.,ORDER)['xy']*1000.;hi=w.chief_detector(center_origin,(LAM+.005)/1000.,ORDER)['xy']*1000.;disp=(hi-lo)/.01;dhat=disp/np.linalg.norm(disp);center_xy=center['xy']*1000.;det=w.SURF['Fixed_8192_detector'];detmin=-w.DET_HALF*1000.;ix0=int(np.floor((center_xy[0]+w.DET_HALF*1000.)/PIX));iy0=int(np.floor((center_xy[1]+w.DET_HALF*1000.)/PIX));offs=np.arange(-(PATCH//2),PATCH//2+1);ix=ix0+offs;iy=iy0+offs
def valid(i):return (np.asarray(i)>=0)&(np.asarray(i)<8192)
assert valid([-1,0,8191,8192]).tolist()==[False,True,True,False]
mask=valid(iy)[:,None]&valid(ix)[None,:]
OUT=RES/'corepsf_masked_quadrature_v1'/f'f{FIBER}_{LAM:g}_m{ORDER}_N{N}_p{NR}x{NPHI}_s{SUB:g}_w{PATCH}';OUT.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def fwhm(x,y):
 y=np.asarray(y,float);x=np.asarray(x,float);pk=int(np.argmax(y));h=y[pk]/2;L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(x[L+1]-x[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(x[R+1]-x[R]);return float(xr-xl)
acc=np.zeros((PATCH,PATCH),float);totalw=0.;maps=[];meta=[];success=0
for j,s in enumerate(nodes,1):
 wt=float(s['area_weight']);origin=np.array([s['field_x_mm'],s['field_y_mm'],0.]);chief=w.chief_detector(origin,LAM/1000.,ORDER)
 if chief['status']!='ok':meta.append({'node':j,'status':'chief_fail'});continue
 q0=det['P']+np.r_[chief['xy'],0.]@det['R'].T;tr=w.trace_path(origin,[0,0,1],LAM/1000.,ORDER)
 if tr['status']!='ok':meta.append({'node':j,'status':'trace_fail','at':tr.get('at')});continue
 p0=tr['hits'][-1]['p'];d0=tr['direction'];z=float(np.dot(q0-p0,d0));ex=det['R'][:,0]-np.dot(det['R'][:,0],d0)*d0;ex/=np.linalg.norm(ex);ey=np.cross(d0,ex)
 pupil=w.pupil_data(origin,LAM,ORDER,NR,NPHI);F,I,axis,step,total,field=fft.pupil_fft(pupil,p0,q0,d0,ex,ey,z,False);pix,pm,qpts,cosdet=fft.window_map(I,axis,det,center['xy'],q0,ex,ey,d0,dhat,PATCH,SUB);raw=wt*pix;clipped=raw*mask;acc+=clipped;totalw+=wt*total;maps.append(clipped.astype(np.float32));success+=1
 np.savez_compressed(OUT/f'n{j:03d}.npz',pixel_map_active=clipped.astype(np.float32),pixel_map_unmasked=raw.astype(np.float32),source_xy_mm=np.asarray([s['field_x_mm'],s['field_y_mm']]),area_weight=wt,parseval_power=total,accepted_fraction=pupil['accepted_fraction'],chief_xy_mm=chief['xy'])
 meta.append({'node':int(s['node']),'status':'ok','area_weight':wt,'parseval_power':total,'clipped_window_power':float(clipped.sum()),'clipped_fraction_source_parseval':float(clipped.sum()/max(wt*total,1e-300)),'chief_xy_mm':chief['xy'].tolist(),'accepted_fraction':pupil['accepted_fraction'],'source_xy_mm':[float(s['field_x_mm']),float(s['field_y_mm'])]});(OUT/'partial_checkpoint.json').write_text(json.dumps({'completed_nodes':j,'source_nodes':N,'source_rule':source_rule,'source_meta':meta},indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(f'node {j}/{N}',flush=True)
PX,PY=np.meshgrid(detmin+(ix+.5)*PIX,detmin+(iy+.5)*PIX);windows=[]
for n in (9,15,21,31,41,51,61,81,101):
 h=n//2;sl=slice(PATCH//2-h,PATCH//2+h+1);sub=acc[sl,sl];xi=ix[sl];yi=iy[sl];vm=valid(yi)[:,None]&valid(xi)[None,:];xx=PX[sl,sl];yy=PY[sl,sl];scoord=(xx-center_xy[0])*dhat[0]+(yy-center_xy[1])*dhat[1];bins=np.floor((scoord+PIX/2)/PIX).astype(int);ids=np.arange(bins.min(),bins.max()+1);prof=np.asarray([sub[bins==b].sum() for b in ids]);edge=np.zeros(sub.shape,bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True;fw=fwhm(ids*PIX,prof)
 windows.append({'window_px':n,'valid_active_shape_px':[int(valid(yi).sum()),int(valid(xi).sum())],'valid_active_count':int(vm.sum()),'capture_power':float(sub.sum()),'capture_fraction_parseval':float(sub.sum()/max(totalw,1e-300)),'edge_fraction':float(sub[edge].sum()/max(sub.sum(),1e-300)),'fwhm_um':fw,'fwhm_nm':None if fw is None else fw/np.linalg.norm(disp),'profile_bins':ids.tolist(),'profile_power':prof.tolist()})
inputs={'runner_sha256':sha(Path(__file__)),'v57_zmx_sha256':'DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB','v53_surface_table_sha256':'66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5','v60_source_table_sha256':sha(TABLE),'wavefront_code_sha256':sha(HERE/'wavefront_huygens_pilot.py'),'fft_code_sha256':sha(HERE/'v57_pupil_fft_fullwindow.py')}
out={'identity':'v57 independent finite-core scalar PSF, active-detector-masked pixels','fiber':FIBER,'wavelength_nm':LAM,'order':ORDER,'source_nodes':len(nodes),'source_success':success,'source_area_weights':source_rule,'fiber_center_mm':[bx,by],'chief_detector_xy_mm':center_xy.tolist(),'center_pixel_index_xy':[ix0,iy0],'valid_patch_shape_px':[int(valid(iy).sum()),int(valid(ix).sum())],'detector_pixels':8192,'pixel_pitch_um':PIX,'pupil_grid':[NR,NPHI],'subpixel_um':SUB,'patch_pixels':PATCH,'mask_rule':'Set every pixel with global ix/iy outside [0,8191] to zero; preserve absolute weights, never renormalize','total_parseval_power':totalw,'windows':windows,'source_meta':meta,'input_sha256':inputs,'status':'LOCAL ORDER PSF/LSF; no physical order efficiency or fullband qualification'}
outp=OUT/'result.json';outp.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');npz=OUT/'result.npz';np.savez_compressed(npz,pixel_map_active=acc,source_pixel_maps_active=np.asarray(maps,dtype=np.float32),active_mask=mask,pixel_x_index=ix,pixel_y_index=iy);print(json.dumps({'json':str(outp),'sha':sha(outp),'npz_sha':sha(npz),'success':success,'valid_shape':out['valid_patch_shape_px'],'windows':[(x['window_px'],x['capture_fraction_parseval'],x['fwhm_nm']) for x in windows]},ensure_ascii=False),flush=True)
