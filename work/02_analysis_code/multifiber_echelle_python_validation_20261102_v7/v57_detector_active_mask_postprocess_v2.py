from __future__ import annotations
import json,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]; RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
import sys;sys.path.insert(0,str(HERE));import wavefront_huygens_pilot as w
IN=RES/'corepsf_band_v5/f5_365.5_m60_N37_p32x64_s0.5/result.json'
OUT=RES/'corepsf_band_v5/f5_365.5_m60_N37_p32x64_s0.5/active_mask_postprocess_v2.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def mask_global_indices(i):return (np.asarray(i)>=0)&(np.asarray(i)<8192)
# Boundary unit control: exact first/last valid detector pixels and adjacent outside indices.
assert mask_global_indices([-1,0,8191,8192]).tolist()==[False,True,True,False]
D=json.loads(IN.read_text(encoding='utf-8'));A=np.asarray(D['pixel_map_weighted'],dtype=np.float64);PATCH=A.shape[0]
assert A.shape==(51,51),A.shape
f=int(D['fiber']);lam=float(D['wavelength_nm']);order=int(D['order']);src=json.loads((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_text(encoding='utf-8'))['nodes'];nodes=[q for q in src if int(q['fiber'])==f]
base_x=float(np.median([q['field_x_mm']-q['offset_x_mm'] for q in nodes]));base_y=float(np.median([q['field_y_mm']-q['offset_y_mm'] for q in nodes]));origin=np.array([base_x,base_y,0.])
center=w.chief_detector(origin,lam/1000.,order)['xy'];lo=w.chief_detector(origin,(lam-.005)/1000.,order)['xy']*1000.;hi=w.chief_detector(origin,(lam+.005)/1000.,order)['xy']*1000.;disp=(hi-lo)/.01;dhat=disp/np.linalg.norm(disp)
detmin=-w.DET_HALF*1000.;ix0=int(np.floor((center[0]*1000.-detmin)/9.));iy0=int(np.floor((center[1]*1000.-detmin)/9.));offset=np.arange(-(PATCH//2),PATCH//2+1);ix=ix0+offset;iy=iy0+offset;mask=mask_global_indices(iy)[:,None]&mask_global_indices(ix)[None,:]
masked=A*mask
windows=[]
for n in (9,15,21,31,41,51):
 h=n//2;sl=slice(PATCH//2-h,PATCH//2+h+1);sub=masked[sl,sl];xind=ix[sl];yind=iy[sl];valid=mask_global_indices(xind)[None,:]&mask_global_indices(yind)[:,None];px=detmin+(xind+.5)*9.;py=detmin+(yind+.5)*9.;XX,YY=np.meshgrid(px,py);ss=(XX-center[0]*1000.)*dhat[0]+(YY-center[1]*1000.)*dhat[1];bins=np.floor((ss+4.5)/9.).astype(int);ids=np.arange(bins.min(),bins.max()+1);prof=np.asarray([sub[bins==b].sum() for b in ids]);edges=np.zeros(sub.shape,bool);edges[[0,-1],:]=True;edges[:,[0,-1]]=True
 def fwhm(x,y):
  y=np.asarray(y,float);x=np.asarray(x,float);pk=int(np.argmax(y));half=y[pk]/2;L=next((k for k in range(pk-1,-1,-1) if y[k]<half<=y[k+1]),None);R=next((k for k in range(pk,len(y)-1) if y[k]>=half>y[k+1]),None)
  if L is None or R is None:return None
  xl=x[L]+(half-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(half-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
 fw=fwhm(ids*9.,prof);windows.append({'window_px':n,'window_shape_px':list(sub.shape),'valid_active_pixel_count':int(valid.sum()),'geometric_active_window_shape_px':[int(mask_global_indices(yind).sum()),int(mask_global_indices(xind).sum())],'pixel_area_um2':float(valid.sum()*81.),'masked_capture_power':float(sub.sum()),'masked_capture_fraction_parseval':float(sub.sum()/D['weighted_parseval_power']),'masked_edge_ring_fraction':float(sub[edges].sum()/max(sub.sum(),1e-300)),'dispersion_fwhm_um':fw,'dispersion_fwhm_nm':None if fw is None else fw/np.linalg.norm(disp),'profile_bins':ids.tolist(),'profile_power':prof.tolist()})
# Independent explicit edge-window shape check for chief at f5 edge: center pixel index is the last detector column.
assert ix0==8194,ix0;assert int(mask_global_indices(ix).sum())==23,(ix0,mask_global_indices(ix).sum())
out={'identity':'v57 f5/365.5nm/m60, physical active-array mask postprocessing of preserved 51x51 full-core intensity map','runner_sha256':sha(Path(__file__).read_bytes()),'input_json':str(IN.relative_to(ROOT)),'input_json_sha256':sha(IN),'v57_zmx_sha256':'DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB','v60_source_table_sha256':sha(ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'),'detector_pixels':8192,'detector_pixel_pitch_um':9.,'chief_detector_xy_mm':center.tolist(),'global_center_pixel_index_xy':[ix0,iy0],'window_center_rule':'fixed source-fiber physical center (median of field_x-offset_x, field_y-offset_y), not the node21 centerline spot','patch_global_x_indices':ix.tolist(),'patch_global_y_indices':iy.tolist(),'active_valid_x_pixels':int(mask_global_indices(ix).sum()),'active_valid_y_pixels':int(mask_global_indices(iy).sum()),'active_mask_boundary_unit_case':{'indices':[-1,0,8191,8192],'mask':[False,True,True,False]},'masked_capture_method':'set PSF pixel samples to zero whenever global detector x or y index is outside [0,8191]; preserve unnormalized pixel power; do not renormalize clipped flux','global_dispersion_vector_um_per_nm':disp.tolist(),'global_dispersion_um_per_nm':float(np.linalg.norm(disp)),'windows':windows,'status':'MASKED EDGE-ANCHOR POSTPROCESS; still only 37 spatial nodes, one λ/order, no NA convergence or whole-band bound'}
OUT.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');npz=OUT.with_suffix('.npz');np.savez_compressed(npz,unmasked=A,active_mask=mask,masked=masked,pixel_x_index=ix,pixel_y_index=iy)
print(json.dumps({'output':str(OUT),'json_sha256':sha(OUT),'npz_sha256':sha(npz),'valid_x':int(mask_global_indices(ix).sum()),'windows':[(x['window_px'],x['masked_capture_fraction_parseval'],x['dispersion_fwhm_nm']) for x in windows]},ensure_ascii=False),flush=True)
