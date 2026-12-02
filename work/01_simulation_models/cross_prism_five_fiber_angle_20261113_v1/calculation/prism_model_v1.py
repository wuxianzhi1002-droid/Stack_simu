from pathlib import Path
import json,csv,hashlib,math
import numpy as np
from scipy.optimize import brentq
ROOT=Path(__file__).resolve().parents[4];TASK=Path(__file__).resolve().parent.parent;OUT=TASK/'results'
BASE=ROOT/'work/01_simulation_models/optiland_five_fiber_entrance40_200mm_20261112_v1';B=json.loads((BASE/'dispatch/candidate_entrance75_v1.json').read_text());NATIVE=json.loads((BASE/'executor/models/optiland_entrance75_model_v1.json').read_text())['entrance'];PAPER=ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1';P=json.loads((PAPER/'results_v3/system_parameters_v3.json').read_text());MAT=json.loads((PAPER/'material_caf2_2014.json').read_text())
with (PAPER/'results_v3/order_intervals_v3.csv').open(encoding='utf-8-sig') as f: INTERVALS=[{k:float(v) if k!='order' else int(v) for k,v in r.items()} for r in csv.DictReader(f)]
def unit(x):
 a=np.asarray(x,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def n(w):
 a=np.asarray(w,float)/1000;u=a*a;return np.sqrt(1+sum(A*u/(u-C) for A,C in zip(MAT['A'],MAT['B_um2'])))
def dn(w):return (n(np.asarray(w)+.001)-n(np.asarray(w)-.001))/.002
def rot(v,axis,ang):
 v=np.asarray(v,float);axis=np.asarray(axis,float);c=np.cos(ang);s=np.sin(ang);return v*c+np.cross(axis,v)*s+np.sum(v*axis,axis=-1,keepdims=True)*axis*(1-c)
SG=unit(P['reference_grating_out']);GN=unit(P['grating_normal']);GT=unit(P['grating_periodicity']);GG=unit(np.cross(GN,GT));SP=1/B['unchanged_downstream']['spectral_system']['line_density_per_mm'];faces=B['unchanged_downstream']['spectral_system']['prism_pose'];AX=unit(np.cross(faces[0]['normal_design'],faces[1]['normal_design']));assert abs(AX@SG)<1e-10

def refract(k,h,ni,no):
 ni=np.asarray(ni);no=np.asarray(no);c=np.sum(k*h,axis=-1);t=(k-c[...,None]*h)*(ni/no)[...,None] if ni.ndim or no.ndim else (k-c[...,None]*h)*(ni/no);q=1-np.sum(t*t,axis=-1);ok=(q>=0)&(c>0)&np.isfinite(c);out=t+np.sqrt(np.maximum(q,0))[...,None]*h;out=np.where(ok[...,None],out,np.nan);return out,ok,q

def prescription(apices):
 chief=SG.copy();stages=[]
 for A in apices:
  aa=np.deg2rad(A);arg=float(n(400)*np.sin(aa/2))
  if arg>=1:raise ValueError('400nm minimum-deviation incidence undefined')
  inc=np.arcsin(arg);h1=rot(chief,AX,-inc);h2=rot(h1,AX,aa);k,ok,_=refract(chief,h1,1,float(n(400)));chief,ok,_=refract(k,h2,float(n(400)),1);assert ok;stages.append((h1,h2))
 return stages,chief

def stack(k,w,apices):
 st,chief=prescription(apices);o=np.array(k,copy=True);ok=np.ones(o.shape[:-1],bool);minq=np.inf
 for h1,h2 in st:
  o,v,q=refract(o,h1,1,n(w));ok&=v
  o,v,q=refract(o,h2,n(w),1);ok&=v
  if np.isfinite(q).any():minq=min(minq,float(np.nanmin(q)))
 return o,ok,chief,minq

def grating(kin,m,w):
 t=np.sum(kin*GT,axis=-1)+np.asarray(m)*np.asarray(w)*1e-6/SP;g=np.sum(kin*GG,axis=-1);q=1-t*t-g*g;ok=q>=0;o=t[...,None]*GT+g[...,None]*GG+np.sqrt(np.maximum(q,0))[...,None]*GN;return np.where(ok[...,None],o,np.nan),ok

def rays(edge_core=8,edge_pupil=8):
 core=np.vstack(([0,0],[[.1*np.cos(2*np.pi*j/edge_core),.1*np.sin(2*np.pi*j/edge_core)] for j in range(edge_core)]));pup=np.vstack(([25,0],[[25+12.5*np.cos(2*np.pi*j/edge_pupil),12.5*np.sin(2*np.pi*j/edge_pupil)] for j in range(edge_pupil)]));en=NATIVE;M=np.array(en['parent_axes_design_columns']).T;V=np.array(en['vertex_design_mm']);S=np.array(en['source_center_design_mm']);ex=np.array(en['source_ex_design']);ey=np.array(en['source_ey_design']);th=np.deg2rad(-15);R=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]);arr=[]
 for center in [-1.6,-.8,0,.8,1.6]:
  uv=(core+[center,0])@R.T;src=S+uv[:,0,None]*ex+uv[:,1,None]*ey;q=np.column_stack((pup,np.sum(pup*pup,axis=-1)/300));hit=V+q@M.T;ki=unit(hit[None,:,:]-src[:,None,:]);normal=unit(np.column_stack((-pup[:,0]/150,-pup[:,1]/150,np.ones(len(pup)))))@M.T;ko=ki-2*np.sum(ki*normal,axis=-1)[...,None]*normal;arr.append(ko)
 return np.array(arr)

def image(k,chief,f=450):
 u=AX;v=unit(np.cross(chief,u));z=k@chief;return np.stack((f*(k@u)/z,f*(k@v)/z),axis=-1),z>0

def scalar(A,w):
 a=np.deg2rad(A);inc=np.arcsin(n(400)*np.sin(a/2));r=np.arcsin(np.sin(inc)/n(w));arg=n(w)*np.sin(a-r);good=abs(arg)<=1;dev=inc+np.arcsin(np.clip(arg,-1,1))-a;return np.where(good,dev,np.nan)

def run_preflight():
 wl=np.array([200.,400.,600.]);width=.2*450/75;pitch=.8*np.sin(np.deg2rad(15))*450/75;bundle=4*pitch+width;records=[]
 for w in wl:
  nn=float(n(w));dnn=float(dn(w));fsr=w*w/P['K_nm'];dreq=width/(450*abs(dnn)*fsr);greq=bundle/(450*abs(dnn)*fsr)
  # These inversions assume each wavelength itself is at minimum deviation: sizing estimates, not one common physical pose.
  Aone=2*np.arcsin(dreq/np.sqrt(4+dreq*dreq*nn*nn));Afive=2*np.arcsin(greq/np.sqrt(4+greq*greq*nn*nn))
  records.append({'lambda_nm':w,'n':nn,'dn_per_nm':dnn,'approx_FSR_nm':fsr,'single_core_minimum_deviation_required_G_rad_per_index':dreq,'five_group_required_G_rad_per_index':greq,'single_core_formal_apex_deg':float(np.rad2deg(Aone)),'five_group_formal_apex_deg':float(np.rad2deg(Afive)),'scope':'Paraxial fixed cross-axis five-fiber group budget only; does not evaluate trace tilts/interleaving or physical common broadband pose.'})
 maxa=brentq(lambda A:float(n(200)*np.sin(np.deg2rad(A)-np.arcsin(float(n(400)*np.sin(np.deg2rad(A)/2)))/float(n(200)))))-1,70,85)
 # Exact central ray Snell at a fixed 400nm minimum-deviation pose.
 table=[]
 for A in [40,55,60,65,70,75,78,80]:
  dev=scalar(A,np.array([200,400,600.]));d600=float((scalar(A,600.001)-scalar(A,599.999))/.002);gap=450*abs(float(scalar(A,600)-scalar(A,600-600**2/P['K_nm'])));span=450*np.tan(abs(float(dev[0]-dev[-1])))
  table.append({'apex_deg':A,'fixed400_incidence_deg':float(np.rad2deg(np.arcsin(float(n(400)*np.sin(np.deg2rad(A)/2))))),'chief200_600_angular_spread_deg':float(np.rad2deg(abs(dev[0]-dev[-1]))),'600nm_adjacent_order_chief_spacing_mm':gap,'600nm_fixed_pose_dispersion_rad_per_nm':d600,'rough_total_color_span_mm':span})
 out={'paraxial_full_core_image_mm':width,'paraxial_fiber_cross_pitch_mm':pitch,'paraxial_five_fiber_group_mm':bundle,'paraxial_fixed_cross_group_87_pitch_height_mm':87*bundle,'fixed400_min_deviation_chief200_TIR_threshold_apex_deg':maxa,'absolute_200nm_single_prism_transmission_apex_supremum_deg':float(np.rad2deg(2*np.arcsin(1/n(200)))),'paraxial_rows':records,'single_prism_scalar_table':table}
 (OUT/'paraxial_preflight_v1.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out,indent=2))
if __name__=='__main__':run_preflight()
