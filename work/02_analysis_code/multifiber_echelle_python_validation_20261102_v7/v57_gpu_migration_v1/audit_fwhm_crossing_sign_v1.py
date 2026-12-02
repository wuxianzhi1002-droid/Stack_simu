from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def crossings(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);p=int(np.argmax(y));hm=float(y[p]/2)
 li=next((i for i in range(p-1,-1,-1) if y[i]<hm<=y[i+1]),None)
 ri=next((i for i in range(p,len(y)-1) if y[i]>=hm>y[i+1]),None)
 xl=None if li is None else float(x[li]+(hm-y[li])*(x[li+1]-x[li])/(y[li+1]-y[li]))
 xr=None if ri is None else float(x[ri]+(y[ri]-hm)*(x[ri+1]-x[ri])/(y[ri]-y[ri+1]))
 if ri is not None and not (x[ri]<=xr<=x[ri+1]):raise ArithmeticError('right crossing escaped its descending bracket')
 return {'peak_index':p,'half_max':hm,'left_bracket_index':li,'right_bracket_index':ri,'left_um':xl,'right_um':xr,'fwhm_um':None if xl is None or xr is None or xr<=xl else xr-xl,'right_crossing_in_bracket':bool(ri is None or x[ri]<=xr<=x[ri+1])}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--inputs',nargs='+',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();rows=[]
 for p in a.inputs:
  d=json.loads(p.read_text(encoding='utf-8'));x=d.get('profile_x_um');y=d.get('weighted_extracted_profile')
  if x is None or y is None:raise ValueError(f'no original weighted profile: {p}')
  m=d['metadata'];z=crossings(x,y);old=d.get('weighted_fwhm_projection_um',{})
  slope=float(m['dispersion_um_per_nm']);oldnm=None if old.get('fwhm_um') is None else float(old['fwhm_um'])/slope;newnm=None if z['fwhm_um'] is None else z['fwhm_um']/slope
  rows.append({'path':str(p),'sha256':sha(p),'fiber':m.get('fiber'),'wavelength_nm':m.get('wavelength_nm'),'order':m.get('order'),'profile_length':len(y),'dispersion_um_per_nm':slope,'roi_edge_fraction':d.get('weighted_roi_edge_fraction'),'stored_wrong_formula_fwhm_um':old.get('fwhm_um'),'stored_wrong_formula_fwhm_nm':oldnm,'correct_right_crossing_fwhm_um':z['fwhm_um'],'correct_right_crossing_fwhm_nm':newnm,'delta_um':None if old.get('fwhm_um') is None or z['fwhm_um'] is None else z['fwhm_um']-float(old['fwhm_um']),'corrected_crossings':z,'status':'square-ROI projection audit only; not fixed-strip resolution acceptance'})
 out={'identity':'independent right half-height crossing formula audit from saved original profiles','formula':'x_R=x[r]+(y[r]-h)*(x[r+1]-x[r])/(y[r]-y[r+1]), where y[r]>=h>y[r+1]','invariant':'correct right crossing must lie inside descending bracket [x[r],x[r+1]]','results':rows}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'output':str(a.output),'sha256':sha(a.output),'results':[{'input':r['path'].split('\\')[-2],'stored_nm':r['stored_wrong_formula_fwhm_nm'],'corrected_nm':r['correct_right_crossing_fwhm_nm'],'delta_nm':None if r['delta_um'] is None else r['delta_um']/r['dispersion_um_per_nm'],'bracket_ok':r['corrected_crossings']['right_crossing_in_bracket']} for r in rows]},ensure_ascii=False))
if __name__=='__main__':main()