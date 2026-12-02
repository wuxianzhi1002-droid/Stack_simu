from __future__ import annotations
import json, math, hashlib
from pathlib import Path
import numpy as np
from scipy.special import j1
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
lam=0.0003655; k=2*np.pi/lam; f=500.0; a=8.0; nphi=256
# Actual v57 f5/m61/node21 dispersion direction in the chief-ray frame.
theta=math.atan2(0.5756867097842178,0.8167239661967374)
step=0.25; s_um=np.arange(-100.0,100.0001,step); s_mm=s_um/1000.0

def fwhm(x,y):
 p=int(np.argmax(y)); h=y[p]/2
 L=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None); R=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]); xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]); return float(xr-xl)
def airy_prof(x_um):
 u=2*np.pi*a*(x_um/1000)/(lam*f); z=np.ones_like(u); mask=np.abs(u)>1e-13; z[mask]=(2*j1(u[mask])/u[mask])**2; return z
analytic=airy_prof(s_um); analytic_tilt=airy_prof(s_um*np.cos(theta)); analytic_tilt/=analytic_tilt.max()
def rs_profile(nr,theta_rad):
 r=np.sqrt((np.arange(nr)+0.5)/nr)*a; phi=np.arange(nphi)*(2*np.pi/nphi); rr,pp=np.meshgrid(r,phi,indexing='ij'); xp=(rr*np.cos(pp)).ravel(); yp=(rr*np.sin(pp)).ravel(); r0=np.sqrt(f*f+xp*xp+yp*yp); opl=-r0; area=math.pi*a*a/(nr*nphi); u=np.array([np.cos(theta_rad),0.0,np.sin(theta_rad)]); out=np.zeros(len(s_mm),complex)
 for st in range(0,len(s_mm),10):
  ss=s_mm[st:st+10]; qx=ss[:,None]*u[0]; qz=f+ss[:,None]*u[2]; R=np.sqrt((qx-xp[None,:])**2+yp[None,:]**2+qz**2); ob=qz/R; out[st:st+len(ss)]=np.sum(area*ob*np.exp(1j*k*(opl[None,:]+R))/(lam*R),axis=1)
 I=np.abs(out)**2; return I/I.max()
rows=[]
for nr in (64,128,256):
 I0=rs_profile(nr,0.0); It=rs_profile(nr,theta)
 rows.append({'nr':nr,'nphi':nphi,'samples':nr*nphi,'planar_peak_um':float(s_um[np.argmax(I0)]),'planar_fwhm_um':fwhm(s_um,I0),'planar_vs_airy_corr':float(np.corrcoef(I0,analytic)[0,1]),'tilted_peak_um':float(s_um[np.argmax(It)]),'tilted_fwhm_um':fwhm(s_um,It),'tilted_vs_projected_airy_corr':float(np.corrcoef(It,analytic_tilt)[0,1]),'tilted_to_planar_ratio':float(fwhm(s_um,It)/fwhm(s_um,I0)),'planar_profile':I0.tolist(),'tilted_profile':It.tolist()})
res={'control':'Exact scalar RS on a planar and tilted observation plane for a uniformly illuminated circular pupil exactly focused at their intersection.','inputs':{'lambda_mm':lam,'focus_distance_mm':f,'pupil_radius_mm':a,'azimuth_nodes':nphi,'tilt_rad':float(theta),'tilt_deg':float(np.degrees(theta)),'tilt_from_v57_detector_direction':True,'line_sampling_um':step,'line_halfwidth_um':100.0,'pupil_quadrature':'equal-area radial midpoint times uniform azimuth; levels 64/128/256 脳 256'},'analytic':'I_Airy(x)=[2J1(2蟺ax/(位f))/(2蟺ax/(位f))]^2; tilted-plane coordinate s has x鈮坰 cos胃 near focus, hence FWHM_s鈮團WHM_Airy/cos胃. Exact RS includes axial variation and obliquity.','expected':{'airy_fwhm_um_approx':float(1.028*lam*f/(2*a)*1000),'tilted_projected_fwhm_um_approx':float(1.028*lam*f/(2*a)*1000/np.cos(theta)),'peak_um':0.0},'levels':rows,'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'limits':['Analytic projection omits second-order defocus and obliquity variation; exact RS is primary.','Numerical coordinate control only; does not establish v57 instrument LSF or detector extraction.']}
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/tilted_detector_airy_control_v1';out.mkdir(parents=True,exist_ok=True);p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print(json.dumps({'levels':[ {k:v for k,v in row.items() if not k.endswith('_profile')} for row in rows],'expected':res['expected'],'runner_sha':res['runner_sha256']},indent=2));print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
