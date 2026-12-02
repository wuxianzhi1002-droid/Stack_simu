from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path.cwd();RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
OUT=RES/'v57_line_dispersion_bin_subpixel_diagnostic_v1';OUT.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def fwhm(x,y):
 o=np.argsort(x);x=np.asarray(x)[o];y=np.asarray(y)[o];k=int(np.argmax(y));h=y[k]/2
 L=next((j for j in range(k-1,-1,-1) if y[j]<h<=y[j+1]),None);R=next((j for j in range(k,len(y)-1) if y[j]>=h>y[j+1]),None)
 if L is None or R is None:return {'peak_um':float(x[k]),'left_um':None,'right_um':None,'fwhm_um':None,'fwhm_nm':None}
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R]-y[R+1]);return {'peak_um':float(x[k]),'left_um':float(xl),'right_um':float(xr),'fwhm_um':float(xr-xl),'fwhm_nm':float((xr-xl)/5442.73895308071)}
rows=[]
for node in [1,19]:
 p=RES/'v57_fullcore_direct_RS_line_v3_fullwindow'/'nr512_nphi4096'/f'node_{node:02d}.npz'
 if not p.exists():p=RES/'v57_fullcore_direct_RS_line_v3_fullwindow'/'nr1024_nphi8192'/f'node_{node:02d}.npz'
 d=np.load(p);x=np.asarray(d['offset_um'],float);y=np.asarray(d['intensity'],float);levels=[]
 for n in [1,3,5,7,9]:
  sub=(np.arange(n)+.5)/n-.5;profile=np.array([np.mean(np.interp(c+sub*9.,x,y)) for c in x]);levels.append({'nsub':n,'fwhm':fwhm(x,profile),'peak_value':float(profile.max()),'profile':profile.tolist()})
 rows.append({'node':node,'input_line_profile':str(p.relative_to(ROOT)),'input_sha256':sha(p),'unbinned_fwhm':fwhm(x,y),'levels':levels,'relative_fwhm_changes':{f'{levels[i-1]["nsub"]}_to_{levels[i]["nsub"]}':levels[i]['fwhm']['fwhm_nm']-levels[i-1]['fwhm']['fwhm_nm'] for i in range(1,len(levels))}})
meta={'identity':'1D dispersion-direction pixel-bin integration of saved direct RS line profile using piecewise-linear interpolation','pixel_span_um':9,'subpixel_levels':[1,3,5,7,9],'limitations':'Only a line-sample binning sensitivity; not 2D square-pixel integration and not fixed cross-strip extraction. Interpolation is postprocessing of 9um-spaced direct RS samples.'}
summary={'metadata':meta,'records':rows,'status':'DIAGNOSTIC_ONLY; does not satisfy detector 2D pixel-area/cross-strip extraction'}
q=OUT/'summary.json';q.write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\\n',encoding='utf-8')
print(json.dumps({'summary':str(q),'sha256':sha(q),'records':[{'node':r['node'],'unbinned':r['unbinned_fwhm']['fwhm_nm'],'levels':{str(z['nsub']):z['fwhm']['fwhm_nm'] for z in r['levels']},'changes':r['relative_fwhm_changes']} for r in rows]},ensure_ascii=False),flush=True)
