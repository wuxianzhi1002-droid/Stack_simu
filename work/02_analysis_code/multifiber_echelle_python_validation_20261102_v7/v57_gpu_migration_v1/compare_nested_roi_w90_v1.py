from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
import sys
sys.path.insert(0,str(HERE))
import analyze_fixed_extraction_batch_v1 as core

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()

def load(path):
 d=json.loads(Path(path).read_text(encoding='utf-8'));m=d['metadata']
 return core.read_response({'result_path':str(Path(path).resolve()),'result_sha256':sha(path),'fiber':int(m['fiber']),'order':int(m['order']),'wavelength_nm':float(m['wavelength_nm'])})

def main():
 ap=argparse.ArgumentParser(description='Nested ROI response and calibrated-center W90 comparison')
 ap.add_argument('--results',type=Path,nargs='+',required=True,help='full-core result.json files, same fiber/order/wavelength and physics inputs')
 ap.add_argument('--output',type=Path,required=True)
 z=ap.parse_args()
 items=[load(p) for p in z.results]
 ids={(int(i['meta']['fiber']),int(i['meta']['order']),float(i['meta']['wavelength_nm'])) for i in items}
 if len(ids)!=1: raise ValueError(f'results must share fiber/order/wavelength, got {ids}')
 baseline=items[0]['meta']; base_hashes={k:v for k,v in baseline.get('input_sha256',{}).items() if k!='runner'}
 for i in items:
  m=i['meta']; hashes={k:v for k,v in m.get('input_sha256',{}).items() if k!='runner'}
  if hashes!=base_hashes: raise ValueError('physical-model input hashes differ (runner hash is recorded separately)')
  for key in ['pixel_pitch_um','pixel_center_indices','coarse_detector_center_local_mm','dispersion_vector_local','cross_dispersion_vector_local','fit_pupil_grid','propagation_pupil_grid','subpixel_gauss_order']:
   if m.get(key)!=baseline.get(key): raise ValueError(f'incompatible response metadata: {key}')
  if core.done_count(i['data'])!=37: raise ValueError('all ROI levels must include all 37 weighted core nodes')
  if i['img'].shape[0]!=i['img'].shape[1]: raise ValueError('only square ROI levels are supported')
 items.sort(key=lambda x:x['img'].shape[0])
 ref=items[-1];rm=ref['meta'];ri=rm['pixel_center_indices'];rx0=int(ri['ix0']);ry0=int(ri['iy0']);rimg=ref['img'];rh,rw=rimg.shape
 rows=[]
 for item in items:
  m=item['meta'];ix=int(m['pixel_center_indices']['ix0']);iy=int(m['pixel_center_indices']['iy0']);img=item['img'];h,w=img.shape
  gx0=max(ix-(w-1)//2,rx0-(rw-1)//2);gx1=min(ix+(w-1)//2,rx0+(rw-1)//2)
  gy0=max(iy-(h-1)//2,ry0-(rh-1)//2);gy1=min(iy+(h-1)//2,ry0+(rh-1)//2)
  ia=(slice(gy0-(iy-(h-1)//2),gy1-(iy-(h-1)//2)+1),slice(gx0-(ix-(w-1)//2),gx1-(ix-(w-1)//2)+1))
  ra=(slice(gy0-(ry0-(rh-1)//2),gy1-(ry0-(rh-1)//2)+1),slice(gx0-(rx0-(rw-1)//2),gx1-(rx0-(rw-1)//2)+1))
  a=img[ia];b=rimg[ra]
  if a.shape!=b.shape:raise ValueError('coordinate overlap mismatch')
  denom=float(np.sum(np.abs(b)))
  rel_l1=float(np.sum(np.abs(a-b))/denom) if denom else None
  max_rel=float(np.max(np.abs(a-b))/max(float(np.max(np.abs(b))),1e-300))
  captured=float(item['total']/ref['total'])
  edge=float(item['edge_perimeter_fraction'])
  rows.append({'roi_shape':list(img.shape),'result_path':item['path'],'result_sha256':item['sha256'],'runner_sha256':item['meta'].get('input_sha256',{}).get('runner'),'captured_power_fraction_of_largest_roi':captured,'W90_relative_to_own_cropped_map_um':item['W90_um'],'EE90_relative_to_own_cropped_map':item['EE90'],'perimeter_pixel_power_fraction':edge,'common_pixel_overlap_shape':list(a.shape),'common_pixel_relative_L1_difference_vs_largest_roi':rel_l1,'common_pixel_max_abs_difference_over_reference_peak':max_rel,'centerline_mm':item['centerline_mm'],'centerline_holdout_residual_um':item['centerline_residual_um']})
 out={'identity':{'fiber':next(iter(ids))[0],'order':next(iter(ids))[1],'wavelength_nm':next(iter(ids))[2]},'input_sha256':rm.get('input_sha256'),'reference_result_path':ref['path'],'reference_result_sha256':ref['sha256'],'reference_roi_shape':list(ref['img'].shape),'rows':rows,'status':'ROI_GROWTH_DIAGNOSTIC_NOT_CONVERGENCE','limits':['W90 for each crop is 90% of that crop power, not total infinite-window response','largest supplied ROI is a finite reference and does not bound power beyond its border','same-input hashes do not certify discretization convergence; also refine pupil, pixel quadrature and ROI','resolution acceptance requires frozen branch width and fixed full-band wavelength mapping']}
 z.output.parent.mkdir(parents=True,exist_ok=True);z.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'output':str(z.output.resolve()),'result_sha256':sha(z.output),'n_levels':len(rows),'status':out['status']},ensure_ascii=False))
if __name__=='__main__':main()

