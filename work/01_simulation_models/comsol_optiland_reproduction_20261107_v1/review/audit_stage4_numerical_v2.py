"""Independent stage4 all-order radiometry and blind inverse audit; truth used posthoc."""
from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='4'
import json,csv,hashlib,argparse
import numpy as np
from scipy.integrate import quad
from scipy.signal import find_peaks
P=Path(__file__).resolve().parent;T=P.parent;D=T/'stage4';S=T/'stage3';ROOT=P.parents[3];OLD=ROOT/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';N=2048
ap=argparse.ArgumentParser();ap.add_argument('--suffix',default='v2');ap.add_argument('--finer',action='store_true');args=ap.parse_args()
checks={};sources=[]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def jread(f):return json.loads(f.read_text(encoding='utf-8'))
def pack(f):
 with np.load(f) as z:return {k:z[k] for k in z.files}
def bind(f):sources.append({'path':str(f.relative_to(ROOT)),'sha256':sha(f)})
cal=pack(S/'comsol_pixel_transfer_v1.npz');owner=cal['owner'].ravel();assemblyP=np.zeros(N*N);assemblyE=np.zeros(N*N);wrong=0.;unowned=0.;inputW=0.;postW=0.;lineNodes=0
for m in range(44,132):
 f=D/f'order_{m:03d}_g64_science_v1.npz';r=jread(f.with_suffix('.json'));z=pack(f);idx=z['pixel_id'];assemblyP[idx]+=z['pixel_power_W'];assemblyE[idx]+=z['expected_electrons'];wrong+=z['expected_electrons'][(owner[idx]>=0)&(owner[idx]!=m)].sum();unowned+=z['expected_electrons'][owner[idx]<0].sum();inputW+=r['input_W'];postW+=r['eta_output_W'];lineNodes+=r['line_nodes'];checks[f'm{m}:sha']=sha(f)==r['sha256'];checks[f'm{m}:no_loss']=r['invalid_weight']==0 and abs(r['deposited_W']-r['eta_output_W'])<1e-23;checks[f'm{m}:unique_pixels']=len(np.unique(idx))==len(idx);bind(f)
f=pack(D/'science_ccd_stage4_v1.npz');flat=pack(S/'flat_frame_v1.npz');checks['assemble_power']=np.max(abs(f['pixel_power_W'].ravel()-assemblyP))<1e-24;checks['assemble_electrons']=np.max(abs(f['expected_electrons'].ravel()-assemblyE))<1e-8;checks['ADU_bias_gain_dark']=np.max(abs(f['expected_ADU'].ravel()-(100+(assemblyE+.002)/2)))<1e-9;checks['other_order_e_zero']=abs(wrong)<1e-9;checks['unowned_e_zero']=abs(unowned)<1e-9
# Independent inverse accumulator. Only detector frames, transfer and flat enter.
def inverse(adus,flat_adus,transfer,nb,step):
 ids=transfer['pixel_id'];b=transfer['bin_id'];w=transfer['fraction'];science=(adus.ravel()-100)*2-.002;ff=(flat_adus.ravel()-100)*2-.002
 counts=np.bincount(b,weights=science[ids]*w,minlength=nb);fc=np.bincount(b,weights=ff[ids]*w,minlength=nb);density=np.divide(counts,fc,out=np.full(nb,np.nan),where=fc>0)*1e-12
 return density,fc
rec,fc=inverse(f['expected_ADU'],flat['expected_ADU'],cal,40000,.01);rows=np.genfromtxt(D/'recovered_spectrum_stage4_v1.csv',delimiter=',',names=True,encoding='utf8');checks['coarse_CSV_inverse']=np.max(abs(rec-rows['power_W_per_nm']))<1e-24;checks['coarse_CSV_units']=np.max(abs(rows['bin_power_W']-rec*.01))<1e-26;checks['all40000_valid']=np.isfinite(rec).all();checks['lambda_centers']=np.max(abs(rows['lambda_nm']-(200+(np.arange(40000)+.5)*.01)))<1e-10
# Truth starts here for forward radiometry expectations and post-extraction validation.
truth=list(csv.DictReader((OLD/'truth_lines_phys_v2step002g64.csv').open(encoding='utf-8-sig')));checks['21_lines_68pW']=len(truth)==21 and abs(sum(float(q['power_W']) for q in truth)-68e-12)<1e-25;checks['line_nodes_route_once']=lineNodes==21*64
sigma=.006/np.sqrt(8*np.log(2));hc=6.62607015e-34*299792458.
def continuum(x):return 1e-12*(1+.25*np.sin(2*np.pi*(x-200)/160)+.15*(x-400)/200)
def eta(x):return .25*(1+.2*np.cos(2*np.pi*(x-200)/400))
nodes,ww=np.polynomial.legendre.leggauss(256);lw=[];pw=[]
for q in truth:
 l=float(q['center_nm'])+nodes*7*sigma;w=ww*np.exp(-.5*((l-float(q['center_nm']))/sigma)**2);w=w/w.sum()*float(q['power_W']);lw.extend(l);pw.extend(w)
lw=np.array(lw);pw=np.array(pw);truthInput=quad(lambda l:continuum(l)*1e12,200,600,epsabs=1e-9)[0]*1e-12+pw.sum();truthPost=quad(lambda l:continuum(l)*eta(l)*1e12,200,600,epsabs=1e-9)[0]*1e-12+np.sum(pw*eta(lw));truthE=(quad(lambda l:continuum(l)*eta(l)*l*1e12,200,600,epsabs=1e-7)[0]*1e-12+np.sum(pw*eta(lw)*lw))*.8*.1*1e-9/hc
checks['input_radiometry']=abs(inputW/truthInput-1)<1e-8;checks['eta_once']=abs(assemblyP.sum()/truthPost-1)<1e-8;checks['photons_QE_exposure']=abs(assemblyE.sum()/truthE-1)<1e-8;total=rec.sum()*.01;checks['total_power_lt1pct']=abs(total/truthInput-1)<.01
features=[]
for q in truth:
 name=q['tag'];k=next((z for z in features if z['name']==name),None)
 if k is None:k={'name':name,'centers':[],'power_W':0.,'kind':'doublet' if name.startswith('doublet') else 'isolated' if name.startswith('isolated') else 'FSR_boundary'};features.append(k)
 k['centers'].append(float(q['center_nm']));k['power_W']+=float(q['power_W'])
features.sort(key=lambda z:min(z['centers']))
for i,q in enumerate(features):
 lo=min(q['centers'])-.2;hi=max(q['centers'])+.2
 if i:lo=max(lo,(max(features[i-1]['centers'])+min(q['centers']))/2)
 if i+1<len(features):hi=min(hi,(max(q['centers'])+min(features[i+1]['centers']))/2)
 q['window']=[max(200.,lo),min(600.,hi)]
def measure(x,y,step,feature):
 a,b=feature['window'];w=np.clip(np.minimum(x+step/2,b)-np.maximum(x-step/2,a),0,None);sel=w>0;ex=y-continuum(x);area=np.sum(ex*w);cen=np.sum(x*ex*w)/area;xx=x[sel];yy=ex[sel];half=yy.max()/2;ind=np.flatnonzero(yy>=half);width=None;contiguous=None
 if len(ind):
  l,r=ind[0],ind[-1];contiguous=bool(np.all(np.diff(ind)==1))
  if l and r+1<len(xx):
   xl=xx[l-1]+(half-yy[l-1])*(xx[l]-xx[l-1])/(yy[l]-yy[l-1]);xr=xx[r]+(half-yy[r])*(xx[r+1]-xx[r])/(yy[r+1]-yy[r]);width=float(xr-xl)
 return {'area_W':float(area),'relative_area_error':float(area/feature['power_W']-1),'centroid_nm':float(cen),'centroid_error_nm':float(cen-np.mean(feature['centers'])),'FWHM_nm':width,'contiguous_above_half':contiguous}
windows=jread(D/'fine_windows_v1.json');profiles={};finechecks=[];steps=[.001,.0005]+([.00025,.000125] if args.finer else [])
for domain in ['comsol','optiland']:
 ff=f if domain=='comsol' else pack(OLD/'science_ccd_frame_phys_v2step002g64.npz');fl=flat if domain=='comsol' else pack(OLD/'flat_ccd_frame_phys_v2step002g64.npz')
 for win in windows:
  for step in steps:
   tag=(f"{domain}_window{win['id']:02d}_step{round(step*10000):04d}_v1" if step>=.0005 else f"{domain}_window{win['id']:02d}_stepmicro{round(step*1000000):06d}_v2");path=D/(tag+'.npz');q=pack(path);cc=pack(D/(tag+'_transfer.npz'));meta=jread(D/(tag+'.json'));nb=len(q['lambda_nm']);rr,fcf=inverse(ff['expected_ADU'],fl['expected_ADU'],cc,nb,step);delta=float(np.nanmax(abs(rr-q['power_W_per_nm'])));checks[tag+':inverse']=delta<1e-24;checks[tag+':metadata']=abs(meta['step_nm']-step)<1e-15 and abs(meta['lo_nm']-win['lo_nm'])<1e-12;checks[tag+':units']=np.nanmax(abs(q['bin_power_W']-q['power_W_per_nm']*step))<1e-26;checks[tag+':all_valid']=q['valid'].all();profiles[(domain,win['id'],step)]=q;bind(path);finechecks.append({'tag':tag,'max_inverse_error_W_per_nm':delta})
metrics=[];doublets=[]
for feature in features:
 win=next(w for w in windows if w['lo_nm']<=np.mean(feature['centers'])<=w['hi_nm']);r={**feature,'measurements':{}}
 for domain in ['comsol','optiland']:
  for step in steps:
   q=profiles[(domain,win['id'],step)];r['measurements'][f'{domain}_{step:g}']=measure(q['lambda_nm'],q['power_W_per_nm'],step,feature)
   if feature['kind']=='doublet':
    x=q['lambda_nm'];sel=(x>=min(feature['centers'])-.08)&(x<=max(feature['centers'])+.08);xx=x[sel];yy=q['power_W_per_nm'][sel]-continuum(xx);pk,_=find_peaks(yy,prominence=.05*yy.max());top=sorted(pk[np.argsort(yy[pk])[-2:]]);valley=float(yy[top[0]:top[-1]+1].min()/np.mean(yy[top])) if len(top)==2 else None;doublets.append({'feature':feature['name'],'domain':domain,'step_nm':step,'peak_count':len(pk),'peaks_nm':xx[pk].tolist(),'valley_over_mean_peak':valley,'definition':'5percent prominence; valley between highest two peaks'})
 c=r['measurements']['comsol_0.001'];o=r['measurements']['optiland_0.001'];r['width_relative_difference']=c['FWHM_nm']/o['FWHM_nm']-1 if c['FWHM_nm'] and o['FWHM_nm'] else None
 if feature['kind']!='doublet':
  for step in steps:
   c=r['measurements'][f'comsol_{step:g}'];checks[f"{feature['name']}:{step}:power"]=abs(c['relative_area_error'])<(.02 if feature['kind']=='isolated' else .05);checks[f"{feature['name']}:{step}:centroid"]=abs(c['centroid_error_nm'])<=max(.002,.1*c['FWHM_nm'])
 if feature['kind']=='isolated':checks[feature['name']+':cross_solver_width_5pct']=abs(r['width_relative_difference'])<=.05
 metrics.append(r)
reported=jread(D/'feature_metrics_v1.json')
for r in metrics:
 rr=next(x for x in reported if x['name']==r['name']);checks[r['name']+':reported_metrics']=all(abs(rr[f'{domain}_{step:g}'][key]-r['measurements'][f'{domain}_{step:g}'][key])<tol for domain in ['comsol','optiland'] for step in [.001,.0005] for key,tol in [('area_W',1e-24),('centroid_nm',1e-9),('FWHM_nm',1e-9)])
checks={k:bool(v) for k,v in checks.items()};out={'task_id':'TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01','status':'PASS_STAGE4_INDEPENDENT_NUMERICAL_CHECKS' if all(checks.values()) else 'FAIL_STAGE4_INDEPENDENT_NUMERICAL_CHECKS','failed':[k for k,v in checks.items() if not v],'checks':checks,'steps_nm':steps,'total_input_W':truthInput,'forward_input_W':inputW,'CCD_W':float(assemblyP.sum()),'analytic_CCD_W':float(truthPost),'CCD_photoelectrons':float(assemblyE.sum()),'analytic_photoelectrons':float(truthE),'recovered_total_W':float(total),'recovered_total_relative_error':float(total/truthInput-1),'other_order_e':float(wrong),'unowned_e':float(unowned),'features':metrics,'doublets':doublets,'fine_inverse_checks':finechecks,'sources':sources,'scope':'Fixed ideal response and geometrical optics; all-order budget and independently accumulated inverse; source truth posthoc. Fine FWHM convergence is a separate review, not implied by cross-solver agreement.'}
for fff in [D/'science_ccd_stage4_v1.npz',D/'recovered_spectrum_stage4_v1.csv',S/'flat_frame_v1.npz',S/'comsol_pixel_transfer_v1.npz',OLD/'truth_lines_phys_v2step002g64.csv']:bind(fff)
path=P/f'stage4_numerical_audit_{args.suffix}.json';assert not path.exists();path.write_text(json.dumps(out,indent=2,allow_nan=False),encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k not in ['checks','features','doublets','fine_inverse_checks','sources']},indent=2));raise SystemExit(0 if all(checks.values()) else 1)
