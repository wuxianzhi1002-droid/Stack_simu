from pathlib import Path
import numpy as np,json,csv
P=Path(__file__).resolve().parent;features=json.loads((P/'feature_metrics_v1.json').read_text());windows=json.loads((P/'fine_windows_v1.json').read_text());steps=(.000125,.0000625,.00003125)
def cont(x):return 1e-12*(1+.25*np.sin(2*np.pi*(x-200)/160)+.15*(x-400)/200)
def stats(f,x,y,step):
 lo,hi=f['window'];overlap=np.maximum(0,np.minimum(x+step/2,hi)-np.maximum(x-step/2,lo));ex=y-cont(x);area=float(np.nansum(ex*overlap));cent=float(np.nansum(x*ex*overlap)/area);q=overlap>0;xx=x[q];yy=ex[q];half=np.nanmax(yy)/2;a=np.flatnonzero(yy>=half);width=None
 if len(a):
  i,j=a[[0,-1]]
  if i>0 and j+1<len(yy) and yy[i]!=yy[i-1] and yy[j+1]!=yy[j]:
   l=xx[i-1]+(half-yy[i-1])/(yy[i]-yy[i-1])*(xx[i]-xx[i-1]);r=xx[j]+(half-yy[j])/(yy[j+1]-yy[j])*(xx[j+1]-xx[j]);width=float(r-l)
 return {'area_W':area,'centroid_nm':cent,'fwhm_nm':width}
def load(domain,win,step):
 tag=f'{domain}_window{win:02d}_stepmicro{round(step*1000000):06d}_v2' if step==.000125 else f'{domain}_window{win:02d}_stepnano{round(step*1000000000):09d}_v3';z=np.load(P/(tag+'.npz'));j=json.loads((P/(tag+'.json')).read_text());assert abs(j['step_nm']-step)<1e-15;return z
rows=[];details=[]
for f in features:
 center=np.mean(f['centers']);win=next(w['id'] for w in windows if w['lo_nm']<=center<=w['hi_nm'])
 if win not in (4,6,10,14):continue
 for domain in ('comsol','optiland'):
  vals=[]
  for step in steps:
   z=load(domain,win,step);vals.append(stats(f,z['lambda_nm'],z['power_W_per_nm'],step))
  for i in range(1,len(steps)):
   a,b=vals[i-1],vals[i];df=None if a['fwhm_nm'] is None or b['fwhm_nm'] is None else b['fwhm_nm']-a['fwhm_nm'];da=(b['area_W']-a['area_W'])/f['truth_power_W'];dc=b['centroid_nm']-a['centroid_nm'];tol=None if b['fwhm_nm'] is None else max(.0001,.01*b['fwhm_nm']);ok=bool(df is not None and abs(df)<=tol and abs(da)<=.001 and abs(dc)<=.0001)
   rows.append({'feature':f['name'],'kind':f['kind'],'window':win,'domain':domain,'coarse_step_nm':steps[i-1],'fine_step_nm':steps[i],'area_change_over_truth':da,'centroid_change_nm':dc,'fwhm_change_nm':df,'fwhm_tolerance_nm':tol,'stable':ok})
  details.append({'feature':f['name'],'domain':domain,'window':win,'steps_nm':steps,'metrics':vals})
with (P/'fine_adaptive_metrics_v1.csv').open('w',newline='',encoding='utf8') as h:w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
last=[r for r in rows if r['fine_step_nm']==steps[-1]];unstable=[r for r in last if not r['stable']];summary={'criteria':'For diagnostic comparison only: adjacent-step |delta FWHM| <= max(0.0001 nm, 1% fine FWHM), |delta centroid| <= 0.0001 nm and |delta area| <= 0.1% true feature power. Doublet FWHM is a coupled window statistic, not a single-line LSF.','steps_nm':steps,'last_level_comparisons':len(last),'unstable_last_level':unstable,'details':details,'comparisons':rows};(P/'fine_adaptive_metrics_v1.json').write_text(json.dumps(summary,indent=2,allow_nan=False));print(json.dumps({'last_comparisons':len(last),'unstable_count':len(unstable),'unstable':unstable},indent=2))
