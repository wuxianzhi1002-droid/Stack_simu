import sys,csv,json,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import run_m1_native_v1 as K
ROOT=K.ROOT;b,fi,ctx=K.load();P,Dp,mat,F,ints,faces,cam,D=ctx;OUT=HERE
names=['Input plane','Echelle','Prism entrance','Prism exit','OAP','Fixed CCD'];fibers=range(1,6);acc=float(b['source_power']['entrance_acceptance_factor_estimate']);S0=float(b['source_power']['S0_per_full_fiber_W_per_nm'])
H=np.asarray(F['H']);gbasis=H@np.asarray(F['R']);geom=[(np.zeros(3),np.array([1.,0.,0.]),np.array([0.,1.,0.]),'rect',np.inf,np.inf),(np.zeros(3),gbasis[:,0],gbasis[:,1],'rect',25.,20.)]
for h,c,e in faces:
 u,v,_,_=K.CM.upstream.face_frame(K.unit(h),F['main'],F['H']);geom.append((np.asarray(c),u,v,'rect',25.,20.))
geom.extend([(np.asarray(cam['vertex_design_mm']),K.unit(cam['ex']),K.unit(cam['ey']),'off',float(cam['offset_mm']),float(cam['clear_radius_mm'])),(np.asarray(D['center_design_mm']),K.unit(D['main_axis_design']),K.unit(D['cross_axis_design']),'rect',float(D['pixels'][0])*float(D['pixel_um'])/2000,float(D['pixels'][1])*float(D['pixel_um'])/2000)])
def coords(pos,k):
 c,u,v,*_=geom[k];d=pos-c;return np.stack([d@u,d@v],axis=-1)
def write_csv(name,rows):
 with open(OUT/name,'w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def early_return(pos,dire,w):
 center=np.asarray(D['center_design_mm']);dn=K.unit(D['normal_design']);um=K.unit(D['main_axis_design']);uv=K.unit(D['cross_axis_design']);nx,ny=D['pixels'];pix=float(D['pixel_um'])/1000.;E=np.zeros(w.shape[:2],bool);R=np.zeros_like(E);N=w.shape[1]
 for li in range(w.shape[0]):
  for k in range(1,5):
   p0=pos[li,:,k-1];p1=pos[li,:,k];d0=dire[li,:,k-1];den=d0@dn;t=np.divide((center-p0)@dn,den,out=np.full(N,np.inf),where=np.abs(den)>1e-12);ts=np.sum((p1-p0)*d0,axis=1);hit=p0+t[:,None]*d0;u=(hit-center)@um;v=(hit-center)@uv;E[li]|=(w[li,:,k-1]>0)&(t>1e-8)&(ts>1e-8)&(t<ts-1e-8)&(abs(u)<=nx*pix/2)&(abs(v)<=ny*pix/2)
  p0=pos[li,:,-2];d0=dire[li,:,-2];dd=d0@dn;tccd=np.divide((center-p0)@dn,dd,out=np.full(N,np.inf),where=np.abs(dd)>1e-12)
  for h,c,e in faces:
   hh=K.unit(h);fu,fv,_,_=K.CM.upstream.face_frame(hh,F['main'],F['H']);den=d0@hh;t=np.divide((np.asarray(c)-p0)@hh,den,out=np.full(N,np.inf),where=np.abs(den)>1e-12);hit=p0+t[:,None]*d0;R[li]|=(w[li,:,-2]>0)&(t>1e-8)&(t<tccd-1e-8)&(np.abs((hit-c)@fu)<=25)&(np.abs((hit-c)@fv)<=20)
 return E,R

power=[];ccd=[];blocks=[];bounds=[];groups=[];old_sizes=[]
for m in range(44,132):
 a=np.load(OUT/'raw'/f'M1_m{m:03d}_formal_v1.npz');v=np.load(OUT/'raw'/f'M1_m{m:03d}_virtual_v1.npz');old=np.load(ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw'/f'native_kernel_m{m:03d}_v2.npz')
 assert a['position'].shape==(17,7680,6,3) and np.array_equal(a['fiber'],old['fiber_id']) and np.array_equal(a['core_id'],old['core_id']) and np.array_equal(a['pupil_id'],old['pupil_id'])
 fid=a['fiber'];w=a['weight'];wl=a['wavelength_nm'];pos=a['position'];E,R=early_return(pos,a['direction'],w)
 # Weight ledger, vectorized by fiber/node/surface.
 for f in fibers:
  sel=fid==f;tot=w[:,sel,:].sum(axis=1);ot=old['weight_by_surface'][:,sel,:].sum(axis=1)
  inc=np.column_stack([np.ones(17),tot[:,:-1]])
  for li,lam in enumerate(wl):
   for k,nm in enumerate(names):
    out=float(tot[li,k]);power.append({'order':m,'lambda_index':li,'lambda_nm':float(lam),'fiber_id':f,'surface_index':k,'surface':nm,'incident_conditional_weight':float(inc[li,k]),'transmitted_conditional_weight':out,'lost_conditional_weight':max(0.,float(inc[li,k])-out),'full_NA_transmission_estimate':out*acc,'output_W_per_nm_estimate':S0*acc*out,'incident_rays':int(sel.sum()) if k==0 else int(np.sum(sel&(w[li,:,k-1]>0))),'outgoing_positive_rays':int(np.sum(sel&(w[li,:,k]>0))),'M0p1_transmitted_weight':float(ot[li,k])})
   z=a['ccd_uv'][li,sel];wccd=w[li,sel,5];inside=a['ccd_inside'][li,sel]
   ccd.append({'order':m,'lambda_index':li,'lambda_nm':float(lam),'fiber_id':f,'conditional_CCD_weight':float(tot[li,5]),'in_active_CCD_weight':float((wccd*inside).sum()),'positive_inside_rays':int(np.sum((wccd>0)&inside)),'positive_outside_rays':int(np.sum((wccd>0)&~inside)),'u_min_mm':float(z[:,0].min()),'u_max_mm':float(z[:,0].max()),'v_min_mm':float(z[:,1].min()),'v_max_mm':float(z[:,1].max())})
   blocks.append({'order':m,'lambda_index':li,'lambda_nm':float(lam),'fiber_id':f,'early_CCD_obstruction_rays':int(np.sum(E[li,sel])),'early_CCD_obstruction_weight':float(np.sum(E[li,sel]*w[li,sel,4])),'OAP_return_prism_rays':int(np.sum(R[li,sel])),'OAP_return_prism_weight':float(np.sum(R[li,sel]*w[li,sel,4])),'overlap_union_rays':int(np.sum((E[li]|R[li])[sel]))})
 # Bounds vectorized per surface/mode/fiber and wavelength, with incoming-live mask (detects aperture misses at the face).
 for k,nm in enumerate(names):
  for mode,raw,ww in [('M1_formal',a,w),('M1_virtual',v,v['weight'])]:
   q=coords(raw['position'][:,:,k],k);prev=np.ones(ww.shape[:2],bool) if k==0 else ww[:,:,k-1]>0
   for f in fibers:
    mask=prev&(fid[None,:]==f)&np.isfinite(q).all(axis=-1);qmin=np.min(np.where(mask[:,:,None],q,np.inf),axis=1);qmax=np.max(np.where(mask[:,:,None],q,-np.inf),axis=1);num=mask.sum(1)
    typ=geom[k][3];A,B=geom[k][4:]
    if typ=='off':
     rad=np.sqrt((q[:,:,0]-A)**2+q[:,:,1]**2);rmax=np.max(np.where(mask,rad,-np.inf),axis=1);wu=wh=2*rmax;mu=B-rmax;mv=np.full(17,np.nan)
    else:
     wu=2*np.maximum(abs(qmin[:,0]),abs(qmax[:,0]));wh=2*np.maximum(abs(qmin[:,1]),abs(qmax[:,1]));mu=A-np.maximum(abs(qmin[:,0]),abs(qmax[:,0]));mv=B-np.maximum(abs(qmin[:,1]),abs(qmax[:,1]))
    for li in range(17):
     if num[li]:bounds.append({'order':m,'lambda_index':li,'lambda_nm':float(wl[li]),'fiber_id':f,'surface_index':k,'surface':nm,'model':mode,'incoming_rays':int(num[li]),'u_min_mm':float(qmin[li,0]),'u_max_mm':float(qmax[li,0]),'v_min_mm':float(qmin[li,1]),'v_max_mm':float(qmax[li,1]),'fixed_center_width_required_mm':float(wu[li]),'fixed_center_height_required_mm':float(wh[li]),'width_or_radial_margin_mm':float(mu[li]),'height_margin_mm':float(mv[li])})
  # M=.1 aligned raw comparator by exact fiber/core/pupil/wavelength index.
  qo=coords(old['positions_design_mm'][:,:,k],k);wo=old['weight_by_surface'];prev=np.ones(wo.shape[:2],bool) if k==0 else wo[:,:,k-1]>0
  for f in fibers:
   mask=prev&(old['fiber_id'][None,:]==f)&np.isfinite(qo).all(axis=-1);lo=np.min(np.where(mask[:,:,None],qo,np.inf),axis=1);hi=np.max(np.where(mask[:,:,None],qo,-np.inf),axis=1);num=mask.sum(1);typ=geom[k][3];A,B=geom[k][4:]
   if typ=='off':rad=np.sqrt((qo[:,:,0]-A)**2+qo[:,:,1]**2);mx=np.max(np.where(mask,rad,-np.inf),axis=1);wu=wh=2*mx;mu=B-mx;mv=np.full(17,np.nan)
   else:wu=2*np.maximum(abs(lo[:,0]),abs(hi[:,0]));wh=2*np.maximum(abs(lo[:,1]),abs(hi[:,1]));mu=A-np.maximum(abs(lo[:,0]),abs(hi[:,0]));mv=B-np.maximum(abs(lo[:,1]),abs(hi[:,1]))
   for li in range(17):
    if num[li]:old_sizes.append({'order':m,'lambda_index':li,'lambda_nm':float(old['wavelength_nm'][li]),'fiber_id':f,'surface_index':k,'surface':nm,'model':'M0p1','incoming_rays':int(num[li]),'fixed_center_width_required_mm':float(wu[li]),'fixed_center_height_required_mm':float(wh[li]),'width_or_radial_margin_mm':float(mu[li]),'height_margin_mm':float(mv[li])})
 if m in (44,66,90,131):print('aggregated',m,flush=True)

def wc(name,rows):
 with open(OUT/name,'w',newline='',encoding='utf-8-sig') as f:
  z=csv.DictWriter(f,fieldnames=rows[0].keys());z.writeheader();z.writerows(rows)
wc('results_per_surface_power_v4.csv',power);wc('results_ccd_per_order_fiber_v4.csv',ccd);wc('results_ccd_blocking_v4.csv',blocks);wc('results_footprints_M1_v4.csv',bounds);wc('results_footprints_M0p1_v4.csv',old_sizes)
# Main requested size comparison with worst sampled wavelengths retained.
summary=[]
for k,nm in enumerate(names):
 for mode,rows in [('M0.1',old_sizes),('M1 formal',[r for r in bounds if r['model']=='M1_formal']),('M1 virtual',[r for r in bounds if r['model']=='M1_virtual'])]:
  rr=[r for r in rows if r['surface_index']==k]
  if not rr:continue
  def score(r):return max(r['fixed_center_width_required_mm'],r['fixed_center_height_required_mm'])
  r=max(rr,key=score);g=geom[k];clearU=(2*g[4] if g[3]=='rect' else 2*g[5]);clearV=(2*g[5] if g[3]=='rect' else np.nan)
  summary.append({'surface':nm,'model':mode,'current_fixed_clear_width_or_diameter_mm':clearU,'current_fixed_clear_height_mm':clearV,'required_width_or_diameter_mm':max(q['fixed_center_width_required_mm'] for q in rr),'required_height_mm':max(q['fixed_center_height_required_mm'] for q in rr),'minimum_width_or_radial_margin_mm':min(q['width_or_radial_margin_mm'] for q in rr),'minimum_height_margin_mm':min([q['height_margin_mm'] for q in rr if np.isfinite(q['height_margin_mm'])],default=np.nan),'worst_sample_order':r['order'],'worst_sample_lambda_nm':r['lambda_nm'],'worst_sample_fiber':r['fiber_id']})
wc('results_size_comparison_v4.csv',summary)
# Band-specific virtual worst samples for local 96x96 refinement.
chosen=[]
for label,(lo,hi) in {'UV':(200,280),'mid':(350,450),'long':(520,600)}.items():
 for k,nm in enumerate(names[1:],start=1):
  rr=[r for r in bounds if r['model']=='M1_virtual' and r['surface_index']==k and lo<=r['lambda_nm']<=hi]
  if rr:
   r=max(rr,key=lambda x:max(x['fixed_center_width_required_mm'],x['fixed_center_height_required_mm']));chosen.append({'band':label,**r})
wc('worst_virtual_conditions_for_refinement_v4.csv',chosen)
# Sparse plot: virtual requested size against fixed detector plus formal accepted-hit footprint, real source coordinates retained.
colors=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00'];fig,axs=plt.subplots(2,2,figsize=(14,14))
def draw(ax,target,title,kind):
 cand=[]
 for mm in range(44,132):
  z=np.load(OUT/'raw'/f'M1_m{mm:03d}_{"virtual" if kind=="virtual" else "formal"}_v1.npz');li=int(np.argmin(abs(z['wavelength_nm']-target)));cand.append((abs(z['wavelength_nm'][li]-target),mm,li,z))
 _,mm,li,z=min(cand,key=lambda e:e[0]);plotted=[]
 for f in fibers:
  ids=np.flatnonzero(z['fiber']==f)[::6];mask=z['weight'][li,ids,4]>0 if kind=='virtual' else ((z['weight'][li,ids,5]>0)&z['ccd_inside'][li,ids]);q=z['ccd_uv'][li,ids][mask];plotted.append(q);ax.scatter(q[:,0],q[:,1],s=4,alpha=.45,color=colors[f-1],label=f'F{f}')
 qs=[q for q in plotted if len(q)];allq=np.concatenate(qs) if qs else np.zeros((1,2));ax.add_patch(plt.Rectangle((-12.096,-24.192),24.192,48.384,fill=False,color='black',lw=1.3));ax.set_title(f'{title}: m={mm}, {z["wavelength_nm"][li]:.3f}nm {kind}');ax.set_xlabel('Fixed CCD u (mm)');ax.set_ylabel('Fixed CCD v (mm)')
 if kind=='virtual':ax.set_xlim(-max(13,abs(allq[:,0]).max()*1.06),max(13,abs(allq[:,0]).max()*1.06));ax.set_ylim(-max(25,abs(allq[:,1]).max()*1.06),max(25,abs(allq[:,1]).max()*1.06))
 else:ax.set_xlim(-12.096,12.096);ax.set_ylim(-24.192,24.192)
 ax.grid(alpha=.2)
draw(axs[0,0],220,'UV virtual size need','virtual');draw(axs[0,1],400,'Mid virtual size need','virtual');draw(axs[1,0],580,'Long virtual size need','virtual');draw(axs[1,1],400,'Formal hits inside fixed CCD','formal');axs[0,0].legend(markerscale=5,ncol=2);fig.tight_layout();fig.savefig(OUT/'figures'/'M1_virtual_size_vs_formal_CCD_v4.png',dpi=170);plt.close(fig)
print(json.dumps({'power_rows':len(power),'power_expected':88*17*5*6,'ccd_rows':len(ccd),'ccd_expected':88*17*5,'block_rows':len(blocks),'bound_rows':len(bounds),'old_bound_rows':len(old_sizes),'early_CCD':sum(r['early_CCD_obstruction_rays'] for r in blocks),'return_prism':sum(r['OAP_return_prism_rays'] for r in blocks),'summary':summary,'refinements':len(chosen)},indent=2))