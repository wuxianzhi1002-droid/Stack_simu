import sys,json,csv,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import run_m1_native_v1 as K
ROOT=K.ROOT;BASE=K.BASE
b,fi,ctx=K.load();P,Dp,mat,F,ints,faces,cam,D=ctx;OUT=HERE
names=['Input plane','Echelle','Prism entrance','Prism exit','OAP','Fixed CCD'];fibers=np.arange(1,6);acc=float(b['source_power']['entrance_acceptance_factor_estimate']);S0=float(b['source_power']['S0_per_full_fiber_W_per_nm'])
# Local basis vectors and fixed aperture rules for the surface hits.
H=np.asarray(F['H']);gbasis=H@np.asarray(F['R']);geom=[]
geom.append((np.zeros(3),np.array([1.,0.,0.]),np.array([0.,1.,0.]),'rect',float('inf'),float('inf')));geom.append((np.zeros(3),gbasis[:,0],gbasis[:,1],'rect',25.,20.))
for h,c,ent in faces:
 u,v,_,_=K.CM.upstream.face_frame(K.unit(h),F['main'],F['H']);geom.append((np.asarray(c),u,v,'rect',25.,20.))
geom.append((np.asarray(cam['vertex_design_mm']),K.unit(cam['ex']),K.unit(cam['ey']),'offsetrad',float(cam['offset_mm']),float(cam['clear_radius_mm'])))
geom.append((np.asarray(D['center_design_mm']),K.unit(D['main_axis_design']),K.unit(D['cross_axis_design']),'rect',float(D['pixels'][0])*float(D['pixel_um'])/2000,float(D['pixels'][1])*float(D['pixel_um'])/2000))

def local_coords(pos,k):
 if k==0: return pos[...,:2]
 c,u,v,*_=geom[k];d=pos-c;return np.stack([d@u,d@v],axis=-1)
def margin_values(xy,k):
 _,_,_,typ,a,d=geom[k]
 if typ=='rect': return np.stack([a-np.abs(xy[...,0]),d-np.abs(xy[...,1])],axis=-1)
 return d-np.sqrt((xy[...,0]-a)**2+xy[...,1]**2)

power_rows=[];bounds_rows=[];ccd_rows=[];foot_cache={};stage_totals=[];early_details=[];ret_details=[]
for m in range(44,132):
 fp=OUT/'raw'/f'M1_m{m:03d}_formal_v1.npz';vp=OUT/'raw'/f'M1_m{m:03d}_virtual_v1.npz';a=np.load(fp);vraw=np.load(vp)
 assert np.array_equal(a['wavelength_nm'],vraw['wavelength_nm']) and a['fiber'].shape==(7680,)
 pos=a['position'];dire=a['direction'];w=a['weight'];wf=vraw['weight'];wl=a['wavelength_nm'];fid=a['fiber'];
 for k,nm in enumerate(names):
  for mode,z,ww in [('formal',pos,w),('virtual',vraw['position'],wf)]:
   p=ww[:,:,k-1] if k>0 else np.ones(ww.shape[:2]);live=p>0;xy=local_coords(z[:,:,k],k);inc=live & np.isfinite(xy).all(axis=-1)
   for f in fibers:
    ix=inc & (fid[None,:]==f); q=xy[ix]
    if not len(q): continue
    mar=margin_values(q,k)
    if k==4:
     rad=np.sqrt((q[:,0]-float(cam['offset_mm']))**2+q[:,1]**2); low=rad.min();high=rad.max();xlo=q.min(0);xhi=q.max(0);ylo=None;yhi=None;req=np.array([2*high,2*high]);marg=np.array([float(cam['clear_radius_mm'])-high])
    else:
     xlo=q.min(0);xhi=q.max(0);req=2*np.maximum(np.abs(xlo),np.abs(xhi));marg=np.min(mar,axis=0)
    bounds_rows.append({'order':m,'fiber_id':int(f),'surface_index':k,'surface':nm,'mode':mode,'samples':len(q),'u_min_mm':xlo[0],'u_max_mm':xhi[0],'v_min_mm':xlo[1],'v_max_mm':xhi[1],'required_u_mm_fixed_center':req[0],'required_v_mm_fixed_center':req[1],'margin_u_or_radial_mm':marg[0],'margin_v_mm':(marg[1] if len(marg)>1 else np.nan),'clear_u_or_dia_mm':(2*float(geom[k][4]) if geom[k][3]=='rect' else 2*geom[k][5]),'clear_v_mm':(2*float(geom[k][5]) if geom[k][3]=='rect' else np.nan)})
  # Stage weights (source denominator preserved), 5*1536 rays per node.
  for li,lam in enumerate(wl):
   for f in fibers:
    sel=fid==f;arr=w[li,sel,:];before=np.r_[1.0,arr[:,:-1].sum(axis=0)];after=arr.sum(axis=0)
    for k,nm in enumerate(names):
     inc=float(before[k]);out=float(after[k]);loss=max(0.,inc-out);power_rows.append({'order':m,'lambda_index':li,'lambda_nm':float(lam),'fiber_id':int(f),'surface_index':k,'surface':nm,'incident_weight_fraction':inc,'transmitted_weight_fraction':out,'lost_weight_fraction':loss,'transmitted_full_NA_fraction_est':out*acc,'transmitted_W_per_nm_est':S0*acc*out,'incident_rays':int(np.sum(sel & (w[li,:,k-1]>0))) if k else int(sel.sum()),'outgoing_positive_rays':int(np.sum(sel & (w[li,:,k]>0)))})
    ins=bool(np.any(sel & (w[li,:,-1]>0) & a['ccd_inside'][li])); ccd_rows.append({'order':m,'lambda_index':li,'lambda_nm':float(lam),'fiber_id':int(f),'weight_at_ccd':float(w[li,sel,-1].sum()),'inside_positive_weight':float((w[li,sel,-1]*a['ccd_inside'][li,sel]).sum()),'inside_positive_rays':int(np.sum(sel&w[li,:,-1].astype(bool)&a['ccd_inside'][li])),'any_hit':ins,'ccd_u_min_mm':float(a['ccd_uv'][li,sel,0].min()),'ccd_u_max_mm':float(a['ccd_uv'][li,sel,0].max()),'ccd_v_min_mm':float(a['ccd_uv'][li,sel,1].min()),'ccd_v_max_mm':float(a['ccd_uv'][li,sel,1].max())})
   # Early finite CCD intersection on actual pre-CCD path
   center=np.asarray(D['center_design_mm']);dn=K.unit(D['normal_design']);um=K.unit(D['main_axis_design']);uv=K.unit(D['cross_axis_design']);nx,ny=D['pixels'];pitch=float(D['pixel_um'])/1000.;early=np.zeros(len(fid),bool)
   for k in range(1,5):
    p0=pos[li,:,k-1];p1=pos[li,:,k];d0=dire[li,:,k-1];den=d0@dn;t=np.divide((center-p0)@dn,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-12);ts=np.sum((p1-p0)*d0,axis=1);hit=p0+t[:,None]*d0;u=(hit-center)@um;vv=(hit-center)@uv;early|=(w[li,:,k-1]>0)&(t>1e-8)&(ts>1e-8)&(t<ts-1e-8)&(abs(u)<=nx*pitch/2)&(abs(vv)<=ny*pitch/2)
   # Straight OAP return ray intersects either CaF2 plane before its CCD intercept.
   p0=pos[li,:,-2];d0=dire[li,:,-2];dd=d0@dn;tccd=np.divide((center-p0)@dn,dd,out=np.full(len(dd),np.inf),where=np.abs(dd)>1e-12);ret=np.zeros(len(fid),bool)
   for h,c,ent in faces:
    hh=K.unit(h);u,v,_,_=K.CM.upstream.face_frame(hh,F['main'],F['H']);den=d0@hh;t=np.divide((np.asarray(c)-p0)@hh,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-12);hit=p0+t[:,None]*d0;ret|=(w[li,:,-2]>0)&(t>1e-8)&(t<tccd-1e-8)&(np.abs((hit-c)@u)<=25)&(np.abs((hit-c)@v)<=20)
   for f in fibers:
    sel=fid==f;early_details.append({'order':m,'lambda_index':li,'lambda_nm':float(lam),'fiber_id':int(f),'early_ccd_rays':int(np.sum(early&sel)),'early_ccd_weight':float(np.sum(early[sel]*w[li,sel,4]))});ret_details.append({'order':m,'lambda_index':li,'lambda_nm':float(lam),'fiber_id':int(f),'return_prism_rays':int(np.sum(ret&sel)),'return_prism_weight_at_oap':float(np.sum(ret[sel]*w[li,sel,4]))})

# Aggregate footprint size requirements by component and mode from ray-level extrema.
with open(OUT/'results_per_surface_power.csv','w',newline='',encoding='utf-8-sig') as f:
 wr=csv.DictWriter(f,fieldnames=power_rows[0].keys());wr.writeheader();wr.writerows(power_rows)
with open(OUT/'results_per_surface_footprints.csv','w',newline='',encoding='utf-8-sig') as f:
 wr=csv.DictWriter(f,fieldnames=bounds_rows[0].keys());wr.writeheader();wr.writerows(bounds_rows)
with open(OUT/'results_ccd_per_order_fiber.csv','w',newline='',encoding='utf-8-sig') as f:
 wr=csv.DictWriter(f,fieldnames=ccd_rows[0].keys());wr.writeheader();wr.writerows(ccd_rows)
with open(OUT/'results_ccd_obstruction_per_order.csv','w',newline='',encoding='utf-8-sig') as f:
 wr=csv.DictWriter(f,fieldnames=early_details[0].keys());wr.writeheader();wr.writerows(early_details)
with open(OUT/'results_return_prism_per_order.csv','w',newline='',encoding='utf-8-sig') as f:
 wr=csv.DictWriter(f,fieldnames=ret_details[0].keys());wr.writeheader();wr.writerows(ret_details)
# Worst coarse track and size per face/mode, compare M0.1 rays on same discrete source indices.
summary=[]
for k,nm in enumerate(names):
 for mode in ['formal','virtual']:
  rr=[r for r in bounds_rows if r['surface_index']==k and r['mode']==mode]
  if not rr:continue
  worst=max(rr,key=lambda r:max(r['required_u_mm'],r['required_v_mm']))
  summary.append({'surface_index':k,'surface':nm,'mode':mode,'max_required_u_mm':max(r['required_u_mm_fixed_center'] for r in rr),'max_required_v_mm':max(r['required_v_mm_fixed_center'] for r in rr),'min_margin_u_or_radial_mm':min(r['margin_u_or_radial_mm'] for r in rr),'min_margin_v_mm':min(r['margin_v_mm'] for r in rr if np.isfinite(r['margin_v_mm'])) if any(np.isfinite(r['margin_v_mm']) for r in rr) else np.nan,'worst_order':worst['order'],'worst_fiber':worst['fiber_id'],'current_clear_u_or_dia_mm':worst['clear_u_or_dia_mm'],'current_clear_v_mm':worst['clear_v_mm']})
with open(OUT/'results_size_summary.csv','w',newline='',encoding='utf-8-sig') as f:
 wr=csv.DictWriter(f,fieldnames=summary[0].keys());wr.writeheader();wr.writerows(summary)
# CCD sparse geometry plots, do not shift or re-normalize fibers.
cols=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00'];
fig,axs=plt.subplots(2,2,figsize=(14,14));
for fidx in fibers:
 pts=[]
 for m in range(44,132):
  a=np.load(OUT/'raw'/f'M1_m{m:03d}_formal_v1.npz');sel=(a['fiber']==fidx)&(a['weight'][:,:,-1].max(axis=0)>0)
  # use every 10th source-index ray, all 17 wavelength nodes
  ids=np.flatnonzero(sel)[::10]
  if len(ids): pts.append(a['ccd_uv'][:,ids,:].reshape(-1,2))
 if pts:
  q=np.concatenate(pts);axs[0,0].scatter(q[:,0],q[:,1],s=.25,alpha=.30,color=cols[fidx-1],label=f'Fiber {fidx}')
axs[0,0].set_title('All orders: sparse CCD hits, M=1 (discrete anchors)');axs[0,0].set_xlabel('CCD u (mm)');axs[0,0].set_ylabel('CCD v (mm)');axs[0,0].set_xlim(-12.096,12.096);axs[0,0].set_ylim(-24.192,24.192);axs[0,0].legend(markerscale=8);axs[0,0].grid(alpha=.2)
# Three wavelength neighborhood panels use nearest saved ray-node, preserve real positions.
anchors=[('UV ~220 nm',220),('Mid ~400 nm',400),('Long ~580 nm',580)]
for ax,(title,target) in zip([axs[0,1],axs[1,0]],anchors[:2]):
 candidates=[]
 for m in range(44,132):
  a=np.load(OUT/'raw'/f'M1_m{m:03d}_formal_v1.npz');ii=int(np.argmin(abs(a['wavelength_nm']-target)));candidates.append((abs(a['wavelength_nm'][ii]-target),m,ii,a))
 _,m,ii,a=min(candidates,key=lambda x:x[0]);
 for fidx in fibers:
  sel=(a['fiber']==fidx)&(a['weight'][ii,:,-1]>0);q=a['ccd_uv'][ii,sel];ax.scatter(q[:,0],q[:,1],s=5,alpha=.5,color=cols[fidx-1],label=f'F{fidx}')
 ax.set_title(f'{title}: m={m}, lambda={a["wavelength_nm"][ii]:.3f} nm');ax.set_xlim(-12.096,12.096);ax.set_ylim(-24.192,24.192);ax.set_xlabel('u (mm)');ax.set_ylabel('v (mm)');ax.grid(alpha=.2)
# 580 nm panel
ax=axs[1,1];target=580;candidates=[]
for m in range(44,132):
 a=np.load(OUT/'raw'/f'M1_m{m:03d}_formal_v1.npz');ii=int(np.argmin(abs(a['wavelength_nm']-target)));candidates.append((abs(a['wavelength_nm'][ii]-target),m,ii,a))
_,m,ii,a=min(candidates,key=lambda x:x[0])
for fidx in fibers:
 sel=(a['fiber']==fidx)&(a['weight'][ii,:,-1]>0);q=a['ccd_uv'][ii,sel];ax.scatter(q[:,0],q[:,1],s=5,alpha=.5,color=cols[fidx-1],label=f'F{fidx}')
ax.set_title(f'Long ~580 nm: m={m}, lambda={a["wavelength_nm"][ii]:.3f} nm');ax.set_xlim(-12.096,12.096);ax.set_ylim(-24.192,24.192);ax.set_xlabel('u (mm)');ax.set_ylabel('v (mm)');ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(OUT/'figures'/'M1_sparse_CCD_hits_v1.png',dpi=180);plt.close(fig)
print(json.dumps({'rows_power':len(power_rows),'rows_bounds':len(bounds_rows),'rows_ccd':len(ccd_rows),'size_summary':summary,'early_ccd_rays':sum(x['early_ccd_rays'] for x in early_details),'return_prism_rays':sum(x['return_prism_rays'] for x in ret_details),'ccd_hit_fiber_order_rows':sum(x['any_hit'] for x in ccd_rows)},default=lambda x:float(x) if isinstance(x,np.generic) else x,indent=2))