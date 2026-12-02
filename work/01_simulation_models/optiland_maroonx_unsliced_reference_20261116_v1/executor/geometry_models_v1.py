import json,math
import numpy as np

def na_f(f): return 1/math.sqrt(1+4*f*f)
def f_from_na(n): return math.sqrt(1-n*n)/(2*n)
def science_orders(g,blaze,band=(200.,600.)):
 k=2e6*math.sin(math.radians(blaze))/g;out=[]
 for m in range(max(1,math.ceil(k/band[1]-.5)),math.floor(k/band[0]+.5)+1):
  lo=max(band[0],k/(m+.5));hi=min(band[1],k/(m-.5))
  if hi>lo:out.append({'m':m,'lambda_min_nm':lo,'lambda_max_nm':hi,'FSR_center_nm':k/(m*m)})
 return k,out
def propagating_orders(g,alpha,band=(200.,600.)):
 d=1/g;sa=math.sin(math.radians(alpha));out=[]
 qmin=math.floor(g*200e-6*(math.sin(math.radians(alpha))-1))-1
 qmax=math.ceil(g*200e-6*(math.sin(math.radians(alpha))+1))+1
 for q in range(qmin,qmax+1):
  if q==0:continue
  valid=[]
  for L in band:
   sb=q*L*1e-6/d-sa
   if abs(sb)<=1:valid.append(float(L))
  if valid:out.append({'q':q,'lambda_sample_min_nm':min(valid),'lambda_sample_max_nm':max(valid)})
 return out

def n_sellmeier(lam_nm,mat):
 u=lam_nm/1000;return math.sqrt(1+sum(a*u*u/(u*u-b) for a,b in zip(mat['A'],mat['B_um2'])))
def prism_map(mat,Fcam,incidence_deg=30.,apex_deg=60.,samples=401):
 i=math.radians(incidence_deg);A=math.radians(apex_deg);out=[]
 for L in np.linspace(200,600,samples):
  n=n_sellmeier(float(L),mat);r1=math.asin(math.sin(i)/n);r2=A-r1;z=n*math.sin(r2)
  if abs(z)>1:out.append({'lambda_nm':float(L),'deviation_deg':None,'camera_y_mm':None});continue
  e=math.asin(z);dev=i+e-A;out.append({'lambda_nm':float(L),'deviation_deg':math.degrees(dev),'camera_y_mm':Fcam*math.tan(dev)})
 return out
def grism_map(Fcam,g=600.,samples=401,qrange=range(-3,4)):
 d=1/g;out=[]
 for L in np.linspace(200,600,samples):
  orders={}
  for q in qrange:
   if q==0:continue
   z=q*L*1e-6/d
   if abs(z)<=1:orders[str(q)]={'beta_deg':math.degrees(math.asin(z)),'camera_y_mm':Fcam*math.tan(math.asin(z))}
  out.append({'lambda_nm':float(L),'orders':orders})
 return out

def grism_caF2_surface_map(mat,Fcam,g=600.,apex_deg=30.,incidence_deg=15.,primary_q=-1,samples=401):
 # CaF2 wedge, then transmission grating at exit surface; local phase match n*sin(r2)+q*lambda*g=sin(e).
 A=math.radians(apex_deg);i=math.radians(incidence_deg);out=[]
 for L in np.linspace(200,600,samples):
  n=n_sellmeier(float(L),mat);r1=math.asin(math.sin(i)/n);r2=A-r1;orders={}
  for q in range(-20,21):
   z=n*math.sin(r2)+q*L*1e-6*g
   if abs(z)<=1:
    e=math.asin(z);orders[str(q)]={'exit_angle_deg':math.degrees(e),'camera_y_mm':Fcam*math.tan(e),'propagates':True}
  out.append({'lambda_nm':float(L),'n':n,'r1_deg':math.degrees(r1),'r2_deg':math.degrees(r2),'orders':orders,'primary_q':str(primary_q),'primary_present':str(primary_q) in orders})
 return out,{'kind':'CaF2 wedge plus exit-surface transmission grating','material':'Corning CaF2 Code9575','sellmeier_source':mat['source'],'valid_nm':mat['valid_wavelength_nm'],'apex_deg':apex_deg,'incidence_deg':incidence_deg,'grating_lines_per_mm':g,'primary_q':primary_q,'camera_f_mm':Fcam,'scope':'fixed Snell + tangential phase match; bare surface-grating geometry, not VPH efficiency'}
