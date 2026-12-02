"""Deterministic RS quadrature control against the Airy transform of a uniform disk."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
from scipy.special import j1
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
lam_mm=.0004; a_mm=1.0; z_mm=1.0e6; k=2*np.pi/lam_mm
rows=[]
for nr,nphi in ((8,64),(16,64),(16,128),(32,128),(64,256)):
 rr=np.sqrt((np.arange(nr)+.5)/nr)*a_mm;pp=np.arange(nphi)*2*np.pi/nphi;R,P=np.meshgrid(rr,pp,indexing='ij');px=(R*np.cos(P)).ravel();py=(R*np.sin(P)).ravel();n=len(px)
 # Reference field is exact Fourier transform of a uniform circular pupil in the Fraunhofer limit.
 u=np.linspace(-8,8,321);x=u*lam_mm*z_mm/(2*np.pi*a_mm);Q=np.column_stack((x,np.zeros_like(x),np.full_like(x,z_mm)))
 tri=Delaunay(np.column_stack((px,py)));simp=tri.simplices
 # corrected below: triangle areas by determinant
 p0=np.column_stack((px[simp[:,0]],py[simp[:,0]]));p1=np.column_stack((px[simp[:,1]],py[simp[:,1]]));p2=np.column_stack((px[simp[:,2]],py[simp[:,2]]));ta=np.abs((p1[:,0]-p0[:,0])*(p2[:,1]-p0[:,1])-(p1[:,1]-p0[:,1])*(p2[:,0]-p0[:,0]))/2
 darea=np.bincount(simp.ravel(),weights=np.repeat(ta/3,3),minlength=n);exact=np.full(n,np.pi*a_mm*a_mm/n)
 def field(weights):
  out=np.empty(len(Q),complex)
  for st in range(0,len(Q),8):
   q=Q[st:st+8];dx=q[:,None,0]-px[None,:];dy=q[:,None,1]-py[None,:];dz=q[:,None,2];r=np.sqrt(dx*dx+dy*dy+dz*dz);phase=k*(r-z_mm);cos=dz/r
   out[st:st+len(q)]=np.sum(weights[None,:]*cos*np.exp(1j*phase)/(lam_mm*r),axis=1)
  return out
 Fexact=field(exact);Fd=field(darea);u_actual=k*a_mm*x/z_mm
 airy=np.ones_like(u_actual);nz=u_actual!=0;airy[nz]=2*j1(u_actual[nz])/u_actual[nz]
 def fit_stats(F):
  prof=np.abs(F);ref=np.abs(airy);# on-axis normalized amplitude
  norm=prof.max();aa=prof/norm;err=np.max(np.abs(aa-ref));rms=np.sqrt(np.mean((aa-ref)**2));return {'max_abs_amplitude_error_vs_Airy':float(err),'rms_amplitude_error_vs_Airy':float(rms),'onaxis_to_Airy_normalized':float(aa[len(aa)//2])}
 rows.append({'grid':[nr,nphi],'node_count':n,'delaunay_area_sum_mm2':float(darea.sum()),'analytic_disk_area_mm2':float(np.pi*a_mm*a_mm),'delaunay_area_relative_error':float(darea.sum()/(np.pi*a_mm*a_mm)-1),'field_using_exact_equal_disk_cell_areas':fit_stats(Fexact),'field_using_Delaunay_lumped_surface_areas':fit_stats(Fd)})
result={'control':'uniform coherent field on a planar circular pupil; direct Rayleigh-Sommerfeld sum compared to Airy Fraunhofer amplitude; tests propagation kernel and area quadrature only','wavelength_mm':lam_mm,'aperture_radius_mm':a_mm,'propagation_distance_mm':z_mm,'fresnel_number_a2_over_lamz':a_mm*a_mm/(lam_mm*z_mm),'profile_u_range':[-8,8],'results':rows}
(OUT/'rs_airy_disk_control.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
