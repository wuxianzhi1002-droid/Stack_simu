from pathlib import Path
import json,hashlib,time
import numpy as np
OUT=Path(r'''work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_rs_airy_linearphase_control_v5''');OUT.mkdir(parents=True,exist_ok=True)
lam_nm=365.5;lam_mm=lam_nm*1e-6; k=2*np.pi/lam_mm; a=5.;D=2*a;f=1000.;nr,nphi=96,256;alpha=50e-6
phi=(np.arange(nphi)+.5)*2*np.pi/nphi; x=np.arange(-.12,.120001,.002); t0=time.time();profiles={};
for nr in (512,1024):
 nodes,weights=np.polynomial.legendre.leggauss(nr);rad=(nodes+1)*a/2;wr=weights*a/2;rr,pp=np.meshgrid(rad,phi,indexing='ij');xp=(rr*np.cos(pp)).ravel();yp=(rr*np.sin(pp)).ravel();area=(rr*wr[:,None]*(2*np.pi/nphi)).ravel()
 for name,slope in [('zero',0.),('tilt_plus',alpha),('tilt_minus',-alpha)]:
  I=[]
  for i in range(0,len(x),4):
   xx=x[i:i+4,None];r=np.sqrt((xx-xp[None,:])**2+yp[None,:]**2+f*f);ob=f/r;phs=np.remainder(k*(slope*xp[None,:]-np.sqrt(f*f+xp[None,:]**2+yp[None,:]**2)[None,:]+r),2*np.pi);E=np.sum(area[None,:]*ob*np.exp(1j*phs)/(lam_mm*r),axis=1);I.extend(np.abs(E)**2)
  I=np.asarray(I);p=int(np.argmax(I));half=I[p]/2;L=next((j for j in range(p-1,-1,-1) if I[j]<half<=I[j+1]),None);R=next((j for j in range(p,len(x)-1) if I[j]>=half>I[j+1]),None);xl=None if L is None else x[L]+(half-I[L])*(x[L+1]-x[L])/(I[L+1]-I[L]);xr=None if R is None else x[R]+(half-I[R])*(x[R+1]-x[R])/(I[R]-I[R+1])
  profiles[f'NR{nr}_{name}']={'nr_nphi':[nr,nphi],'slope_rad':slope,'peak_um':float(x[p]*1000),'fwhm_um':None if L is None or R is None else float((xr-xl)*1000),'center_intensity':float(I[np.argmin(abs(x))]),'peak_intensity':float(I[p]),'edge_over_peak':[float(I[0]/I[p]),float(I[-1]/I[p])],'half_crossing_indices':[L,R],'intensity':I.tolist()}
expected=1.028*lam_mm*f/D*1000
summary={'identity':'scalar direct RS control using same exp(i*k*(pupil_phase+r))/(lambda*r) kernel and source-side obliquity as v57; uniform circular pupil with exact converging spherical reference phase','lambda_nm':lam_nm,'lambda_mm':lam_mm,'pupil_radius_mm':a,'focal_distance_mm':f,'nr_nphi_levels':[[512,nphi],[1024,nphi]],'detector_x_grid_mm':[float(x[0]),float(x[-1])],'detector_dx_um':float((x[1]-x[0])*1000),'linear_phase_rad_per_mm':alpha,'expected_Airy_FWHM_um':expected,'expected_linear_phase_shift_um':alpha*f*1000,'profiles':profiles,'elapsed_s':time.time()-t0,'notes':['Area quadrature is radial Gauss-Legendre × uniform azimuth; each term is physical pupil area.','Pupil phase is -sqrt(f^2+x^2+y^2), exactly focusing to Q=(0,0,f); sensor z=f; source-normal obliquity f/r.','This is a kernel/coordinate control only, not v57 optical validation.']}
p=OUT/'control.json';p.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps({**summary,'profiles':{k:{kk:vv for kk,vv in v.items() if kk!='intensity'} for k,v in profiles.items()}},indent=2));print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
