from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import csv,json,re,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
P=Path(__file__).resolve().parent;root=P.parents[3];old=root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';truth_doc=root/'wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/INDEPENDENT_TRUTH_BUDGET_v1.md';truth=json.loads(re.findall(r'```json\n(.*?)\n```',truth_doc.read_text(encoding='utf8'),re.S)[-1]);lines=list(csv.DictReader((old/'truth_lines_phys_v2step002g64.csv').open(encoding='utf-8-sig')));windows=json.loads((P/'fine_windows_v1.json').read_text());features=[]
for line in lines:
 if line['tag'].startswith('doublet'):continue
 features.append({'kind':'isolated' if line['tag'].startswith('isolated') else 'FSR_boundary','centers':[float(line['center_nm'])],'power_W':float(line['power_W']),'name':line['tag']})
for name,centers in [('doublet_0p04',[588.6,588.64]),('doublet_0p10',[589.1,589.2])]:features.append({'kind':'doublet','centers':centers,'power_W':6e-12,'name':name})
features.sort(key=lambda q:min(q['centers']))
for j,f in enumerate(features):
 lo=min(f['centers'])-.2;hi=max(f['centers'])+.2
 if j:lo=max(lo,(max(features[j-1]['centers'])+min(f['centers']))/2)
 if j+1<len(features):hi=min(hi,(max(f['centers'])+min(features[j+1]['centers']))/2)
 f['window']=[max(200.,lo),min(600.,hi)]
def continuum(l):return 1e-12*(1+.25*np.sin(2*np.pi*(l-200)/160)+.15*(l-400)/200)
def getprofile(domain,f,step):
 c=np.mean(f['centers']);win=next(w for w in windows if w['lo_nm']<=c<=w['hi_nm']);z=np.load(P/f"{domain}_window{win['id']:02d}_step{round(step*10000):04d}_v1.npz");return z['lambda_nm'],z['power_W_per_nm'],z['valid'],win['id']
def stats(f,x,y,valid,step):
 lo,hi=f['window'];left=x-step/2;right=x+step/2;overlap=np.maximum(0,np.minimum(right,hi)-np.maximum(left,lo));sel=overlap>0;ex=y-continuum(x);area=float(np.nansum(ex*overlap));cen=float(np.nansum(ex*overlap*x)/area) if area else None;xx=x[sel];yy=ex[sel];half=float(np.nanmax(yy)/2);above=np.flatnonzero(yy>=half);width=None
 if len(above):
  ia,ib=above[[0,-1]]
  if ia>0 and ib+1<len(yy) and yy[ia]!=yy[ia-1] and yy[ib+1]!=yy[ib]:
   left=xx[ia-1]+(half-yy[ia-1])/(yy[ia]-yy[ia-1])*(xx[ia]-xx[ia-1]);right=xx[ib]+(half-yy[ib])/(yy[ib+1]-yy[ib])*(xx[ib+1]-xx[ib]);width=float(right-left)
 return {'area_W':area,'relative_area_error':area/f['power_W']-1,'centroid_nm':cen,'centroid_error_nm':cen-np.mean(f['centers']) if cen else None,'FWHM_nm':width,'valid_bins':int(valid[sel].sum()),'bins':int(sel.sum())}
metrics=[]
for f in features:
 row={'name':f['name'],'kind':f['kind'],'centers':f['centers'],'window':f['window'],'truth_power_W':f['power_W']}
 for domain in ('comsol','optiland'):
  for step in (.001,.0005):
   x,y,v,wi=getprofile(domain,f,step);row[f'{domain}_{step:g}']=stats(f,x,y,v,step)
 c=row['comsol_0.001']['FWHM_nm'];o=row['optiland_0.001']['FWHM_nm'];row['width_relative_difference']=c/o-1 if c is not None and o else None;metrics.append(row)
np.savez_compressed(P/'feature_metrics_v1.npz',dummy=np.array([0])) if False else None
(P/'feature_metrics_v1.json').write_text(json.dumps(metrics,indent=2,allow_nan=False))
# Peak metrics for each doublet from the extracted profiles. Peak prominence is 5% of profile maximum.
doublets=[]
for f in (z for z in features if z['kind']=='doublet'):
 for domain in ('comsol','optiland'):
  for step in (.001,.0005):
   x,y,v,_=getprofile(domain,f,step);q=(x>=min(f['centers'])-.08)&(x<=max(f['centers'])+.08);xx=x[q];yy=y[q]-continuum(xx);peaks,prop=find_peaks(yy,prominence=max(0,float(np.max(yy))*.05));peaks=peaks[np.argsort(yy[peaks])[::-1]];two=sorted(peaks[:2]);valley=float(np.min(yy[two[0]:two[1]+1])) if len(two)==2 else None;meanpeak=float(np.mean(yy[two])) if len(two)==2 else None;doublets.append({'name':f['name'],'domain':domain,'step_nm':step,'peak_count':int(len(peaks)),'peak_wavelengths_nm':[float(xx[i]) for i in sorted(peaks)],'valley_over_mean_peak':valley/meanpeak if meanpeak else None,'contrast_peak_minus_valley_over_peak':1-valley/meanpeak if meanpeak else None,'prominence_fraction':.05})
(P/'doublet_metrics_v1.json').write_text(json.dumps(doublets,indent=2,allow_nan=False))
with (P/'recovered_spectrum_stage4_v1.csv').open(newline='') as h:rows=list(csv.DictReader(h))
total=sum(float(r['bin_power_W']) for r in rows);rel=total/truth['input_total_power_W']-1
iso=[v for v in metrics if v['kind']=='isolated'];bound=[v for v in metrics if v['kind']=='FSR_boundary'];width=[v for v in iso if v['width_relative_difference'] is not None];gates={'total_power_lt_1pct':abs(rel)<.01,'isolated_area_lt_2pct':all(abs(v['comsol_0.001']['relative_area_error'])<.02 for v in iso),'boundary_area_lt_5pct':all(abs(v['comsol_0.001']['relative_area_error'])<.05 for v in bound),'isolated_centroid':all(v['comsol_0.001']['FWHM_nm'] is not None and abs(v['comsol_0.001']['centroid_error_nm'])<=max(.002,.1*v['comsol_0.001']['FWHM_nm']) for v in iso),'width_target_5pct':len(width)==len(iso) and all(abs(v['width_relative_difference'])<=.05 for v in width)}
summary={'status':'PASS_TARGETS_PENDING_INDEPENDENT_REVIEW' if all(gates.values()) else 'FAILED_TARGETS_DIAGNOSIS_REQUIRED','gates':gates,'total_power_W':total,'truth_input_W':truth['input_total_power_W'],'total_relative_error':rel,'isolated_max_abs_area_error':max(abs(v['comsol_0.001']['relative_area_error']) for v in iso),'boundary_max_abs_area_error':max(abs(v['comsol_0.001']['relative_area_error']) for v in bound),'isolated_max_abs_width_relative_difference':max(abs(v['width_relative_difference']) for v in width) if width else None,'features':metrics,'doublets':doublets,'limits':['Source truth read only after CCD and extraction.','Feature window overlap causes coupled power and centroid estimates; no deblending.','Geometrical optics with ideal efficiency, not physical wave PSF.']};(P/'stage4_validation_v1.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
# One wavelength-calibrated order-by-lambda image, with each order retaining its transfer-derived contribution.
win=next(w for w in windows if w['lo_nm']<=588.6<=w['hi_nm']);z=np.load(P/f"comsol_window{win['id']:02d}_step0010_v1.npz");vals=z['order_contributions_W_per_nm'];active=np.flatnonzero(np.nanmax(np.abs(vals),axis=1)>0);fig,ax=plt.subplots(figsize=(12,4));im=ax.imshow(vals[active],aspect='auto',origin='lower',extent=[z['lambda_nm'][0],z['lambda_nm'][-1],0,len(active)],cmap='magma');ax.set_yticks(np.arange(len(active))+.5,labels=[str(x) for x in z['orders'][active]]);ax.set_ylabel('Order');ax.set_xlabel('Calibrated wavelength (nm)');fig.colorbar(im,ax=ax,label='Extracted order contribution (W/nm)');fig.tight_layout();fig.savefig(P/'wavelength_rectified_orders_v1.png',dpi=180);plt.close(fig)
fig,axes=plt.subplots(2,2,figsize=(12,8));chosen=[next(f for f in features if f['name']=='isolated_1'),next(f for f in features if f['name']=='isolated_14')]+[f for f in features if f['kind']=='doublet']
for ax,f in zip(axes.ravel(),chosen):
 for domain in ('comsol','optiland'):
  xx,yy,v,_=getprofile(domain,f,.001);mask=(xx>=f['window'][0])&(xx<=f['window'][1]);ax.plot(xx[mask],yy[mask],label=domain,lw=.8)
 ax.set_title(f['name']);ax.set_xlabel('Wavelength (nm)');ax.set_ylabel('W/nm');ax.legend()
fig.tight_layout();fig.savefig(P/'local_line_comparisons_v1.png',dpi=180);plt.close(fig);print(json.dumps({k:v for k,v in summary.items() if k not in ('features','doublets')},indent=2))
