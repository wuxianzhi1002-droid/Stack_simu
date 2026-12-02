import sys,csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import run_m1_native_v1 as K
ROOT=K.ROOT;b,fi,ctx=K.load();P,Dp,mat,F,ints,faces,cam,D=ctx;OUT=HERE
names=['Input plane','Echelle','Prism entrance','Prism exit','OAP','Fixed CCD'];fibers=range(1,6);acc=float(b['source_power']['entrance_acceptance_factor_estimate']);S0=float(b['source_power']['S0_per_full_fiber_W_per_nm'])
H=np.asarray(F['H']);gbasis=H@np.asarray(F['R']);geom=[(np.zeros(3),np.array([1.,0.,0.]),np.array([0.,1.,0.]),'rect',np.inf,np.inf),(np.zeros(3),gbasis[:,0],gbasis[:,1],'rect',25.,20.)]
for h,c,ent in faces:
 u,v,_,_=K.CM.upstream.face_frame(K.unit(h),F['main'],F['H']);geom.append((np.asarray(c),u,v,'rect',25.,20.))
geom.extend([(np.asarray(cam['vertex_design_mm']),K.unit(cam['ex']),K.unit(cam['ey']),'off',float(cam['offset_mm']),float(cam['clear_radius_mm'])),(np.asarray(D['center_design_mm']),K.unit(D['main_axis_design']),K.unit(D['cross_axis_design']),'rect',float(D['pixels'][0])*float(D['pixel_um'])/2000,float(D['pixels'][1])*float(D['pixel_um'])/2000)])
def local(p,k):
 c,u,v,*_=geom[k];d=p-c;return np.stack((d@u,d@v),axis=-1)
def projected_bounds(raw,ww,fid,k,f):
 p=(raw['position'] if 'position' in raw.files else raw['positions_design_mm'])[:,:,k];xy=local(p,k);before=np.ones(ww.shape[:2],bool) if k==0 else ww[:,:,k-1]>0;mask=before&(fid[None,:]==f)&np.isfinite(xy).all(axis=-1)
 # reduce rays for each wavelength without flattening wavelength provenance
 out=[]
 for li in range(len(xy)):
  q=xy[li,mask[li]]
  if not len(q):out.append(None);continue
  lo=q.min(0);hi=q.max(0);typ=geom[k][3];A,B=geom[k][4:]
  if typ=='off': rad=np.sqrt((q[:,0]-A)**2+q[:,1]**2);wu=wh=2*float(rad.max());mu=float(B-rad.max());mv=np.nan
  else: wu=2*float(max(abs(lo[0]),abs(hi[0])));wh=2*float(max(abs(lo[1]),abs(hi[1])));mu=float(A-max(abs(lo[0]),abs(hi[0])));mv=float(B-max(abs(lo[1]),abs(hi[1])))
  out.append((lo,hi,wu,wh,mu,mv,int(len(q))))
 return out

def ccd_blocking(pos,dire,w):
 center=np.asarray(D['center_design_mm']);dn=K.unit(D['normal_design']);um=K.unit(D['main_axis_design']);uv=K.unit(D['cross_axis_design']);nx,ny=D['pixels'];pix=float(D['pixel_um'])/1000.;E=np.zeros(w.shape[:2],bool);R=np.zeros_like(E)
 for li in range(w.shape[0]):
  for k in range(1,5):
   p0=pos[li,:,k-1];p1=pos[li,:,k];d0=dire[li,:,k-1];den=d0@dn;t=np.divide((center-p0)@dn,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-12);ts=np.sum((p1-p0)*d0,axis=1);hit=p0+t[:,None]*d0;u=(hit-center)@um;v=(hit-center)@uv;E[li]|=(w[li,:,k-1]>0)&(t>1e-8)&(ts>1e-8)&(t<ts-1e-8)&(abs(u)<=nx*pix/2)&(abs(v)<=ny*pix/2)
  p0=pos[li,:,-2];d0=dire[li,:,-2];dd=d0@dn;tccd=np.divide((center-p0)@dn,dd,out=np.full(len(dd),np.inf),where=np.abs(dd)>1e-12)
  for h,c,ent in faces:
   hh=K.unit(h);fu,fv,_,_=K.CM.upstream.face_frame(hh,F['main'],F['H']);den=d0@hh;t=np.divide((np.asarray(c)-p0)@hh,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-12);hit=p0+t[:,None]*d0;R[li]|=(w[li,:,-2]>0)&(t>1e-8)&(t<tccd-1e-8)&(np.abs((hit-c)@fu)<=25)&(np.abs((hit-c)@fv)<=20)
 return E,R

def writecsv(name,rows):
 with open(OUT/name,'w',newline='',encoding='utf-8-sig') as f:
  wr=csv.DictWriter(f,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)
power=[];ccd=[];block=[];bounds=[];m01_bounds=[];selected=[]
for m in range(44,132):
 a=np.load(OUT/'raw'/f'M1_m{m:03d}_formal_v1.npz');vr=np.load(OUT/'raw'/f'M1_m{m:03d}_virtual_v1.npz');old=np.load(ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw'/f'native_kernel_m{m:03d}_v2.npz')
 assert a['position'].shape==(17,7680,6,3) and len(a['wavelength_nm'])==17 and np.array_equal(a['fiber'],old['fiber_id']) and np.array_equal(a['core_id'],old['core_id']) and np.array_equal(a['pupil_id'],old['pupil_id'])
 fid=a['fiber'];w=a['weight'];wl=a['wavelength_nm'];E,R=ccd_blocking(a['position'],a['direction'],w)
 # Source weights by stage, per ray denominator remains 1/1536 per fiber.
 for f in fibers:
  sel=fid==f; totals=w[:,sel,:].sum(axis=1);oldw=old['weight_by_surface'][:,sel,:]
  for li,x in enumerate(wl):
   for k,nm in enumerate(names):
    before=1.0 if k==0 else float(totals[li,k-1]);out=float(totals[li,k]);power.append({'order':m,'lambda_index':li,'lambda_nm':float(x),'fiber_id':f,'surface_index':k,'surface':nm,'incident_weight':before,'transmitted_weight':out,'lost_weight':max(0.,before-out),'conditional_transmission':out,'complete_NA_output_fraction_est':out*acc,'output_W_per_nm_est':S0*acc*out,'incident_rays':int(sel.sum()) if k==0 else int(np.sum(sel&(w[li,:,k-1]>0))),'outgoing_rays':int(np.sum(sel&(w[li,:,k]>0))),'M0p1_comparator_transmitted_weight':float(oldw[li,:,k].sum())})
   q=a['ccd_uv'][li,sel];live=(w[li,sel,-1]>0);inside=a['ccd_inside'][li,sel];ccd.append({'order':m,'lambda_index':li,'lambda_nm':float(x),'fiber_id':f,'conditional_CCD_weight':float(totals[li,-1]),'in_active_CCD_weight':float((w[li,sel,-1]*inside).sum()),'positive_in_CCD_rays':int(np.sum(live&inside)),'positive_outside_CCD_rays':int(np.sum(live&~inside)),'u_min_mm':float(q[:,0].min()),'u_max_mm':float(q[:,0].max()),'v_min_mm':float(q[:,1].min()),'v_max_mm':float(q[:,1].max())})
   block.append({'order':m,'lambda_index':li,'lambda_nm':float(x),'fiber_id':f,'early_CCD_intercept_rays':int(np.sum(E[li,sel])),'early_CCD_intercept_weight':float(np.sum(E[li,sel]*w[li,sel,4])),'OAP_return_prism_intercept_rays':int(np.sum(R[li,sel])),'OAP_return_prism_weight':float(np.sum(R[li,sel]*w[li,sel,4])),'union_intercept_rays':int(np.sum((E[li]|R[li])[sel]))})
  for k,nm in enumerate(names):
   for mode,raw,ww in [('formal',a,w),('virtual',vr,vr['weight'])]:
    for f in fibers:
     vals=projected_bounds(raw,ww,fid,k,f)
     for li,res in enumerate(vals):
      if res is None:continue
      lo,hi,wu,wh,mu,mv,n=res;bounds.append({'order':m,'lambda_index':li,'lambda_nm':float(wl[li]),'fiber_id':f,'surface_index':k,'surface':nm,'mode':mode,'incoming_samples':n,'u_min_mm':lo[0],'u_max_mm':hi[0],'v_min_mm':lo[1],'v_max_mm':hi[1],'fixed_center_width_required_mm':wu,'fixed_center_height_required_mm':wh,'width_or_radial_margin_mm':mu,'height_margin_mm':mv})
     # M=.1 source comparator, identical ray/core/pupil IDs and frozen optical prescription.
     if mode=='formal':
      vals0=projected_bounds(old,old['weight_by_surface'],old['fiber_id'],k,f)
      for li,res in enumerate(vals0):
       if res is None:continue
       lo,hi,wu,wh,mu,mv,n=res;m01_bounds.append({'order':m,'lambda_index':li,'lambda_nm':float(old['wavelength_nm'][li]),'fiber_id':f,'surface_index':k,'surface':nm,'mode':'M0.1','incoming_samples':n,'u_min_mm':lo[0],'u_max_mm':hi[0],'v_min_mm':lo[1],'v_max_mm':hi[1],'fixed_center_width_required_mm':wu,'fixed_center_height_required_mm':wh,'width_or_radial_margin_mm':mu,'height_margin_mm':mv})
 # Save progress and explicit worst sampled virtual points in UV, mid, long ranges for local 96x96 refinement.
 if m in (44,66,90,131):print('processed order',m,flush=True)
writecsv('results_per_surface_power_v3.csv',power);writecsv('results_ccd_per_order_fiber_v3.csv',ccd);writecsv('results_ccd_blocking_v3.csv',block);writecsv('results_footprints_M1_formal_virtual_v3.csv',bounds);writecsv('results_footprints_M0p1_comparator_v3.csv',m01_bounds)
summary=[]
for k,nm in enumerate(names):
 for mode,rows in [('M0.1',m01_bounds),('M1 formal',bounds),('M1 virtual',bounds)]:
  rr=[r for r in rows if r['surface_index']==k and (r['mode']==mode if mode!='M1 formal' and mode!='M1 virtual' else r['mode']==mode.split()[-1])]
  if not rr:continue
  key=lambda r:max(r['fixed_center_width_required_mm'],r['fixed_center_height_required_mm']);worst=max(rr,key=key);g=geom[k];clear=(2*g[4],2*g[5]) if g[3]=='rect' else (2*g[5],np.nan)
  summary.append({'surface_index':k,'surface':nm,'model':mode,'required_width_mm':max(r['fixed_center_width_required_mm'] for r in rr),'required_height_mm':max(r['fixed_center_height_required_mm'] for r in rr),'current_clear_width_mm':clear[0],'current_clear_height_mm':clear[1],'min_width_or_radial_margin_mm':min(r['width_or_radial_margin_mm'] for r in rr),'min_height_margin_mm':min([r['height_margin_mm'] for r in rr if np.isfinite(r['height_margin_mm'])],default=np.nan),'worst_order':worst['order'],'worst_lambda_nm':worst['lambda_nm'],'worst_fiber':worst['fiber_id']})
writecsv('results_size_summary_v3.csv',summary)
# identify worst coarse virtual dimensions by band and optic, for dense local validation
band_defs={'UV':(200,280),'Mid':(350,450),'Long':(520,600)};selected=[]
for nm in names[1:]:
 for band,(lo,hi) in band_defs.items():
  rr=[r for r in bounds if r['surface']==nm and r['mode']=='virtual' and lo<=r['lambda_nm']<=hi]
  if rr:
   q=max(rr,key=lambda r:max(r['fixed_center_width_required_mm'],r['fixed_center_height_required_mm']));selected.append({'surface':nm,'band':band,**q})
writecsv('worst_virtual_conditions_for_refinement_v3.csv',selected)
# Exact positive-weight mask per wavelength for actual CCD figure; virtual displays unvignetted extent and CCD outline.
cols=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00'];fig,axs=plt.subplots(2,2,figsize=(14,14))
def panel(ax,target,title,kind):
 candidate=[]
 for mm in range(44,132):
  z=np.load(OUT/'raw'/f'M1_m{mm:03d}_{kind}_v1.npz');li=int(np.argmin(abs(z['wavelength_nm']-target)));candidate.append((abs(z['wavelength_nm'][li]-target),mm,li,z))
 _,mm,li,z=min(candidate,key=lambda r:r[0]);chunks=[]
 for f in fibers:
  idx=np.flatnonzero(z['fiber']==f)[::8];mask=z['weight'][li,idx,4]>0 if kind=='virtual' else (z['weight'][li,idx,5]>0)&z['ccd_inside'][li,idx];q=z['ccd_uv'][li,idx][mask];chunks.append(q);ax.scatter(q[:,0],q[:,1],s=4,alpha=.45,color=cols[f-1],label=f'F{f}')
 allq=np.concatenate([q for q in chunks if len(q)],axis=0);ax.add_patch(plt.Rectangle((-12.096,-24.192),24.192,48.384,fill=False,color='black',lw=1.2));ax.set_title(f'{title}: m={mm}, {z["wavelength_nm"][li]:.3f} nm ({kind})');ax.set_xlabel('CCD u (mm)');ax.set_ylabel('CCD v (mm)')
 if kind=='virtual':ax.set_xlim(-max(12.8,float(np.max(np.abs(allq[:,0])))*1.05),max(12.8,float(np.max(np.abs(allq[:,0])))*1.05));ax.set_ylim(-max(24.8,float(np.max(np.abs(allq[:,1])))*1.05),max(24.8,float(np.max(np.abs(allq[:,1])))*1.05))
 else:ax.set_xlim(-12.096,12.096);ax.set_ylim(-24.192,24.192)
 ax.grid(alpha=.2)
panel(axs[0,0],220,'UV size demand','virtual');panel(axs[0,1],400,'Midband size demand','virtual');panel(axs[1,0],580,'Longwave size demand','virtual');panel(axs[1,1],400,'Fixed CCD accepted hits','formal');axs[0,0].legend(markerscale=5,ncol=2);fig.tight_layout();fig.savefig(OUT/'figures'/'M1_virtual_size_and_formal_CCD_v3.png',dpi=170);plt.close(fig)
print(json.dumps({'power_rows':len(power),'expected_power_rows':88*17*5*6,'ccd_rows':len(ccd),'expected_ccd_rows':88*17*5,'blocking_rows':len(block),'bounds_rows':len(bounds),'M0p1_bounds_rows':len(m01_bounds),'early_CCD_events':sum(r['early_CCD_intercept_rays'] for r in block),'return_prism_events':sum(r['OAP_return_prism_intercept_rays'] for r in block),'refinement_conditions':len(selected),'size_summary':summary},indent=2))