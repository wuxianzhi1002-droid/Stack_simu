from pathlib import Path
import json,numpy as np
P=Path(__file__).resolve().parent;features=json.loads((P/'feature_metrics_v1.json').read_text());windows=json.loads((P/'fine_windows_v1.json').read_text());out=[]
def cont(x):return 1e-12*(1+.25*np.sin(2*np.pi*(x-200)/160)+.15*(x-400)/200)
def measure(x,y,win,step):
 overlap=np.maximum(0,np.minimum(x+step/2,win[1])-np.maximum(x-step/2,win[0]));ex=y-cont(x);area=float(np.sum(ex*overlap));cen=float(np.sum(x*ex*overlap)/area);mask=overlap>0;xx=x[mask];yy=ex[mask];above=np.flatnonzero(yy>=np.nanmax(yy)/2);width=None
 if len(above):
  i,j=above[[0,-1]]
  if i>0 and j+1<len(yy) and yy[i]!=yy[i-1] and yy[j]!=yy[j+1]:width=float(xx[j]+(yy.max()/2-yy[j])/(yy[j+1]-yy[j])*(xx[j+1]-xx[j])-(xx[i-1]+(yy.max()/2-yy[i-1])/(yy[i]-yy[i-1])*(xx[i]-xx[i-1])))
 return area,cen,width
for f in features:
 c=np.mean(f['centers']);win=next(x for x in windows if x['lo_nm']<=c<=x['hi_nm']);tag=f"comsol_window{win['id']:02d}_step0010";a=np.load(P/(tag+'_v1.npz'));b=np.load(P/(tag+'_gauss128_v1.npz'));x=a['lambda_nm'];u=measure(x,a['power_W_per_nm'],f['window'],.001);v=measure(x,b['power_W_per_nm'],f['window'],.001);p=f['comsol_0.001'];q=f['comsol_0.0005'];out.append({'feature':f['name'],'kind':f['kind'],'gauss_area_delta_over_truth':(v[0]-u[0])/f['truth_power_W'],'gauss_centroid_delta_nm':v[1]-u[1],'gauss_fwhm_delta_nm':v[2]-u[2] if u[2] and v[2] else None,'bin_area_delta_over_truth':(q['area_W']-p['area_W'])/f['truth_power_W'],'bin_centroid_delta_nm':q['centroid_nm']-p['centroid_nm'],'bin_fwhm_delta_nm':q['FWHM_nm']-p['FWHM_nm'] if q['FWHM_nm'] is not None and p['FWHM_nm'] is not None else None})
summary={'features':out,'max_abs_gauss_area_delta_over_truth':max(abs(x['gauss_area_delta_over_truth']) for x in out),'max_abs_gauss_centroid_delta_nm':max(abs(x['gauss_centroid_delta_nm']) for x in out),'max_abs_gauss_fwhm_delta_nm':max(abs(x['gauss_fwhm_delta_nm']) for x in out if x['gauss_fwhm_delta_nm'] is not None),'max_abs_bin_area_delta_over_truth':max(abs(x['bin_area_delta_over_truth']) for x in out),'max_abs_bin_centroid_delta_nm':max(abs(x['bin_centroid_delta_nm']) for x in out),'max_abs_bin_fwhm_delta_nm':max(abs(x['bin_fwhm_delta_nm']) for x in out if x['bin_fwhm_delta_nm'] is not None)};(P/'stage4_feature_convergence_v1.json').write_text(json.dumps(summary,indent=2));print(json.dumps({k:v for k,v in summary.items() if k!='features'},indent=2))
