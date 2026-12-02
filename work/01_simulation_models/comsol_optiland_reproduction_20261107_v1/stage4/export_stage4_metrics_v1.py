from pathlib import Path
import numpy as np,json,csv
P=Path(__file__).resolve().parent;features=json.loads((P/'feature_metrics_v1.json').read_text());f=next(x for x in features if x['name']=='doublet_0p04');out=[]
for g in (64,128,256,512):
 z=np.load(P/f'crowded_window_gauss{g}_v1.npz');x=z['lambda_nm'];y=z['power_W_per_nm']-1e-12*(1+.25*np.sin(2*np.pi*(x-200)/160)+.15*(x-400)/200);q=(x>=f['window'][0])&(x<=f['window'][1]);x=x[q];y=y[q];a=np.flatnonzero(y>=y.max()/2);i,j=a[[0,-1]];l=x[i-1]+(y.max()/2-y[i-1])/(y[i]-y[i-1])*(x[i]-x[i-1]);r=x[j]+(y.max()/2-y[j])/(y[j+1]-y[j])*(x[j+1]-x[j]);out.append({'gauss_nodes':g,'fwhm_nm':float(r-l),'left_nm':float(l),'right_nm':float(r)})
(P/'doublet_gauss_width_refinement_v1.json').write_text(json.dumps({'feature':'doublet_0p04','window':f['window'],'steps':out,'width_delta_256_to_512_nm':out[-1]['fwhm_nm']-out[-2]['fwhm_nm'],'warning':'Window contains tails of nearby feature; width is a window statistic, not isolated physical doublet FWHM.'},indent=2))
rows=[]
for f in features:
 r={'name':f['name'],'kind':f['kind'],'centers_nm':str(f['centers']),'window_nm':str(f['window']),'truth_power_W':f['truth_power_W'],'width_relative_difference':f['width_relative_difference']}
 for d in ('comsol_0.001','comsol_0.0005','optiland_0.001','optiland_0.0005'):
  for k,v in f[d].items():r[d+'_'+k]=v
 rows.append(r)
with (P/'feature_metrics_v1.csv').open('w',newline='',encoding='utf8') as h:w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print(json.dumps(out,indent=2))
