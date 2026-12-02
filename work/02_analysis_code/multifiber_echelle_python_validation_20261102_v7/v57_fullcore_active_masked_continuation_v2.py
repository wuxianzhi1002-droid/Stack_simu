from __future__ import annotations
import json,hashlib,importlib.util,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
spec=importlib.util.spec_from_file_location('fft_core',HERE/'v57_pupil_fft_fullwindow.py');fft=importlib.util.module_from_spec(spec);spec.loader.exec_module(fft);w=fft.w
TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
CACHE=RES/'corepsf_band_v5/f5_365.5_m60_N37_p32x64_s0.5_w101';CACHE_MAN=CACHE/'checkpoint_invalid_unmasked_pixel_pipeline.json'
N=37;FIBER=5;LAM=365.5;ORDER=60;SUB=.5;NR=32;NPHI=64;PATCH=101;PIX=9.
fft.LAM=LAM;fft.ORDER=ORDER;fft.FIBER=FIBER;fft.NR=NR;fft.NPHI=NPHI;fft.PIX=PIX
SRC=json.loads(TABLE.read_text(encoding='utf-8'))['nodes'];native=[x for x in SRC if int(x['fiber'])==FIBER]
base_x=float(np.median([x['field_x_mm']-x['offset_x_mm'] for x in native]));base_y=float(np.median([x['field_y_mm']-x['offset_y_mm'] for x in native]));sources=[{'node':int(x['node']),'source_xy_mm':[float(x['field_x_mm']),float(x['field_y_mm'])],'area_weight':float(x['area_weight'])} for x in native]
center_origin=np.array([base_x,base_y,0.]);center_chief=w.chief_detector(center_origin,LAM/1000.,ORDER);det=w.SURF['Fixed_8192_detector'];center_xy=center_chief['xy']*1000.
lo=w.chief_detector(center_origin,(LAM-.005)/1000.,ORDER)['xy']*1000.;hi=w.chief_detector(center_origin,(LAM+.005)/1000.,ORDER)['xy']*1000.;disp=(hi-lo)/.01;dhat=disp/np.linalg.norm(disp)
# Indices of the fixed global pixel window are derived exactly as in window_map.
ix0=int(np.floor((center_xy[0]+w.DET_HALF*1000.)/PIX));iy0=int(np.floor((center_xy[1]+w.DET_HALF*1000.)/PIX));detmin=-w.DET_HALF*1000.;offset=np.arange(-(PATCH//2),PATCH//2+1);ix=ix0+offset;iy=iy0+offset
def active(i):return (np.asarray(i)>=0)&(np.asarray(i)<8192)
assert active([-1,0,8191,8192]).tolist()==[False,True,True,False]
mask=active(iy)[:,None]&active(ix)[None,:]
assert ix0==8194 and int(active(ix).sum())==48,(ix0,int(active(ix).sum()))
OUT=RES/'corepsf_masked_v8_v2'/'f5_365p5_m60_N37_p32x64_sub0p5_w101';OUT.mkdir(parents=True,exist_ok=True)
# Preserve the precise hashes of every cached partial raw pixel map consumed.
cache_manifest=json.loads(CACHE_MAN.read_text(encoding='utf-8'));cache_hashes={int(Path(x['path']).stem[1:]):x['sha256'] for x in cache_manifest['files']}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def profile_fwhm(x,y):
 y=np.asarray(y,float);x=np.asarray(x,float);pk=int(np.argmax(y));half=y[pk]/2;L=next((i for i in range(pk-1,-1,-1) if y[i]<half<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=half>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(half-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(half-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
acc=np.zeros((PATCH,PATCH),float);total_weighted=0.;source_meta=[];maps=[];cache_used=[];fresh=[]
for j,s in enumerate(sources,1):
 weight=float(s['area_weight'])
 if j in cache_hashes:
  file=CACHE/f'n{j:03d}.npz'
  assert sha(file)==cache_hashes[j]
  with np.load(file) as q:
   raw=np.asarray(q['pixel_map'],float);total=float(q['parseval_power']);accepted=float(q['accepted_fraction']);chiefxy=np.asarray(q['chief_detector_xy_mm'],float);raycount=None
  cache_used.append({'node':j,'path':str(file.relative_to(ROOT)),'sha256':sha(file)})
 else:
  origin=np.array([s['source_xy_mm'][0],s['source_xy_mm'][1],0.]);chief=w.chief_detector(origin,LAM/1000.,ORDER)
  if chief['status']!='ok':raise RuntimeError({'node':j,'chief':chief})
  q0=det['P']+np.r_[chief['xy'],0.]@det['R'].T;trace=w.trace_path(origin,[0,0,1],LAM/1000.,ORDER)
  if trace['status']!='ok':raise RuntimeError({'node':j,'trace':trace})
  p0=trace['hits'][-1]['p'];d0=trace['direction'];z=float(np.dot(q0-p0,d0));ex=det['R'][:,0]-np.dot(det['R'][:,0],d0)*d0;ex/=np.linalg.norm(ex);ey=np.cross(d0,ex)
  pupil=w.pupil_data(origin,LAM,ORDER,NR,NPHI);F,I,axis,step,total,field=fft.pupil_fft(pupil,p0,q0,d0,ex,ey,z,False)
  pix,meta,qpts,cosdet=fft.window_map(I,axis,det,center_chief['xy'],q0,ex,ey,d0,dhat,PATCH,SUB);raw=weight*pix;accepted=float(pupil['accepted_fraction']);chiefxy=chief['xy'];raycount=len(pupil['points'])
  np.savez_compressed(OUT/f'n{j:03d}.npz',pixel_map_unmasked=raw.astype(np.float32),source_xy_mm=np.asarray(s['source_xy_mm']),area_weight=weight,parseval_power=total,accepted_fraction=accepted,chief_detector_xy_mm=chiefxy,dispersion_um_per_nm=np.linalg.norm(disp));fresh.append(j)
 clipped=raw*mask;acc+=clipped;total_weighted+=weight*total;maps.append(clipped.astype(np.float32));source_meta.append({'node':j,'area_weight':weight,'status':'cached_raw_map' if j in cache_hashes else 'computed_raw_map','active_patch_power':float(clipped.sum()),'parseval_power':total,'active_fraction_per_source':float(clipped.sum()/max(weight*total,1e-300)),'accepted_fraction':accepted,'chief_detector_xy_mm':chiefxy.tolist()})
 print(f'processed {j}/{N} masked; cached={j in cache_hashes}',flush=True)
PX,PY=np.meshgrid(detmin+(ix+.5)*PIX,detmin+(iy+.5)*PIX);windows=[]
for n in (9,15,21,31,41,51,61,81,101):
 h=n//2;sl=slice(PATCH//2-h,PATCH//2+h+1);sub=acc[sl,sl];xind=ix[sl];yind=iy[sl];v=active(yind)[:,None]&active(xind)[None,:];xx=PX[sl,sl];yy=PY[sl,sl];sp=(xx-center_xy[0])*dhat[0]+(yy-center_xy[1])*dhat[1];bins=np.floor((sp+PIX/2)/PIX).astype(int);ids=np.arange(bins.min(),bins.max()+1);prof=np.asarray([sub[bins==b].sum() for b in ids]);edge=np.zeros(sub.shape,bool);edge[[0,-1],:]=1;edge[:,[0,-1]]=1;fw=profile_fwhm(ids*PIX,prof)
 windows.append({'window_pixels':n,'requested_shape':[n,n],'valid_active_shape':[int(active(yind).sum()),int(active(xind).sum())],'valid_active_pixel_count':int(v.sum()),'actual_active_pixel_area_um2':float(v.sum()*PIX*PIX),'masked_captured_power':float(sub.sum()),'masked_capture_fraction_parseval':float(sub.sum()/max(total_weighted,1e-300)),'masked_edge_fraction':float(sub[edge].sum()/max(sub.sum(),1e-300)),'dispersion_fwhm_um':fw,'dispersion_fwhm_nm':None if fw is None else fw/np.linalg.norm(disp),'profile_bins':ids.tolist(),'profile_power':prof.tolist()})
inputs={'cache_manifest_sha256':sha(CACHE_MAN),'v57_zmx_sha256':'DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB','v53_surface_table_sha256':'66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5','v60_source_table_sha256':sha(TABLE),'wavefront_code_sha256':sha(HERE/'wavefront_huygens_pilot.py'),'fft_code_sha256':sha(HERE/'v57_pupil_fft_fullwindow.py'),'runner_sha256':sha(Path(__file__))}
out={'identity':'v57 f5/365.5nm/m60 full-core scalar PSF; active 8192x8192 detector mask applied before extraction','model_scope':'same fixed global pixel indices as original map; all samples with ix or iy outside 0..8191 set to zero; no renormalization','cache_source':'28 raw per-source maps from interrupted v7 unmasked window run; cached map pixels reused only then clipped by active-index mask. Nodes 29-37 recomputed with same pupil/FFT settings.','geometry':{'fiber_center_mm':[base_x,base_y],'chief_xy_mm':center_xy.tolist(),'center_pixel_index_xy':[ix0,iy0],'patch_indices_x':[int(ix.min()),int(ix.max())],'patch_indices_y':[int(iy.min()),int(iy.max())],'valid_active_x_pixels':int(active(ix).sum()),'valid_active_y_pixels':int(active(iy).sum()),'active_mask_unit_case':{'indices':[-1,0,8191,8192],'valid':[False,True,True,False]}},'settings':{'source_nodes':37,'area_weights':'v60 equal 1/37','NA_pupil_grid':[NR,NPHI],'FFT_shape':[2048,2048],'subpixel_um':SUB,'global_patch_pixels':PATCH,'pixel_um':PIX},'total_source_parseval_power':total_weighted,'windows':windows,'source_meta':source_meta,'cache_nodes_used':cache_used,'fresh_nodes_computed':fresh,'input_sha256':inputs,'status':'MASKED LOCAL EDGE-ANCHOR; window convergence/capture assessed; not fullband qualification'}
outp=OUT/'result.json';outp.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');npz=OUT/'result.npz';np.savez_compressed(npz,pixel_map_active=acc.astype(np.float64),source_pixel_maps_active=np.asarray(maps,dtype=np.float32),active_mask=mask,pixel_x_index=ix,pixel_y_index=iy)
print(json.dumps({'json':str(outp),'json_sha256':sha(outp),'npz_sha256':sha(npz),'cached_nodes':len(cache_used),'fresh_nodes':fresh,'windows':[(x['window_pixels'],x['valid_active_pixel_count'],x['masked_capture_fraction_parseval'],x['dispersion_fwhm_nm']) for x in windows]},ensure_ascii=False),flush=True)
