from __future__ import annotations
import argparse,hashlib,importlib.util,json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path.cwd();RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
DEFAULT=RES/'v57_numba_fullcore_p401_v3_f5_400nm_m56'
WAVE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py'
TAB=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest().upper()
def crossings(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);pk=int(np.argmax(y));h=float(y[pk]/2)
 L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None)
 R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 xl=None if L is None else float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]))
 xr=None if R is None else float(x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R]-y[R+1]))
 valid=xl is not None and xr is not None and xr>xl
 return {'peak_bin':pk,'peak_x_um':float(x[pk]),'left_crossing_um':xl,'right_crossing_um':xr,'fwhm_um':xr-xl if valid else None,'invalid_reason':None if valid else 'missing_or_reversed_half_crossing'}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run-dir',type=Path,default=DEFAULT);a=ap.parse_args();d=a.run_dir if a.run_dir.is_absolute() else ROOT/a.run_dir
 manifest=json.loads((d/'manifest.json').read_text(encoding='utf-8'));cp=json.loads((d/'checkpoint.json').read_text(encoding='utf-8'))
 if cp.get('status')!='ALL_NODE_MAPS_COMPLETE_AWAIT_PROFILE_AUDIT' or len(cp.get('completed_nodes',{}))!=37:raise RuntimeError('full37 checkpoint is not complete')
 if cp.get('input_sha256')!=manifest.get('inputs_sha256'):raise RuntimeError('manifest/checkpoint input binding mismatch')
 source=json.loads(TAB.read_text(encoding='utf-8')); rows=sorted((x for x in source['nodes'] if int(x['fiber'])==5),key=lambda x:int(x['node']))
 if len(rows)!=37:raise RuntimeError('source table does not contain full37 fiber5')
 maps=[];profiles=[];weights=[];node_hashes=[];base_x=None;base_y=None;base_profile_x=None
 for k,row in enumerate(rows,1):
  npz=d/f'node_{k:02d}.npz';meta_path=d/f'node_{k:02d}.json'
  if not npz.exists() or not meta_path.exists():raise FileNotFoundError(f'missing completed node {k}')
  meta=json.loads(meta_path.read_text(encoding='utf-8'));z=np.load(npz);m=z['pixel_map'].astype(float);p=z['profile'].astype(float);x=z['profile_x_um'].astype(float);ix=z['pixel_x_index'];iy=z['pixel_y_index'];w=float(row['area_weight'])
  if meta['node']!=k or meta['npz_sha256']!=sha(npz) or cp['completed_nodes'][str(k)]['npz_sha256']!=sha(npz):raise RuntimeError(f'node {k}: checkpoint/hash binding mismatch')
  if m.shape!=(401,401) or p.shape!=x.shape:raise RuntimeError(f'node {k}: map/profile shape mismatch')
  if not np.isclose(float(z['area_weight']),w,rtol=0,atol=1e-14):raise RuntimeError(f'node {k}: source area weight mismatch')
  if base_x is None:base_x=ix.copy();base_y=iy.copy();base_profile_x=x.copy();fixed_geo=meta['fixed_geometry']
  elif not(np.array_equal(ix,base_x) and np.array_equal(iy,base_y) and np.array_equal(x,base_profile_x)):raise RuntimeError(f'node {k}: fixed sensor pixels or projection bins differ')
  maps.append(m);profiles.append(p);weights.append(w);node_hashes.append({'node':k,'npz_sha256':sha(npz),'weight':w,'roi_edge_fraction':meta['roi_edge_fraction']})
 weights=np.asarray(weights,float);w_norm=weights/weights.sum();stack=np.asarray(maps);agg=np.tensordot(w_norm,stack,axes=(0,0));aggp=np.tensordot(w_norm,np.asarray(profiles),axes=(0,0))
 # Rebuild projected binning independently from fixed detector pixels and shared calibrated axis.
 cx,cy=fixed_geo['center_mm'];dx,dy=fixed_geo['dispersion_unit'];px=-36.864+(base_x+.5)*.009;py=-36.864+(base_y+.5)*.009;XX,YY=np.meshgrid(px,py);proj=((np.column_stack((XX.ravel(),YY.ravel()))-np.array([cx,cy])[None,:])@np.array([dx,dy]))*1000.;edges=np.asarray(fixed_geo['bin_edges_um']);reprofile=np.histogram(proj,bins=edges,weights=agg.ravel()*81.)[0]
 profile_abs=float(np.max(np.abs(reprofile-aggp)));profile_rel=float(np.max(np.abs(reprofile-aggp)/np.maximum(np.abs(aggp),1e-300)))
 fwhm=crossings(base_profile_x,aggp);edge=(agg[0].sum()+agg[-1].sum()+agg[1:-1,0].sum()+agg[1:-1,-1].sum())/max(agg.sum(),1e-300)
 spec=importlib.util.spec_from_file_location('wavefront_audit',WAVE);wm=importlib.util.module_from_spec(spec);spec.loader.exec_module(wm)
 fibers=[r for r in rows];fc=np.array([np.median([r['field_x_mm']-r['offset_x_mm'] for r in fibers]),np.median([r['field_y_mm']-r['offset_y_mm'] for r in fibers]),0.])
 cals=np.arange(394.,406.00001,.125);cals=cals[np.abs(cals-400.)>1e-9];xy=np.array([wm.chief_detector(fc,float(t)/1000.,56)['xy'] for t in cals]);px=PchipInterpolator(cals,xy[:,0]);py=PchipInterpolator(cals,xy[:,1]);disp=float(np.hypot(px.derivative()(400.),py.derivative()(400.))*1000.)
 out={'identity':'full37 Numba p401 fixed-pixel profile/FWHM aggregation; diagnostic only','status':'DIAGNOSTIC_NOT_ACCEPTANCE','run_manifest_sha256':sha(d/'manifest.json'),'run_checkpoint_sha256':sha(d/'checkpoint.json'),'run_dir':str(d.relative_to(ROOT)),'physical_key':manifest['physical_key'],'node_hashes_and_weights':node_hashes,'raw_weight_sum':float(weights.sum()),'normalized_weight_sum':float(w_norm.sum()),'aggregate_map_shape':list(agg.shape),'aggregate_pixel_power':float(agg.sum()*81.),'weighted_profile_integral':float(aggp.sum()),'map_rebuilt_profile_max_abs_error':profile_abs,'map_rebuilt_profile_max_relative_error':profile_rel,'profile_to_map_power_ratio':float(aggp.sum()/max(agg.sum()*81.,1e-300)),'fixed_profile_bins':len(aggp),'aggregate_roi_edge_fraction':float(edge),'aggregate_fwhm_um':fwhm,'calibrated_dispersion_um_per_nm':disp,'aggregate_fwhm_nm':None if fwhm['fwhm_um'] is None else float(fwhm['fwhm_um']/disp),'nonacceptance_reasons':['single f5/400nm/m56 anchor','401x401 local ROI may truncate; compare nested ROI and edge power','single pupil discretization NR64xNPHI128; pupil convergence not shown','candidate fixed projection profile only; full taskbook W90 calibration/holdout schedule not complete','BODIES={} and no physical obscuration/coating efficiency model']}
 outdir=d/'aggregate_profile_audit_v1';outdir.mkdir(exist_ok=True);op=outdir/'result.json';op.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8');np.savez_compressed(outdir/'aggregate_profile.npz',pixel_map=agg,profile=aggp,profile_x_um=base_profile_x,weights=w_norm);print(json.dumps({'result':str(op),'sha256':sha(op),'fwhm_um':fwhm['fwhm_um'],'fwhm_nm':out['aggregate_fwhm_nm'],'roi_edge_fraction':float(edge)},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
