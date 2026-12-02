from pathlib import Path
import numpy as np,json,csv
from scipy.signal import find_peaks
P=Path(__file__).resolve().parent;all0=json.loads((P/'fine_refinement_metrics_v1.json').read_text());adaptive=json.loads((P/'fine_adaptive_metrics_v1.json').read_text());base={(x['feature'],x['domain']):x for x in all0['details']};ad={(x['feature'],x['domain']):x for x in adaptive['details']};names=sorted({x['feature'] for x in all0['details']});rows=[]
for name in names:
 a=ad.get((name,'comsol'),base[(name,'comsol')]);b=ad.get((name,'optiland'),base[(name,'optiland')]);assert a['steps_nm'][-1]==b['steps_nm'][-1];u=a['metrics'][-1];v=b['metrics'][-1];rows.append({'feature':name,'final_step_nm':a['steps_nm'][-1],'comsol_area_W':u['area_W'],'optiland_area_W':v['area_W'],'comsol_centroid_nm':u['centroid_nm'],'optiland_centroid_nm':v['centroid_nm'],'comsol_fwhm_nm':u['fwhm_nm'],'optiland_fwhm_nm':v['fwhm_nm'],'fwhm_relative_difference':u['fwhm_nm']/v['fwhm_nm']-1 if u['fwhm_nm'] is not None and v['fwhm_nm'] else None})
with (P/'fine_final_comparison_v1.csv').open('w',newline='',encoding='utf8') as h:w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
peaks=[]
for name,window,step,lo,hi in [('0.04',14,.000125,588.52,588.72),('0.04',14,.00003125,588.52,588.72),('0.10',15,.000125,589.02,589.28)]:
 for domain in ('comsol','optiland'):
  tag=f'{domain}_window{window:02d}_stepmicro{round(step*1e6):06d}_v2' if step==.000125 else f'{domain}_window{window:02d}_stepnano{round(step*1e9):09d}_v3';z=np.load(P/(tag+'.npz'));x=z['lambda_nm'];y=z['power_W_per_nm'];q=(x>=lo)&(x<=hi);xx=x[q];yy=y[q]-1e-12*(1+.25*np.sin(2*np.pi*(xx-200)/160)+.15*(xx-400)/200);idx,_=find_peaks(yy,prominence=.05*np.max(yy));ss=sorted(idx[np.argsort(yy[idx])[::-1]][:2]);valley=float(np.min(yy[ss[0]:ss[1]+1])) if len(ss)==2 else None;mean=float(np.mean(yy[ss])) if len(ss)==2 else None;peaks.append({'doublet_nm':name,'domain':domain,'step_nm':step,'peak_count':int(len(idx)),'peak_wavelengths_nm':[float(xx[i]) for i in sorted(idx)],'valley_over_mean_peak':valley/mean if mean else None,'contrast':1-valley/mean if mean else None})
(P/'doublet_fine_peak_valley_v1.json').write_text(json.dumps(peaks,indent=2));print(json.dumps(peaks,indent=2))
