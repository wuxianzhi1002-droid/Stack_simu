"""Chen2013 boundary-model replication and independent 3D initial optical design.
No lens prescription, no native COMSOL/Zemax solve; units mm, nm, radians.
CaF2 indices are relative to N2 at 20 C, from Corning 2014 manufacturer datasheet.
Gas n0=1 is the boundary-model approximation; sensitivity is run separately.
"""
from pathlib import Path
import json, math, csv, hashlib, platform, sys
import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results_v3'
OUT.mkdir(exist_ok=True)
RAD=np.pi/180
PARAM=dict(band_nm=[200.,600.],line_density_per_mm=54.49,blaze_deg=46.,gamma_deg=7.5,f_col_mm=300.,f_cam_mm=300.,beam_diameter_mm=25.,slit_width_um=30.,slit_height_um=50.,pixel_um=13.5,detector_pixels=[2048,2048],prism_material='CaF2, Corning Code9575 (2014), relative N2 20C',prism_apex_deg=55.,prism_reference_nm=400.,ambient_index_approx=1.,resolution_target_nm=.04,slit_rotation_deg=-15.,prism_entry_distance_mm=80.,prism_internal_reference_path_mm=45.,prism_clear_face_mm=[50.,40.])
MATERIAL=json.loads((ROOT/'material_caf2_2014.json').read_text(encoding='utf-8'))
CA_A=np.array(MATERIAL['A'])
CA_B=np.array(MATERIAL['B_um2'])
# Source: Corning CaF2 Code9575 datasheet, July2014, page3; actual PDF visually checked.
def caf2(l):
 x=(np.asarray(l,dtype=float)/1000)**2
 return np.sqrt(1+np.sum(CA_A*x[...,None]/(x[...,None]-CA_B),axis=-1))
def unit(x):
 x=np.asarray(x,dtype=float);return x/np.linalg.norm(x,axis=-1,keepdims=True)
def dot(x,y):return np.sum(np.asarray(x)*y,axis=-1)
def snell(s,h,n1,n2):
 s=np.asarray(s);a=dot(s,h)
 if np.any(a<=0):raise ValueError('Wrong-facing interface')
 ratio=np.asarray(n1)/np.asarray(n2)
 t=(s-a[...,None]*h)*ratio[...,None] if ratio.ndim else (s-a[...,None]*h)*ratio
 q=1-dot(t,t)
 if np.min(q)<0:raise ValueError('Total internal reflection')
 return unit(t+np.sqrt(q)[...,None]*h)
def setup(params=PARAM):
 a=params['blaze_deg']*RAD;g=params['gamma_deg']*RAD;A=params['prism_apex_deg']*RAD
 si=np.array([-np.sin(a)*np.cos(g),np.sin(g),-np.cos(a)*np.cos(g)])
 sg=np.array([np.sin(a)*np.cos(g),np.sin(g),np.cos(a)*np.cos(g)])
 main=np.array([np.cos(a),0,-np.sin(a)]);cross=unit(np.cross(sg,main))
 i=np.arcsin(caf2(params['prism_reference_nm'])*np.sin(A/2))
 h1=np.cos(i)*sg+np.sin(i)*cross;h2=np.cos(i-A)*sg+np.sin(i-A)*cross
 def ppass(l,s):return snell(snell(s,h1,1.,caf2(l)),h2,caf2(l),1.)
 s200=ppass(200.,sg);s600=ppass(600.,sg);cam=unit(s200+s600);cx=unit(np.cross(cam,main))
 ai=unit(np.array([-np.cos(a),0,np.sin(a)]));ci=unit(np.cross(si,ai))
 return dict(si=si,sg=sg,main=main,cross=cross,i=i,h1=h1,h2=h2,cam=cam,cx=cx,ai=ai,ci=ci,ppass=ppass)
def grating(l,m,si,params=PARAM,n0=1.):
 si=np.asarray(si);sx=si[...,0]+np.asarray(m)*np.asarray(l)*1e-6/(params['line_density_per_mm']**-1*n0);sy=np.broadcast_to(si[...,1],np.shape(sx))
 q=1-sx*sx-sy*sy
 if np.any(q<0):raise ValueError('Evanescent order')
 return np.stack([sx,sy,np.sqrt(q)],axis=-1)
def trace(l,m,params=PARAM,sys=None,du_mm=0.,dv_mm=0.,n0=None):
 if sys is None:sys=setup(params)
 if n0 is None:n0=params['ambient_index_approx']
 theta=params.get('slit_rotation_deg',0.)*RAD
 u=du_mm*np.cos(theta)-dv_mm*np.sin(theta);v=du_mm*np.sin(theta)+dv_mm*np.cos(theta)
 si=unit(sys['si']+u/params['f_col_mm']*sys['ai']+v/params['f_col_mm']*sys['ci'])
 so=sys['ppass'](l,grating(l,m,si,params,n0))
 den=dot(so,sys['cam']);x=params['f_cam_mm']*dot(so,sys['cx'])/den;y=params['f_cam_mm']*dot(so,sys['main'])/den
 return np.asarray(x),np.asarray(y)
def K(params=PARAM,n0=None):
 if n0 is None:n0=params['ambient_index_approx']
 return 2e6/params['line_density_per_mm']*np.sin(params['blaze_deg']*RAD)*np.cos(params['gamma_deg']*RAD)*n0
def intervals(params=PARAM,n0=None):
 kk=K(params,n0);lo,hi=params['band_nm'];rr=[]
 for m in range(int(kk/hi)-2,int(kk/lo)+3):
  l0=max(lo,kk/(m+.5));l1=min(hi,kk/(m-.5))
  if l1>l0:rr.append((m,l0,l1))
 return rr
def footprint(params=PARAM,count=301):
 sy=setup(params);curves=[]
 for m,lo,hi in intervals(params):
  l=np.linspace(lo,hi,count);x,y=trace(l,m,params,sy);curves.append(dict(m=m,l=l,x=x,y=y))
 return sy,curves
def fieldjac(l,m,params=PARAM,sys=None,step=1e-4):
 if sys is None:sys=setup(params)
 x1,y1=trace(l,m,params,sys,du_mm=step);x0,y0=trace(l,m,params,sys,du_mm=-step)
 x3,y3=trace(l,m,params,sys,dv_mm=step);x2,y2=trace(l,m,params,sys,dv_mm=-step)
 return np.stack([np.stack([(x1-x0)/(2*step),(x3-x2)/(2*step)],axis=-1),np.stack([(y1-y0)/(2*step),(y3-y2)/(2*step)],axis=-1)],axis=-2)
def main():
 # Faithful first-order baseline, no invented compound-prism face orientations.
 b=dict(PARAM,band_nm=[200.,900.],gamma_deg=7.54,f_col_mm=322.,f_cam_mm=322.,slit_width_um=26.29,pixel_um=26.29)
 kk=K(b);d=1/b['line_density_per_mm'];f=b['f_cam_mm'];g=b['gamma_deg']*RAD;a=b['blaze_deg']*RAD
 width=f*.0009/(d*np.cos(a)*np.cos(g));rslit=2*f*np.tan(a)/(.02629)
 baseline=dict(K_nm=kk,m_min_continuous=kk/900,m_max_continuous=kk/200,W_eq10_mm=width,W_table_mm=23.18,W_relative_difference=(width/23.18-1),R_slit_eq9_15=rslit,R_paper_target=25000,slit_for_R25000_um=2*f*np.tan(a)/25000*1000,delta253p652_slit_nm=253.652/rslit,predicted_not_observed=True,compound_prism_geometry='not fully specified in article',optimized_prescription_and_Hg_measurement='not reproducible from article alone')
 sys,curves=footprint()
 # Continuous exact tiling of integer order intervals; none of the +/-K/(2m^2) gaps.
 union=sorted([(c['l'][0],c['l'][-1]) for c in curves]);coverage_gap=max([union[i+1][0]-union[i][1] for i in range(len(union)-1)]+[0])
 allx=np.concatenate([c['x'] for c in curves]);ally=np.concatenate([c['y'] for c in curves]);alll=np.concatenate([c['l'] for c in curves]);allm=np.concatenate([np.full_like(c['l'],c['m']) for c in curves])
 jac=fieldjac(alll,allm,sys=sys)
 extx=np.abs(jac[:,0,0])*.015+np.abs(jac[:,0,1])*.025
 exty=np.abs(jac[:,1,0])*.015+np.abs(jac[:,1,1])*.025
 detmm=PARAM['detector_pixels'][0]*PARAM['pixel_um']/1000
 spanx=[float(np.min(allx-extx)),float(np.max(allx+extx))];spany=[float(np.min(ally-exty)),float(np.max(ally+exty))]
 gaps=[]
 for c1,c2 in zip(curves,curves[1:]):
  lo=max(c1['y'].min(),c2['y'].min());hi=min(c1['y'].max(),c2['y'].max())
  if hi<=lo:continue
  ys=np.linspace(lo,hi,151)
  l1=np.interp(ys,c1['y'],c1['l']);l2=np.interp(ys,c2['y'],c2['l'])
  x1,_=trace(l1,c1['m'],sys=sys);x2,_=trace(l2,c2['m'],sys=sys)
  j1=fieldjac(l1,c1['m'],sys=sys);j2=fieldjac(l2,c2['m'],sys=sys)
  h1=np.abs(j1[:,0,0])*.015+np.abs(j1[:,0,1])*.025;h2=np.abs(j2[:,0,0])*.015+np.abs(j2[:,0,1])*.025
  dist=np.abs(x1-x2);gap=dist-h1-h2
  ix=np.argmin(gap);gaps.append(dict(m1=c1['m'],m2=c2['m'],min_centroid_mm=float(dist.min()),min_slit_edge_gap_mm=float(gap[ix]),at_y_mm=float(ys[ix]),lambda1_nm=float(l1[ix]),lambda2_nm=float(l2[ix])))
 gaps.sort(key=lambda q:q['min_slit_edge_gap_mm'])
 # Main-axis dispersion, not cross-spectral stretching.
 eps=.0001;_,yp=trace(alll+eps,allm,sys=sys);_,ym=trace(alll-eps,allm,sys=sys);disp=(yp-ym)/(2*eps)
 slit_projection=(np.abs(jac[:,1,0])*.030+np.abs(jac[:,1,1])*.050)
 slit_nm=slit_projection/np.abs(disp);twopix_nm=.027/np.abs(disp)
 tbl=[]
 for l in [200.,250.,300.,400.,500.,600.]:
  m=int(np.floor(K()/l+.5));x,y=trace(l,m,sys=sys);j=fieldjac(l,m,sys=sys)
  _,yp=trace(l+eps,m,sys=sys);_,ym=trace(l-eps,m,sys=sys);dsp=float((yp-ym)/(2*eps))
  tbl.append(dict(lambda_nm=l,order=m,x_mm=float(x),y_mm=float(y),disp_mm_per_nm=dsp,slit_main_um=float((abs(j[1,0])*.030+abs(j[1,1])*.050)*1000),slit_width_nm=float((abs(j[1,0])*.030+abs(j[1,1])*.050)/abs(dsp)),two_pixel_nm=.027/abs(dsp),j_source_to_image=j.tolist()))
 result=dict(parameters=PARAM,baseline=baseline,K_nm=K(),order_count=len(curves),orders=[curves[0]['m'],curves[-1]['m']],coverage_gap_nm=coverage_gap,detector_side_mm=detmm,x_slit_envelope_mm=spanx,y_slit_envelope_mm=spany,x_width_mm=spanx[1]-spanx[0],y_width_mm=spany[1]-spany[0],min_centroid_gap_mm=min(v['min_centroid_mm'] for v in gaps),worst_slit_edge_gaps=gaps[:8],slit_delta_nm_range=[float(slit_nm.min()),float(slit_nm.max())],two_pixel_nm_max=float(twopix_nm.max()),reference_prism_incidence_deg=float(sys['i']/RAD),prism_forward_normals=[sys['h1'].tolist(),sys['h2'].tolist()],collimated_incident_direction=sys['si'].tolist(),reference_grating_out=sys['sg'].tolist(),grating_normal=[0,0,1],grating_periodicity=[1,0,0],grating_grooves=[0,1,0],camera_axis=sys['cam'].tolist(),camera_main=sys['main'].tolist(),camera_cross=sys['cx'].tolist(),sample_table=tbl,validation='ideal first-order/angular model only; no real camera aberration/prescription or throughput validation')
 (OUT/'system_parameters_v3.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
 with (OUT/'order_traces_v3.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow(['order','wavelength_nm','cross_x_mm','main_y_mm'])
  for c in curves:w.writerows(zip(np.full_like(c['l'],c['m'],dtype=int),c['l'],c['x'],c['y']))
 with (OUT/'order_intervals_v3.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow(['order','lambda_min_nm','lambda_max_nm','lambda_center_nm','FSR_clipped_nm'])
  w.writerows((m,l0,l1,K()/m,l1-l0) for m,l0,l1 in intervals())
 fig,ax=plt.subplots(figsize=(8,8),constrained_layout=True)
 ax.add_patch(plt.Rectangle((-detmm/2,-detmm/2),detmm,detmm,fill=False,lw=2,color='black'))
 for c in curves:
  ax.plot(c['x'],c['y'],lw=.7,color=plt.cm.viridis((c['l'].mean()-200)/400))
  if c['m']%10==0:ax.text(c['x'][len(c['x'])//2],.2,str(c['m']),fontsize=6)
 ax.set(xlabel='Cross dispersion x (mm)',ylabel='Main dispersion y (mm)',title='200-600 nm: ideal angular-format model, not a spot diagram',xlim=(-detmm/2-1,detmm/2+1),ylim=(-detmm/2-1,detmm/2+1));ax.set_aspect('equal');ax.grid(alpha=.2)
 fig.savefig(OUT/'spectral_format_v3.png',dpi=200);plt.close(fig)
 print(json.dumps({k:v for k,v in result.items() if k not in ['sample_table','worst_slit_edge_gaps']},ensure_ascii=False,indent=2))
 print('SAMPLES',json.dumps(tbl,ensure_ascii=False))
if __name__=='__main__':main()
