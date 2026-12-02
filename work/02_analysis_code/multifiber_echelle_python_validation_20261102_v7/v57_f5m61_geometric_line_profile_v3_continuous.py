from pathlib import Path
import importlib.util,json,hashlib,time
import numpy as np
from scipy.ndimage import gaussian_filter1d
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'
sp=importlib.util.spec_from_file_location('w',CODE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
TAB=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(TAB.read_text(encoding='utf-8'));src=[x for x in tab['nodes'] if int(x['fiber'])==5]
org=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in src]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in src]),0.])
lam=365.5;m=61;det=w.SURF['Fixed_8192_detector'];normal=det['R'][:,2]
chief=w.chief_detector(org,lam/1000,m)['xy']*1000
lo=w.chief_detector(org,(lam-.005)/1000,m)['xy']*1000;hi=w.chief_detector(org,(lam+.005)/1000,m)['xy']*1000
disp=(hi-lo)/.01;dh=disp/np.linalg.norm(disp);cross=np.array([-dh[1],dh[0]])
DUM_PER_NM=float(np.linalg.norm(disp));ZFOCUS=-5.09946;AP=450.;
def fwhm(x,y):
 y=np.asarray(y,float);x=np.asarray(x,float);pk=int(np.argmax(y));h=y[pk]/2
 L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
def analyze(P,D,sel,z,label):
 plane=det['P']+z*normal;t=((plane-P)@normal)/(D@normal)
 if np.any(t[sel]<=0):return {'subset':label,'status':'invalid nonforward','forward':int(np.sum(t[sel]>0))}
 hit=P[sel]+t[sel,None]*D[sel];xy=(det['R'].T@(hit-det['P']).T).T[:,:2]*1000
 s=(xy-chief)@dh;c=(xy-chief)@cross;keep=np.abs(c)<=AP;s=s[keep]
 # Same physical 0.5-um histogram grid for all grid levels; equal-solid-angle rule gives equal ray weights.
 dx=.5;edges=np.arange(np.floor((s.min()-100)/dx)*dx,np.ceil((s.max()+100)/dx)*dx+dx,dx);cent=(edges[:-1]+edges[1:])/2;cnt,_=np.histogram(s,bins=edges);out={'subset':label,'ray_count':int(len(s)),'cross_aperture_fraction':float(len(s)/len(sel)),'span_um':[float(s.min()),float(s.max())], 'quantile_width_um':{str(q):float(np.quantile(s,(1+q)/2)-np.quantile(s,(1-q)/2)) for q in [.5,.68,.9,.95,.99]}}
 out['quantile_width_nm']={q:val/DUM_PER_NM for q,val in out['quantile_width_um'].items()}
 out['hist_fwhm_by_bin_um']={};
 for bw in [1.,2.,4.,9.,18.]:
  ee=np.arange(edges[0],edges[-1]+bw,bw);cc,_=np.histogram(s,bins=ee);xx=(ee[:-1]+ee[1:])/2;fw=fwhm(xx,cc);out['hist_fwhm_by_bin_um'][str(bw)]=fw; 
 # KDE-like Gaussian smoothing of fixed fine histogram, sigma is physical smoothing bandwidth.
 out['smooth_fwhm_by_sigma_um']={}
 for sig in [2.,4.5,9.,18.,36.]:
  sm=gaussian_filter1d(cnt.astype(float),sig/dx,mode='constant');fw=fwhm(cent,sm);out['smooth_fwhm_by_sigma_um'][str(sig)]=fw
 out['smooth_fwhm_by_sigma_nm']={k:(None if v is None else v/DUM_PER_NM) for k,v in out['smooth_fwhm_by_sigma_um'].items()}
 out['peak_um_by_sigma']={k:float(cent[np.argmax(gaussian_filter1d(cnt.astype(float),float(k)/dx,mode='constant'))]) for k in ['2.0','4.5','9.0','18.0','36.0']}
 return out
outdir=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_geometric_line_profile_v3_continuous';outdir.mkdir(parents=True,exist_ok=True)
start=time.time();rows=[]
for nr,nphi in [(64,128),(128,256),(256,512)]:
 p=w.pupil_data(org,lam,m,nr,nphi);P=np.asarray(p['points']);D=np.asarray(p['directions']);n=len(P);hold=(np.arange(n)%5==0)
 rr=[]
 for z,zn in [(0.,'sensor'),(ZFOCUS,'shifted_focus_diagnostic')]:
  for sel,label in [(np.ones(n,bool),'all'),(~hold,'train80'),(hold,'holdout20')]:rr.append({'plane':zn,**analyze(P,D,sel,z,label)})
 row={'grid':[nr,nphi],'ray_failures':p['fail'],'accepted_fraction':p['accepted_fraction'],'profiles':rr,'elapsed_s':time.time()-start};rows.append(row)
 cp={'identity':'geometry-only line-profile convergence using fixed physical projections, 0.5um base bins, histogram rebinning, Gaussian-smoothed density, and ECDF widths; not diffraction PSF or final extracted LSF','fiber':5,'source_center_mm':org.tolist(),'wavelength_nm':lam,'order':m,'NA':w.CFG['na'],'dispersion_vector_um_per_nm':disp.tolist(),'dispersion_norm_um_per_nm':DUM_PER_NM,'threshold_0p020nm_um':.02*DUM_PER_NM,'aperture_halfwidth_um':AP,'focus_shift_mm':ZFOCUS,'levels':rows,'source_table_sha256':hashlib.sha256(TAB.read_bytes()).hexdigest().upper(),'wavefront_sha256':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'limitations':['geometric rays exclude diffraction and do not by themselves prove final LSF','point source only, not full 400um core','equal-solid-angle direction quadrature corresponds to equal ray power per pupil direction','profile is conditioned on cross-aperture ±450um and does not model complete fixed extraction operator','local detector chief-line calibration only']}
 (outdir/'checkpoint.json').write_text(json.dumps(cp,indent=2)+'\n',encoding='utf-8');print('DONE LEVEL',nr,nphi,'elapsed',round(time.time()-start,1),flush=True)
cp['elapsed_s']=time.time()-start;(outdir/'result.json').write_text(json.dumps(cp,indent=2)+'\n',encoding='utf-8')
print('RESULT_SHA256',hashlib.sha256((outdir/'result.json').read_bytes()).hexdigest().upper(),flush=True)
