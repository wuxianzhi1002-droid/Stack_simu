from __future__ import annotations
import json, math, hashlib
from pathlib import Path
import numpy as np
from scipy.special import j1
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
lam=0.0003655; k=2*np.pi/lam; f=500.0; a=8.0; NA=0.00625
# Plane normal tilted to match the orientation used by the v57 detector local frame.
theta=math.atan2(0.5756867097842178,0.8167239661967374)
u=np.array([math.cos(theta),0.,math.sin(theta)]); v=np.array([0.,1.,0.]); normal=np.cross(u,v)
# Detector pixels are 9 um squares; integrate each pixel with a fixed 3x3 midpoint rule.
pix_mm=0.009; sub=3; patch_n=15; offsets=(np.arange(sub)+.5)/sub-.5
centers=np.arange(patch_n)-(patch_n-1)/2
ss,tt=np.meshgrid(centers*pix_mm,centers*pix_mm,indexing='xy')
subtargets=[]; owner=[]
for iy in range(patch_n):
 for ix in range(patch_n):
  for oy in offsets:
   for ox in offsets:
    subtargets.append(np.array([0.,0.,f])+u*(ss[iy,ix]+ox*pix_mm)+v*(tt[iy,ix]+oy*pix_mm)); owner.append((iy,ix))
subtargets=np.asarray(subtargets); owner=np.asarray(owner)
def airy(x,y):
 rr=np.sqrt(x*x+y*y); z=2*np.pi*a*rr/(lam*f); out=np.ones_like(z); m=np.abs(z)>1e-12; out[m]=(2*j1(z[m])/z[m])**2; return out*(math.pi*a*a/(lam*f)**2)
def airy_pixel_map():
 vals=np.zeros((patch_n,patch_n))
 for oy in offsets:
  for ox in offsets:
   x=(ss+ox*pix_mm)*math.cos(theta); y=tt+oy*pix_mm
   vals+=airy(x,y)*math.cos(theta)/(sub*sub)
 return vals
def rs_pixel_map(nr,nphi):
 # Nested in area: equal-area radial midpoint x uniform azimuth; deterministic quadrature.
 rho=np.sqrt((np.arange(nr)+.5)/nr); ph=np.arange(nphi)*2*np.pi/nphi
 R,P=np.meshgrid(rho,ph,indexing='ij'); U=(R*np.cos(P)).ravel(); V=(R*np.sin(P)).ravel()
 xp=a*U; yp=a*V; r0=np.sqrt(f*f+xp*xp+yp*yp)
 gamma_cos=np.sqrt(1-NA*NA*(U*U+V*V)); omega=2*np.pi*(1-math.sqrt(1-NA*NA)); J=a*a
 # v5 continuous uniform-solid-angle radiance amplitude, with dA=J dU dV.
 E=NA/np.sqrt(J*gamma_cos*omega); dA=np.pi*a*a/(nr*nphi); amp=E*dA
 I=np.zeros(len(subtargets)); chunk=3
 for st in range(0,len(subtargets),chunk):
  q=subtargets[st:st+chunk]; delta=q[:,None,:]-np.column_stack((xp,yp,np.zeros_like(xp)))[None,:,:]
  dist=np.linalg.norm(delta,axis=2); cosout=delta[:,:,2]/dist
  opl=-r0[None,:]+dist
  field=np.sum(amp[None,:]*cosout*np.exp(1j*k*opl)/(lam*dist),axis=1)
  I[st:st+len(q)]=np.abs(field)**2
 pixels=np.zeros((patch_n,patch_n)); np.add.at(pixels,(owner[:,0],owner[:,1]),I/(sub*sub))
 return pixels*math.cos(theta)

def fwhm(x,y):
 p=int(np.argmax(y)); h=y[p]/2
 L=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None); R=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 return float((x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]))-(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L])))
ref=airy_pixel_map(); rows=[]
for nr,nphi in ((64,128),(64,256),(128,256)):
 z=rs_pixel_map(nr,nphi)*(pix_mm**2); refpow=ref*(pix_mm**2); refsum=refpow.sum(); zsum=z.sum(); zn=z/zsum; rn=refpow/refsum
 lsfz=z.sum(axis=0); lsfr=refpow.sum(axis=0); x=centers*pix_mm*1000
 rows.append({'nr':nr,'nphi':nphi,'samples':nr*nphi,'pixel_integral_mm2_rule':'fixed 3x3 midpoint per 9um square; average intensity multiplied by pixel area and central detector flux projection cos(theta)','patch_capture_fraction_of_each_model_patch_sum':1.0,'rs_patch_capture_power':float(zsum),'airy_patch_capture_power':float(refsum),'rs_peak_pixel':[int(q) for q in np.unravel_index(np.argmax(z),z.shape)],'airy_peak_pixel':[int(q) for q in np.unravel_index(np.argmax(ref),ref.shape)],'normalized_map_max_abs_diff':float(np.max(np.abs(zn-rn))),'normalized_map_rmse':float(np.sqrt(np.mean((zn-rn)**2))),'normalized_map_corr':float(np.corrcoef(zn.ravel(),rn.ravel())[0,1]),'rs_pixel_lsf_fwhm_um':fwhm(x,lsfz),'airy_pixel_lsf_fwhm_um':fwhm(x,lsfr),'rs_pixel_map':z.tolist(),'airy_pixel_map':ref.tolist()})
res={'control':'2D fixed-pixel power integration of scalar RS on an actual tilted plane with scalar RS source-plane obliquity; v5 continuous uniform-solid-angle pupil amplitude; compared in absolute power with unit-normalized pixel-integrated Airy.','geometry':{'lambda_mm':lam,'focus_mm':f,'pupil_radius_mm':a,'NA':NA,'tilt_rad':theta,'tilt_deg':math.degrees(theta),'detector_tangent_dispersion':u.tolist(),'detector_tangent_cross':v.tolist(),'detector_normal':normal.tolist(),'pixel_mm':pix_mm,'subpixel_midpoints_per_axis':sub,'patch_pixels':[patch_n,patch_n]},'analytic_reference':'Uniform-pupil Airy intensity projected onto tilted-plane coordinates and integrated using the identical 3x3 pixel quadrature. v5 solid-angle apodization is included in RS and is near-uniform at NA=0.00625.','levels':rows,'limits':['Detector flux uses central-ray projection cos(theta); this is a scalar paraxial flux proxy rather than a vector Poynting calculation.','Near-field exact RS and projected Airy differ slightly due to obliquity and the weak v5 angular apodization.','Patch sums are each model local sums and are not absolute system throughput.','Ideal control only; it validates kernel/tilt/pixel-area implementation, not actual v57 wavefront, fiber radiance, finite-core response, or fullband LSF.'],'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper()}
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/tilted_detector_airy_control_v6';out.mkdir(parents=True,exist_ok=True);p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print(json.dumps({'levels':[{k:v for k,v in row.items() if not k.endswith('_map')} for row in rows],'runner_sha':res['runner_sha256']},indent=2));print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
