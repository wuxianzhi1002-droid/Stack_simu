"""Independent post-extraction convergence audit, including direct ADU inversion of adaptive windows."""
from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='4'
import numpy as np,json,hashlib
from scipy.signal import find_peaks
P=Path(__file__).resolve().parent;D=P.parent/'stage4';S=P.parent/'stage3';ROOT=P.parents[3];OLD=ROOT/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';checks={};details=[];profiles={}
def jr(f):return json.loads(f.read_text(encoding='utf-8'))
def pack(f):
 with np.load(f) as z:return {k:z[k] for k in z.files}
def cont(x):return 1e-12*(1+.25*np.sin(2*np.pi*(x-200)/160)+.15*(x-400)/200)
def stat(f,x,y,step):
 lo,hi=f['window'];w=np.clip(np.minimum(x+step/2,hi)-np.maximum(x-step/2,lo),0,None);ex=y-cont(x);a=float(np.sum(ex*w));c=float(np.sum(x*ex*w)/a);sel=w>0;xx=x[sel];yy=ex[sel];half=yy.max()/2;above=np.flatnonzero(yy>=half);i,j=above[[0,-1]];l=np.interp(half,yy[i-1:i+1],xx[i-1:i+1]);r=np.interp(half,yy[j:j+2][::-1],xx[j:j+2][::-1]);return {'area_W':a,'centroid_nm':c,'FWHM_nm':float(r-l)}
def get(f,domain,win,step):
 tag=(f'{domain}_window{win:02d}_stepnano{round(step*1e9):09d}_v3' if step<.000125 else f'{domain}_window{win:02d}_stepmicro{round(step*1e6):06d}_v2');q=pack(D/(tag+'.npz'));meta=jr(D/(tag+'.json'));checks[tag+':step']=meta['step_nm']==step
 return q,tag
base=jr(P/'stage4_numerical_audit_v2.json');windows=jr(D/'fine_windows_v1.json');sf=pack(D/'science_ccd_stage4_v1.npz');fl=pack(S/'flat_frame_v1.npz')
for domain in ['comsol','optiland']:
 science=sf if domain=='comsol' else pack(OLD/'science_ccd_frame_phys_v2step002g64.npz');flat=fl if domain=='comsol' else pack(OLD/'flat_ccd_frame_phys_v2step002g64.npz');se=(science['expected_ADU'].ravel()-100)*2-.002;fe=(flat['expected_ADU'].ravel()-100)*2-.002
 for win in [4,6,10,14]:
  for step in [.0000625,.00003125]:
   f=next(f for f in base['features'] if any(w['id']==win and w['lo_nm']<=np.mean(f['centers'])<=w['hi_nm'] for w in windows));q,tag=get(f,domain,win,step);cal=pack(D/(tag+'_transfer.npz'));ids=cal['pixel_id'];b=cal['bin_id'];w=cal['fraction'];nb=len(q['lambda_nm']);cc=np.bincount(b,weights=se[ids]*w,minlength=nb);fc=np.bincount(b,weights=fe[ids]*w,minlength=nb);rr=cc/fc*1e-12;checks[tag+':inverse']=np.max(abs(rr-q['power_W_per_nm']))<1e-24;checks[tag+':valid']=q['valid'].all();profiles[(domain,win,step)]=q
for f in base['features']:
 win=next(w['id'] for w in windows if w['lo_nm']<=np.mean(f['centers'])<=w['hi_nm']);adaptive=win in [4,6,10,14]
 for domain in ['comsol','optiland']:
  if adaptive:
   vals=[]
   for step in [.0000625,.00003125]:
    q=profiles[(domain,win,step)];vals.append(stat(f,q['lambda_nm'],q['power_W_per_nm'],step))
   steps=[.0000625,.00003125]
  else:steps=[.00025,.000125];vals=[f['measurements'][f'{domain}_{step:g}'] for step in steps]
  a,b=vals;da=(b['area_W']-a['area_W'])/f['power_W'];dc=b['centroid_nm']-a['centroid_nm'];dw=b['FWHM_nm']-a['FWHM_nm'];tol=max(.0001,.01*b['FWHM_nm']);checks[f"{f['name']}:{domain}:last_step_stable"]=abs(da)<=.001 and abs(dc)<=.0001 and abs(dw)<=tol;details.append({'feature':f['name'],'kind':f['kind'],'domain':domain,'steps_nm':steps,'metrics':vals,'area_change_over_truth':da,'centroid_change_nm':dc,'FWHM_change_nm':dw,'FWHM_tolerance_nm':tol})
  if f['kind']=='isolated':checks[f"{f['name']}:{domain}:final_area_gate"]=abs(b['area_W']/f['power_W']-1)<.02
  if f['kind']=='FSR_boundary':checks[f"{f['name']}:{domain}:final_area_gate"]=abs(b['area_W']/f['power_W']-1)<.05
  if f['kind']!='doublet':checks[f"{f['name']}:{domain}:final_centroid_gate"]=abs(b['centroid_nm']-np.mean(f['centers']))<=max(.002,.1*b['FWHM_nm'])
for f in base['features']:
 c=next(q for q in details if q['feature']==f['name'] and q['domain']=='comsol');o=next(q for q in details if q['feature']==f['name'] and q['domain']=='optiland');c['final_cross_solver_FWHM_relative_error']=c['metrics'][-1]['FWHM_nm']/o['metrics'][-1]['FWHM_nm']-1
 if f['kind']=='isolated':checks[f['name']+':final_cross_solver_width']=abs(c['final_cross_solver_FWHM_relative_error'])<=.05
# Explicitly reconstruct 128-node replacement in detector electrons then independent sparse inverse.
science=sf['expected_electrons'].ravel().copy();affected=jr(D/'stage4_state_v1.json')['affected_orders']
for m in affected:
 for g,sign in [(64,-1),(128,1)]:
  q=pack(D/f'order_{m:03d}_g{g}_lines_v1.npz');np.add.at(science,q['pixel_id'],sign*q['expected_electrons'])
quad_profiles=[]
for win in windows:
 tag=f"comsol_window{win['id']:02d}_step0010_v1";q=pack(D/(tag+'.npz'));cal=pack(D/(tag+'_transfer.npz'));ids=cal['pixel_id'];b=cal['bin_id'];w=cal['fraction'];nb=len(q['lambda_nm']);fc=np.bincount(b,weights=fl['expected_electrons'].ravel()[ids]*w,minlength=nb);cc=np.bincount(b,weights=science[ids]*w,minlength=nb);rr=cc/fc*1e-12;saved=pack(D/f"comsol_window{win['id']:02d}_step0010_gauss128_v1.npz");checks[f"w{win['id']}:gauss128_inverse"]=np.max(abs(rr-saved['power_W_per_nm']))<1e-24;quad_profiles.append({'window':win['id'],'profile_L1_relative':float(np.sum(abs(rr-q['power_W_per_nm']))/np.sum(abs(q['power_W_per_nm'])))})
# 64/128/256/512 crowded doublet checks from actual detector replacement, same flat/map.
win=14;cal=pack(D/f'comsol_window{win:02d}_step0010_v1_transfer.npz');ids=cal['pixel_id'];b=cal['bin_id'];w=cal['fraction'];baseq=pack(D/f'comsol_window{win:02d}_step0010_v1.npz');nb=len(baseq['lambda_nm']);fc=np.bincount(b,weights=fl['expected_electrons'].ravel()[ids]*w,minlength=nb);quad_doublet=[]
f=next(f for f in base['features'] if f['name']=='doublet_0p04')
for g in [64,128,256,512]:
 se=sf['expected_electrons'].ravel().copy()
 if g!=64:
  for m in [44,45]:
   for gg,sign in [(64,-1),(g,1)]:
    q=pack(D/f'order_{m:03d}_g{gg}_lines_v1.npz');np.add.at(se,q['pixel_id'],sign*q['expected_electrons'])
 rr=np.bincount(b,weights=se[ids]*w,minlength=nb)/fc*1e-12;q=pack(D/f'crowded_window_gauss{g}_v1.npz');checks[f'g{g}:crowded_inverse']=np.max(abs(rr-q['power_W_per_nm']))<1e-24;x=q['lambda_nm'];sel=(x>=588.52)&(x<=588.72);pk,_=find_peaks(rr[sel]-cont(x[sel]),prominence=.05*np.max(rr[sel]-cont(x[sel])));checks[f'g{g}:doublet_single_peak']=len(pk)==1;metrics=stat(f,x,rr,.001);quad_doublet.append({'gauss_nodes':g,'peak_count':len(pk),'metrics':metrics})
checks['doublet_width256_512_stable']=abs(quad_doublet[-1]['metrics']['FWHM_nm']-quad_doublet[-2]['metrics']['FWHM_nm'])<1e-4
checks={k:bool(v) for k,v in checks.items()};out={'status':'PASS_STAGE4_CONVERGENCE_AUDIT' if all(checks.values()) else 'FAIL_STAGE4_CONVERGENCE_AUDIT','checks':checks,'failed':[k for k,v in checks.items() if not v],'final_features':details,'line_quadrature_profile_checks':quad_profiles,'crowded_doublet_quadrature':quad_doublet,'max_gauss64_128_profile_L1_relative':max(q['profile_L1_relative'] for q in quad_profiles),'interpretation':'Last-step finite-output convergence only. Diagnostic max(.0001nm,1percent width) is not hardware uncertainty. Fixed ray quadrature, geometrical optics, no pixel-substructure information created by smaller output bins.'}
path=P/'stage4_convergence_audit_v1.json';assert not path.exists();path.write_text(json.dumps(out,indent=2,allow_nan=False),encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k not in ['checks','final_features','line_quadrature_profile_checks','crowded_doublet_quadrature']},indent=2));raise SystemExit(0 if all(checks.values()) else 1)
