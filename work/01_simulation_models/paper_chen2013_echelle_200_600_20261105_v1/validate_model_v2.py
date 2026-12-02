"""Numerical/finite-pupil checks for design_model_v2; no physical camera prescription."""
from pathlib import Path
import json,math,hashlib,sys,platform,csv
import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import design_model_v2 as model
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'results_v2'
p=model.PARAM;sy=model.setup();d=1/p['line_density_per_mm'];f=p['f_cam_mm'];pixel=p['pixel_um']/1000

def line_width(l,m,aberr_um=0.,step_nm=5e-5,nfft=32768):
 j=model.fieldjac(l,m,sys=sy);eps=1e-4
 _,yp=model.trace(l+eps,m,sys=sy);_,ym=model.trace(l-eps,m,sys=sy);disp=abs(float((yp-ym)/(2*eps)))
 source_w=abs(j[1,0])*p['slit_width_um']/1000/disp
 source_h=abs(j[1,1])*p['slit_height_um']/1000/disp
 pix=pixel/disp
 # Circular incident pupil, locally transformed by angular magnification A.
 # Ellipse pupil transfer: effective D along camera main = D/||A^T e_main||.
 angular_row=j[1,:]*(p['f_col_mm']/p['f_cam_mm'])
 D_eff=p['beam_diameter_mm']/np.linalg.norm(angular_row)
 freq=np.fft.fftfreq(nfft,step_nm)
 u=abs(freq)*l*1e-6*f/(D_eff*disp)
 otf=np.zeros_like(freq);mask=u<1
 otf[mask]=2/np.pi*(np.arccos(u[mask])-u[mask]*np.sqrt(1-u[mask]**2))
 H=otf*np.sinc(source_w*freq)*np.sinc(source_h*freq)*np.sinc(pix*freq)
 if aberr_um:
  sigma=aberr_um/1000/disp/(2*np.sqrt(2*np.log(2)))
  H*=np.exp(-2*np.pi**2*sigma*sigma*freq**2)
 lsf=np.fft.fftshift(np.fft.ifft(H).real)
 mid=nfft//2;half=lsf[mid]/2
 ix=mid+np.flatnonzero(lsf[mid:]<=half)[0]
 x0=(ix-1-mid)*step_nm;x1=(ix-mid)*step_nm
 root=x0+(half-lsf[ix-1])/(lsf[ix]-lsf[ix-1])*(x1-x0)
 return dict(lambda_nm=float(l),order=int(m),fwhm_nm=float(2*root),fwhm_pixels=float(2*root/pix),disp_mm_per_nm=disp,effective_main_pupil_mm=float(D_eff),slit_top_hat_nm=float(source_w),slit_height_leak_nm=float(source_h),pixel_top_hat_nm=float(pix),aberration_budget_fwhm_um=float(aberr_um))

def hit(pos,s,h,point):
 t=model.dot(point-pos,h)/model.dot(s,h)
 return pos+t[...,None]*s,t

def finite_pupil():
 # 1 center and 8 radial rings, 48 azimuths each = 385 pupil points.
 pup=[(0.,0.)]
 for r in np.linspace(1/8,1,8)*p['beam_diameter_mm']/2:
  for a in np.arange(48)*2*np.pi/48:pup.append((r*np.cos(a),r*np.sin(a)))
 pup=np.array(pup)
 rot=p['slit_rotation_deg']*model.RAD
 uw=np.cos(rot)*sy['ai']+np.sin(rot)*sy['ci'];vh=-np.sin(rot)*sy['ai']+np.cos(rot)*sy['ci']
 foot=pup[:,0,None]*uw+pup[:,1,None]*vh
 ent=p['prism_entry_distance_mm']*sy['sg']
 inside_ref=model.snell(sy['sg'],sy['h1'],1.,model.caf2(400.))
 ext=ent+p['prism_internal_reference_path_mm']*inside_ref
 e1=model.unit(np.cross(sy['main'],sy['h1']));e2=model.unit(np.cross(sy['main'],sy['h2']))
 collect=ext+150*sy['cam']
 extents=np.zeros(5);minimum_glass_path=np.inf;max_glass_path=0.;critical_margin=np.inf;bad=0;total=0
 # All order endpoints plus midpoint; field center and 4 slit corners.
 fields=[(0,0)]+[(u,v) for u in [-.015,.015] for v in [-.025,.025]]
 for m,lo,hi in model.intervals():
  for l in np.linspace(lo,hi,5):
   for u,v in fields:
    si=model.unit(sy['si']+u/p['f_col_mm']*uw+v/p['f_col_mm']*vh)
    pg=foot-(foot[:,2]/si[2])[:,None]*si
    di=model.grating(l,m,si)
    pin,tin=hit(pg,di,sy['h1'],ent)
    dg=model.snell(di,sy['h1'],1.,model.caf2(l))
    pout,tglass=hit(pin,dg,sy['h2'],ext)
    dout=model.snell(dg,sy['h2'],model.caf2(l),1.)
    pc,tc=hit(pout,dout,sy['cam'],collect)
    q1=pin-ent;q2=pout-ext;qc=pc-collect
    cross1=abs(model.dot(q1,e1));cross2=abs(model.dot(q2,e2));main=abs(model.dot(q1,sy['main']));main2=abs(model.dot(q2,sy['main']));rad=np.linalg.norm(qc,axis=-1)
    extents=np.maximum(extents,[cross1.max(),cross2.max(),main.max(),main2.max(),rad.max()])
    valid=(abs(pg[:,0])<=25)&(abs(pg[:,1])<=20)&(cross1<=25)&(cross2<=25)&(main<=20)&(main2<=20)&(tin>0)&(tglass>0)&(tc>0)&(rad<=25)
    total+=len(pup);bad+=np.count_nonzero(~valid)
    minimum_glass_path=min(minimum_glass_path,float(np.min(tglass)));max_glass_path=max(max_glass_path,float(np.max(tglass)))
    r2=math.acos(np.clip(float(model.dot(dg,sy['h2'])),-1,1));crit=math.asin(1/model.caf2(l));critical_margin=min(critical_margin,(crit-r2)/model.RAD)
 return dict(rays=total,pupil_points=len(pup),field_points=len(fields),wavelengths_per_order=5,failed_geometric_acceptance=bad,max_half_extents_mm=dict(prism_entry_cross=extents[0],prism_exit_cross=extents[1],prism_entry_main=extents[2],prism_exit_main=extents[3],collector_radius=extents[4]),prism_glass_path_mm=[minimum_glass_path,max_glass_path],minimum_TIR_margin_deg=critical_margin,entry_center_mm=ent.tolist(),exit_center_mm=ext.tolist(),entry_plane_axes=[e1.tolist(),sy['main'].tolist()],exit_plane_axes=[e2.tolist(),sy['main'].tolist()],collector_center_mm=collect.tolist(),collector_plane_normal=sy['cam'].tolist(),collector_clear_diameter_mm=50.,collector_to_image_effective_focal_length_mm=300.,comment='collector is an ideal acceptance plane and angular camera, not a manufactured mirror surface')

def main():
 results=[]
 for m,lo,hi in model.intervals():
  for l in np.linspace(lo,hi,21):
   a=line_width(l,m,0.);b=line_width(l,m,10.)
   results.append(dict(a,with_10um_aberration_budget_fwhm_nm=b['fwhm_nm']))
 worst=max(results,key=lambda x:x['fwhm_nm']);worst10=max(results,key=lambda x:x['with_10um_aberration_budget_fwhm_nm'])
 samples=[]
 for l in [200,250,300,400,500,600]:
  m=int(np.floor(model.K()/l+.5));samples.append(dict(line_width(l,m),with_10um_aberration_budget_fwhm_nm=line_width(l,m,10.)['fwhm_nm']))
 conv=[]
 for dx,nfft in [(5e-5,32768),(2.5e-5,65536),(5e-5,65536)]:
  conv.append(dict(step_nm=dx,nfft=nfft,**line_width(worst10['lambda_nm'],worst10['order'],10.,dx,nfft)))
 allowable=brentq(lambda b:line_width(worst10['lambda_nm'],worst10['order'],b)['fwhm_nm']-.04,0,60)
 pupil=finite_pupil()
 # Check format/spacing at doubled wavelength and common-y sampling and Jacobian steps.
 curves=[]
 for m,lo,hi in model.intervals():
  l=np.linspace(lo,hi,601);x,y=model.trace(l,m,sys=sy);curves.append((m,l,x,y))
 mingap=np.inf
 for aa,bb in zip(curves,curves[1:]):
  m,l,x,y=aa;mm,ll,xx,yy=bb;lo=max(y.min(),yy.min());hi=min(y.max(),yy.max())
  if hi<=lo:continue
  common=np.linspace(lo,hi,301);l1=np.interp(common,y,l);l2=np.interp(common,yy,ll)
  x1,_=model.trace(l1,m,sys=sy);x2,_=model.trace(l2,mm,sys=sy)
  j1=model.fieldjac(l1,m,sys=sy);j2=model.fieldjac(l2,mm,sys=sy)
  hx1=abs(j1[:,0,0])*.015+abs(j1[:,0,1])*.025;hx2=abs(j2[:,0,0])*.015+abs(j2[:,0,1])*.025
  mingap=min(mingap,float(np.min(abs(x1-x2)-hx1-hx2)))
 gas=[]
 for n0 in [1.,1.0004,1.001]:
  ps=dict(p,ambient_index_approx=n0);vals=[]
  for m,lo,hi in model.intervals(ps):
   l=np.linspace(lo,hi,21);x,y=model.trace(l,m,ps)
   eps=1e-4;_,yp=model.trace(l+eps,m,ps);_,ym=model.trace(l-eps,m,ps);disp=(yp-ym)/(2*eps)
   j=model.fieldjac(l,m,ps);vals.extend(((abs(j[:,1,0])*.03+abs(j[:,1,1])*.05)/abs(disp)).tolist())
  gas.append(dict(constant_gas_index=n0,max_geometric_slit_width_nm=max(vals),comment='bounded constant-index sensitivity, not UV nitrogen dispersion validation'))
 # Local nonlinear source map vs finite-difference Jacobian.
 err=[]
 for l in [200.,400.,600.]:
  m=int(np.floor(model.K()/l+.5));x,y=model.trace(l,m,sys=sy);j=model.fieldjac(l,m,sys=sy)
  for u,v in [(-.015,-.025),(.015,-.025),(-.015,.025),(.015,.025)]:
   xx,yy=model.trace(l,m,sys=sy,du_mm=u,dv_mm=v);pred=np.array([x,y])+j@np.array([u,v]);err.append(np.linalg.norm(pred-np.array([xx,yy])))
 summary=dict(wavelength_order_samples=len(results),ideal_FWHM_nm_range=[min(x['fwhm_nm'] for x in results),max(x['fwhm_nm'] for x in results)],minimum_FWHM_pixels=min(x['fwhm_pixels'] for x in results),worst_ideal=worst,worst_with_10um_budget=worst10,maximum_10um_budget_FWHM_nm=max(x['with_10um_aberration_budget_fwhm_nm'] for x in results),allowable_gaussian_camera_aberration_fwhm_um_at_worst_sample=allowable,aberration_model='Unverified tolerance budget only, not actual raytraced aberration. Gaussian added solely to quantify allowed blur.',sample_table=samples,fft_convergence=conv,finite_pupil=pupil,refined_min_geometric_edge_gap_mm=mingap,local_source_linearization_max_error_um=max(err)*1000,gas_sensitivity=gas,validation='L2 within ideal angular plus circular-pupil scalar LSF model; no full optical prescription, measured LSF, throughput or crosstalk validation')
 (OUT/'validation_v2.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
 with (OUT/'linewidth_samples_v2.csv').open('w',newline='',encoding='utf-8') as fp:
  w=csv.DictWriter(fp,fieldnames=results[0].keys());w.writeheader();w.writerows(results)
 fig,axs=plt.subplots(1,2,figsize=(12,4.5),constrained_layout=True)
 l=np.array([x['lambda_nm'] for x in results]);fw=np.array([x['fwhm_nm'] for x in results]);fb=np.array([x['with_10um_aberration_budget_fwhm_nm'] for x in results]);ix=np.argsort(l)
 axs[0].plot(l[ix],fw[ix],label='Ideal slit + circular pupil + pixels');axs[0].plot(l[ix],fb[ix],label='With 10 um camera blur budget');axs[0].axhline(.04,c='red',ls='--',label='Target 0.04 nm');axs[0].set(xlabel='Vacuum wavelength (nm), n0=1 approximation',ylabel='Pixel-integrated LSF FWHM (nm)',title='Predicted first-order performance');axs[0].legend(fontsize=8);axs[0].grid(alpha=.2)
 axs[1].plot(l[ix],np.array([x['fwhm_pixels'] for x in results])[ix]);axs[1].axhline(2,c='red',ls='--');axs[1].set(xlabel='Wavelength (nm)',ylabel='FWHM / pixel interval',title='Sampling check');axs[1].grid(alpha=.2)
 fig.savefig(OUT/'resolution_and_sampling_v2.png',dpi=180);plt.close(fig)
 print(json.dumps({k:v for k,v in summary.items() if k not in ['worst_ideal','worst_with_10um_budget','sample_table']},indent=2))
 print('SAMPLES',json.dumps(samples))
if __name__=='__main__':main()
