"""Chief-ray return-path and first pickoff ghost, geometrical only."""
import json, hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
OUT=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/return_geometry_01'
OUT.mkdir(parents=True,exist_ok=False)
def unit(v): return v/np.linalg.norm(v)
def index(w):
 u=(w/1000)**2
 return np.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
def hit(p,d,plane):
 o=np.array(plane['origin_mm']); n=np.array(plane['R'])[:,2]; t=np.dot(o-p,n)/np.dot(d,n)
 if t < -1e-8: raise ValueError(f'backward ray {t}')
 return p+t*d,t
def refract(d,normal,n1,n2):
 normal=unit(normal)*np.sign(np.dot(d,normal)); ci=np.dot(d,normal); tangent=n1/n2*(d-ci*normal); ct=np.sqrt(1-np.dot(tangent,tangent)); dt=unit(tangent+ct*normal)
 rs=(n1*ci-n2*ct)/(n1*ci+n2*ct); rp=(n2*ci-n1*ct)/(n2*ci+n1*ct)
 return dt,float(rs*rs),float(rp*rp)
def reflect(d,n):
 n=unit(n);return unit(d-2*np.dot(d,n)*n)
def trace(w,meta,origin_override=None):
 n=index(w); planes=meta['planes']; R=np.array(planes['15']['R']); B=R@np.diag([-1,1,-1]); assert np.allclose(np.linalg.det(B),1)
 carrier=np.array(meta['carrier']); d=B@np.r_[carrier/n,-np.sqrt(1-np.sum((carrier/n)**2))];d=unit(d)
 p=np.array(planes['15']['origin_mm']) if origin_override is None else origin_override
 upper,glen=hit(p,d,planes['13']); n13=np.array(planes['13']['R'])[:,2]; d_air,rs13,rp13=refract(d,n13,n,1)
 front,airlen=hit(upper,d_air,planes['10']); n10=np.array(planes['10']['R'])[:,2]
 d_main=reflect(d_air,n10); d_in,rs10,rp10=refract(d_air,n10,1,n)
 back,plate_len=hit(front,d_in,planes['8']); n8=np.array(planes['8']['R'])[:,2]
 _,rs8,rp8=refract(d_in,n8,n,1); d_internal=reflect(d_in,n8)
 ghost_out,ret_len=hit(back,d_internal,planes['10']); d_ghost,rsout,rpout=refract(d_internal,n10,n,1)
 return dict(n=n,B=B,start=p,d_glass=d,upper=upper,air_direction=d_air,front=front,main_direction=d_main,back=back,ghost_exit=ghost_out,ghost_direction=d_ghost,
             lengths_mm=[glen,airlen,plate_len,ret_len], reflectance={'rf_upper_s':rs13,'rf_upper_p':rp13,'pickoff_front_s':rs10,'pickoff_front_p':rp10,'pickoff_back_s':rs8,'pickoff_back_p':rp8,'ghost_exit_s':rsout,'ghost_exit_p':rpout})
def dump(x):
 if isinstance(x,np.ndarray):return x.tolist()
 if isinstance(x,np.generic):return x.item()
 raise TypeError(type(x).__name__)
meta400=json.loads((DATA/'field_400.000000.json').read_text(encoding='utf8')); t=trace(400,meta400)
# Common fixed P0 plane 100 mm from 400-nm chief main reflection.
axis=t['main_direction']; xaxis=unit(np.cross(np.array([0.,0.,1.]),axis)); yaxis=np.cross(axis,xaxis); center=t['front']+100*axis
assert np.linalg.det(np.column_stack((xaxis,yaxis,axis)))>0.999999999
fixed={'origin_mm':center.tolist(),'x_global':xaxis.tolist(),'y_global':yaxis.tolist(),'z_global':axis.tolist(),'basis_det':float(np.linalg.det(np.column_stack((xaxis,yaxis,axis))))}
def plane_hit(p,d):
 q=np.dot(center-p,axis)/np.dot(d,axis)
 if q<0:raise ValueError('P0 behind ray')
 p=p+q*d;return np.array([np.dot(p-center,xaxis),np.dot(p-center,yaxis)]),q
rows=[]
for f in sorted(DATA.glob('field_*.json')):
 meta=json.loads(f.read_text(encoding='utf8'));w=float(meta['wavelength_nm']);r=trace(w,meta); pos,l=plane_hit(r['front'],r['main_direction']); ghost,lg=plane_hit(r['ghost_exit'],r['ghost_direction']); ang=np.arccos(np.clip(np.dot(r['main_direction'],r['ghost_direction']),-1,1))*180/np.pi
 R=r['reflectance']; main=[(1-R['rf_upper_s'])*R['pickoff_front_s'],(1-R['rf_upper_p'])*R['pickoff_front_p']]
 # The plane of incidence is coplanar here for the chief ray: s/p preserved.
 ghostp=[(1-R['rf_upper_s'])*(1-R['pickoff_front_s'])*R['pickoff_back_s']*(1-R['ghost_exit_s']),(1-R['rf_upper_p'])*(1-R['pickoff_front_p'])*R['pickoff_back_p']*(1-R['ghost_exit_p'])]
 rows.append({'wavelength_nm':w,'front_point_global_mm':r['front'],'main_direction_global':r['main_direction'],'ghost_direction_global':r['ghost_direction'],'p0_main_xy_mm':pos,'p0_ghost_xy_mm':ghost,'p0_ghost_separation_mm':float(np.linalg.norm(ghost-pos)),'separation_angle_deg':float(ang),'path_lengths_mm_rf_glass_air_pickoff_in_out':r['lengths_mm'],'relative_main_power_s_p':main,'relative_ghost_power_s_p':ghostp,'reflectance':R})
report={'scope':'Geometric central chief only, 93 saved wavelengths. Nominal lossless C79-80; Fresnel ray power; not propagated field, full ensemble, beam diameter, polarization-mixing integral, or complete ghosts.', 'p0_frame':fixed,'rows':rows,'ghost_note':'One reflection at surface 8 followed by transmission out surface 10; no coherent recombination or spatial rejection assumed. Higher orders and RF upper face feedback excluded.', 'rf_lower_interface':'Not applied again. Incoming return is assumed already on glass side per old paths contract.', 'accuracy_warning':'No POP convergence is attempted; RF return central transverse direction uses stored incident carrier as geometric proxy and does not prove sample-return actual angular centroid.'}
(OUT/'geometry.json').write_text(json.dumps(report,indent=2,default=dump),encoding='utf8')
for w in (200.,400.,600.):
 row=next(r for r in rows if r['wavelength_nm']==w); print(json.dumps(row,default=dump))
print('P0',json.dumps(fixed))
