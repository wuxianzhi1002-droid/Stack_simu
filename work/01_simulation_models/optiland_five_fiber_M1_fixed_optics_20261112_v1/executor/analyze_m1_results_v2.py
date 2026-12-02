import sys,csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import run_m1_native_v1 as K
ROOT=K.ROOT;b,fi,ctx=K.load();P,Dp,mat,F,ints,faces,cam,D=ctx;OUT=HERE
names=['Input plane','Echelle','Prism entrance','Prism exit','OAP','Fixed CCD']; fibers=range(1,6);acc=float(b['source_power']['entrance_acceptance_factor_estimate']);S0=float(b['source_power']['S0_per_full_fiber_W_per_nm'])
H=np.asarray(F['H']);gbasis=H@np.asarray(F['R']);geom=[(np.zeros(3),np.array([1.,0.,0.]),np.array([0.,1.,0.]),'rect',np.inf,np.inf),(np.zeros(3),gbasis[:,0],gbasis[:,1],'rect',25.,20.)]
for h,c,ent in faces:
 u,v,_,_=K.CM.upstream.face_frame(K.unit(h),F['main'],F['H']);geom.append((np.asarray(c),u,v,'rect',25.,20.))
geom.extend([(np.asarray(cam['vertex_design_mm']),K.unit(cam['ex']),K.unit(cam['ey']),'off',float(cam['offset_mm']),float(cam['clear_radius_mm'])),(np.asarray(D['center_design_mm']),K.unit(D['main_axis_design']),K.unit(D['cross_axis_design']),'rect',float(D['pixels'][0])*float(D['pixel_um'])/2000,float(D['pixels'][1])*float(D['pixel_um'])/2000)])
def local(p,k):
 c,u,v,*_=geom[k];d=p-c;return np.stack((d@u,d@v),axis=-1)
def margins(q,k):
 _,_,_,typ,a,d=geom[k]
 return (np.stack((a-np.abs(q[:,0]),d-np.abs(q[:,1])),axis=-1) if typ=='rect' else d-np.sqrt((q[:,0]-a)**2+q[:,1]**2))
def early_return(a):
 D0=ctx[-1];pos=a['position'];dire=a['direction'];w=a['weight'];fid=a['fiber'];N=len(fid); center=np.asarray(D0['center_design_mm']);dn=K.unit(D0['normal_design']);um=K.unit(D0['main_axis_design']);uv=K.unit(D0['cross_axis_design']);nx,ny=D0['pixels'];pix=float(D0['pixel_um'])/1000.;E=np.zeros((len(a['wavelength_nm']),N),bool);R=np.zeros_like(E)
 for li in range(len(a['wavelength_nm'])):
  for k in range(1,5):
   p0=pos[li,:,k-1];p1=pos[li,:,k];d0=dire[li,:,k-1];den=d0@dn;t=np.divide((center-p0)@dn,den,out=np.full(N,np.inf),where=np.abs(den)>1e-12);ts=np.sum((p1-p0)*d0,axis=1);hit=p0+t[:,None]*d0;u=(hit-center)@um;v=(hit-center)@uv;E[li]|=(w[li,:,k-1]>0)&(t>1e-8)&(ts>1e-8)&(t<ts-1e-8)&(abs(u)<=nx*pix/2)&(abs(v)<=ny*pix/2)
  p0=pos[li,:,-2];d0=dire[li,:,-2];den=d0@dn;tccd=np.divide((center-p0)@dn,den,out=np.full(N,np.inf),where=np.abs(den)>1e-12)
  for h,c,ent in faces:
   hh=K.unit(h);u,v,_,_=K.CM.upstream.face_frame(hh,F['main'],F['H']);dd=d0@hh;t=np.divide((np.asarray(c)-p0)@hh,dd,out=np.full(N,np.inf),where=np.abs(dd)>1e-12);hit=p0+t[:,None]*d0;R[li]|=(w[li,:,-2]>0)&(t>1e-8)&(t<tccd-1e-8)&(np.abs((hit-c)@u)<=25)&(np.abs((hit-c)@v)<=20)
 return E,R
power=[];ccd=[];block=[];bounds=[];guard=[];all_ccd=[]
for m in range(44,132):
 fpath=OUT/'raw'/f'M1_m{m:03d}_formal_v1.npz';vpath=OUT/'raw'/f'M1_m{m:03d}_virtual_v1.npz';a=np.load(fpath);vr=np.load(vpath);pos=a['position'];w=a['weight'];fid=a['fiber'];lam=a['wavelength_nm'];E,R=early_return(a)
 for li,x in enumerate(lam):
  for f in fibers:
   sel=fid==f;weights=w[li,sel];
   for k,nm in enumerate(names):
    incoming=1.0 if k==0 else float(weights[:,k-1].sum());out=float(weights[:,k].sum());lost=max(0.,incoming-out)
    power.append({'order':m,'lambda_index':li,'lambda_nm':float(x),'fiber_id':f,'surface_index':k,'surface':nm,'incident_weight':incoming,'transmitted_weight':out,'lost_weight':lost,'conditional_transmission':out,'full_NA_transmission_estimate':out*acc,'W_per_nm_estimate':S0*acc*out,'incident_rays':int(sel.sum()) if k==0 else int(np.sum(sel&(w[li,:,k-1]>0))),'outgoing_rays':int(np.sum(sel&(w[li,:,k]>0)))})
   uv0=a['ccd_uv'][li,sel];fw=weights[:,-1];inside=a['ccd_inside'][li,sel];
   ccd.append({'order':m,'lambda_index':li,'lambda_nm':float(x),'fiber_id':f,'conditional_CCD_weight':float(fw.sum()),'in_CCD_weight':float((fw*inside).sum()),'positive_in_CCD_rays':int(np.sum((fw>0)&inside)),'outside_active_area_rays':int(np.sum((fw>0)&~inside)),'ccd_u_min_mm':float(uv0[:,0].min()),'ccd_u_max_mm':float(uv0[:,0].max()),'ccd_v_min_mm':float(uv0[:,1].min()),'ccd_v_max_mm':float(uv0[:,1].max())})
   block.append({'order':m,'lambda_index':li,'lambda_nm':float(x),'fiber_id':f,'early_CCD_block_rays':int(np.sum(E[li,sel])),'early_CCD_block_weight_at_last_preCCD':float(np.sum(E[li,sel]*weights[:,4])),'OAP_return_prism_rays':int(np.sum(R[li,sel])),'OAP_return_prism_weight':float(np.sum(R[li,sel]*weights[:,4])),'union_block_rays':int(np.sum((E[li]|R[li])[sel]))})
 # Bounds from incoming rays at each real surface; report formal and virtual separately.
 for mode,raw,ww in [('formal',a,w),('virtual',vr,vr['weight'])]:
  for k,nm in enumerate(names):
   before=np.ones(ww.shape[:2],bool) if k==0 else ww[:,:,k-1]>0
   for f in fibers:
    mask=before&(fid[None,:]==f);q=local(raw['position'][:,:,k][mask],k);q=q[np.isfinite(q).all(axis=1)]
    if not len(q):continue
    _,_,_,typ,A,B=geom[k];xymin=q.min(0);xymax=q.max(0)
    if typ=='off': r=np.sqrt((q[:,0]-A)**2+q[:,1]**2);need_u=need_v=2*float(r.max());mar_u=34-float(r.max());mar_v=np.nan
    else:
     need_u=2*float(np.max(np.abs(q[:,0])));need_v=2*float(np.max(np.abs(q[:,1])));mar_u=A-float(np.max(np.abs(q[:,0])));mar_v=B-float(np.max(np.abs(q[:,1])))
    bounds.append({'order':m,'fiber_id':f,'surface_index':k,'surface':nm,'mode':mode,'incoming_samples':len(q),'u_min_mm':float(xymin[0]),'u_max_mm':float(xymax[0]),'v_min_mm':float(xymin[1]),'v_max_mm':float(xymax[1]),'required_width_fixed_center_mm':need_u,'required_height_fixed_center_mm':need_v,'margin_width_or_radial_mm':mar_u,'margin_height_mm':mar_v})
  # virtual CCD footprint for unvignetted size visualization: rays alive when entering detector plane.
 if m in (44,66,90,131): print('processed size/power order',m,flush=True)
# Save tables without aggregation that duplicates per-surface results.
def csvout(n,rows):
 with open(OUT/n,'w',newline='',encoding='utf-8-sig') as f:
  wr=csv.DictWriter(f,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)
csvout('results_per_surface_power_v2.csv',power);csvout('results_ccd_per_order_fiber_v2.csv',ccd);csvout('results_ccd_blocking_v2.csv',block);csvout('results_per_surface_footprints_v2.csv',bounds)
# Summarize all-size estimate, plus M0.1 old same-node comparator.
summary=[]
for k,nm in enumerate(names):
 for mode in ['formal','virtual']:
  rows=[r for r in bounds if r['surface_index']==k and r['mode']==mode]
  if not rows:continue
  key=lambda r:max(r['required_width_fixed_center_mm'],r['required_height_fixed_center_mm'])
  worst=max(rows,key=key)
  summary.append({'surface_index':k,'surface':nm,'mode':mode,'max_required_width_fixed_center_mm':max(r['required_width_fixed_center_mm'] for r in rows),'max_required_height_fixed_center_mm':max(r['required_height_fixed_center_mm'] for r in rows),'minimum_width_or_radial_margin_mm':min(r['margin_width_or_radial_mm'] for r in rows),'minimum_height_margin_mm':min([r['margin_height_mm'] for r in rows if np.isfinite(r['margin_height_mm'])],default=np.nan),'worst_order':worst['order'],'worst_fiber':worst['fiber_id'],'worst_lambda_index':max((r for r in rows if r['order']==worst['order'] and r['fiber_id']==worst['fiber_id']),key=key)['lambda_index']})
csvout('results_size_summary_v2.csv',summary)
# CCD footprints: virtual geometry with fixed detector rectangle, formal in-CCD hits separately.
colors=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00'];fig,axs=plt.subplots(2,2,figsize=(14,14))
def plot_virtual(ax,target,title):
 cand=[]
 for mm in range(44,132):
  z=np.load(OUT/'raw'/f'M1_m{mm:03d}_virtual_v1.npz');ii=int(np.argmin(abs(z['wavelength_nm']-target)));cand.append((abs(z['wavelength_nm'][ii]-target),mm,ii,z))
 _,mm,ii,z=min(cand,key=lambda x:x[0]);
 for f in fibers:
  idx=np.flatnonzero(z['fiber']==f)[::5];alive=z['weight'][ii,idx,4]>0;q=z['ccd_uv'][ii,idx][alive];ax.scatter(q[:,0],q[:,1],s=5,alpha=.45,color=colors[f-1],label=f'F{f}')
 ax.add_patch(plt.Rectangle((-12.096,-24.192),24.192,48.384,fill=False,color='black',lw=1.5));ax.set_title(f'{title}: m={mm}, {z["wavelength_nm"][ii]:.3f} nm, virtual');ax.set_xlabel('CCD u (mm)');ax.set_ylabel('CCD v (mm)');
 # extent shows beyond original CCD if any
 ax.set_xlim(-max(13.2,abs(q[:,0]).max()*1.05),max(13.2,abs(q[:,0]).max()*1.05));ax.set_ylim(-max(25.5,abs(q[:,1]).max()*1.05),max(25.5,abs(q[:,1]).max()*1.05));ax.grid(alpha=.2)
plot_virtual(axs[0,0],220,'UV near 220 nm');plot_virtual(axs[0,1],400,'Middle near 400 nm');plot_virtual(axs[1,0],580,'Long near 580 nm')
# Fixed CCD in-band hits: plot per-anchor alive mask, no fiber shifts.
ax=axs[1,1]
for mm in range(44,132):
 z=np.load(OUT/'raw'/f'M1_m{mm:03d}_formal_v1.npz')
 for li in range(17):
  for f in fibers:
   ids=np.flatnonzero(z['fiber']==f);mask=(z['weight'][li,ids,5]>0)&z['ccd_inside'][li,ids];q=z['ccd_uv'][li,ids[mask]][::8]
   if len(q):ax.scatter(q[:,0],q[:,1],s=.25,alpha=.2,color=colors[f-1])
ax.set_title('Formal hits inside fixed CCD (discrete 17-node anchors)');ax.set_xlabel('CCD u (mm)');ax.set_ylabel('CCD v (mm)');ax.set_xlim(-12.096,12.096);ax.set_ylim(-24.192,24.192);ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(OUT/'figures'/'M1_virtual_size_and_formal_CCD_v2.png',dpi=170);plt.close(fig)
print(json.dumps({'power_rows':len(power),'expected_power_rows':88*17*5*6,'ccd_rows':len(ccd),'block_rows':len(block),'bounds_rows':len(bounds),'early_ccd_rays':sum(r['early_CCD_block_rays'] for r in block),'return_prism_rays':sum(r['OAP_return_prism_rays'] for r in block),'size_summary':summary},indent=2))