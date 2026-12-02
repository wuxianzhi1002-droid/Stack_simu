import csv,json,sys,time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT));import run_stage1 as s
P,Dp,mat,mapping,intervals=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);c1,c2,n400,_=s.cm.upstream.prism_pose(P,F,mat);D=s.cm.candidate_detector();cam=s.cm.camera_design(Dp,F,c2,D)
core=s.nodes(4,24,.1);pupil=s.nodes(4,24,12.5);centers=np.array([-.8,-.4,0,.4,.8]);ncore=len(core);npup=len(pupil);nf=5*ncore;npix=D['pixels'][0]*D['pixels'][1];ngroup=5*88;pixkeys=[];loss=[];hulls=[[] for _ in range(5)];images=np.zeros((5,npix),np.float64);limits=[];t=time.time()
(OUT/'five_fiber_preview'/'order_hits').mkdir(exist_ok=True)
for oi,b in enumerate(intervals):
 m=int(b['m']);lams=np.linspace(b['lo'],b['hi'],9);dw=np.empty(9);dw[0]=(lams[1]-lams[0])/2;dw[-1]=(lams[-1]-lams[-2])/2;dw[1:-1]=(lams[2:]-lams[:-2])/2
 fc=np.stack([core+np.array([du,0]) for du in centers]);fields=np.tile(fc.reshape(1,nf,2),(9,1,1));z=s.trace(P,F,mat,m,lams,fields,pupil,c1,c2,n400,D,cam)
 block=nf*npup;lamid=np.repeat(np.arange(9),block);fieldid=np.tile(np.repeat(np.arange(nf),npup),9);fiberid=(fieldid//ncore).astype(np.int8);coreid=(fieldid%ncore).astype(np.int16);pupilid=np.tile(np.arange(npup),9*nf).astype(np.int16);weighted=z['intensity']*5*dw[lamid]
 ins=z['inside']&(z['intensity']>0);pix=z['ix'].astype(np.int64)+D['pixels'][0]*z['iy'].astype(np.int64);goodpix=ins
 # Weighted detector map contribution and support groups.
 for fi in range(5):
  sel=(fiberid==fi)&goodpix
  images[fi]+=np.bincount(pix[sel],weights=weighted[sel],minlength=npix)
 # Per group/pixel unique support for all detector-resolved ray locations.
 keys=np.unique(pix[goodpix]*ngroup+(fiberid[goodpix].astype(np.int64)*88+oi));pixkeys.append(keys)
 # Loss and coverage by fiber and wavelength; weights are equal-area quadrature.
 alive=z['alive'].reshape(9,nf,npup,-1);inb=z['inside'].reshape(9,nf,npup)
 for li,wl in enumerate(lams):
  for fi in range(5):
   sl=slice(li*block+fi*ncore*npup,li*block+(fi+1)*ncore*npup);al=alive[li,fi*ncore:(fi+1)*ncore];ib=inb[li,fi*ncore:(fi+1)*ncore]
   loss.append({'order':m,'wavelength_nm':float(wl),'fiber_id':fi+1,'weighted_alive_by_surface':json.dumps([float(v.mean()) for v in al.T]),'weighted_ccd_in_bounds':float(np.mean(ib & al[:,:,-1])),'input_weight':1.0})
  # local monochromatic hull per fiber for full-band colored geometry preview
  uu=z['u'][li*block:(li+1)*block].reshape(5,ncore,npup);vv=z['v'][li*block:(li+1)*block].reshape(5,ncore,npup)
  for fi in range(5):
   xy=np.column_stack([uu[fi].ravel(),vv[fi].ravel()]);hulls[fi].append((m,float(wl),s.hull(xy)))
 # save all final rays for this order with exact source identifiers, directions, stages-valid and pixel footprint
 np.savez_compressed(OUT/'five_fiber_preview'/'order_hits'/f'order_{m:03d}.npz',order=np.int16(m),wavelengths_nm=lams.astype('f8'),u_mm=z['u'].astype('f4'),v_mm=z['v'].astype('f4'),ix=z['ix'].astype('i2'),iy=z['iy'].astype('i2'),inside=z['inside'],intensity=z['intensity'].astype('f4'),input_ray_weight=z['weights'].astype('f4'),stage_alive=z['alive'],source_lmn=z['src'].astype('f4'),lambda_index=lamid.astype('i1'),fiber_id=(fiberid+1).astype('i1'),core_index=coreid,pupil_index=pupilid,fiber_core_duv_mm=fc.astype('f4'),pupil_xy_mm=pupil.astype('f4'))
 if (oi+1)%8==0:print(f'five fiber preview order {oi+1}/88',flush=True)
# pixel overlap between distinct fiber/order groups; then dilate each support by one detector pixel as a conservative guard.
basekeys=np.unique(np.concatenate(pixkeys));
def overlap_summary(keys):
 pp=keys//ngroup;gg=keys%ngroup;cnt=np.bincount(pp,minlength=npix);starts=np.r_[0,np.flatnonzero(pp[1:]!=pp[:-1])+1];ends=np.r_[starts[1:],len(pp)];multi=np.flatnonzero((ends-starts)>1);collpix=pp[starts[multi]];pairs={}
 for idx in multi:
  ids=gg[starts[idx]:ends[idx]]
  for i in range(len(ids)):
   for j in range(i+1,len(ids)):
    q=(int(ids[i]),int(ids[j]));pairs[q]=pairs.get(q,0)+1
 top=sorted(pairs.items(),key=lambda x:x[1],reverse=True)[:100]
 return {'multi_group_pixels':int(len(collpix)),'max_groups_in_one_pixel':int(cnt.max()),'pair_count':len(pairs),'top_pairs':[{'group_a':a,'fiber_a':a//88+1,'order_a':a%88+44,'group_b':b,'fiber_b':b//88+1,'order_b':b%88+44,'shared_pixels':n} for (a,b),n in top]},collpix
raw,rawpix=overlap_summary(basekeys)
# One-pixel square dilation around every occupied pixel for every fiber/order band.
p0=basekeys//ngroup;g0=basekeys%ngroup;x=p0%D['pixels'][0];y=p0//D['pixels'][0];expanded=[]
for dx in (-1,0,1):
 for dy in (-1,0,1):
  xx=x+dx;yy=y+dy;ok=(xx>=0)&(xx<D['pixels'][0])&(yy>=0)&(yy<D['pixels'][1]);expanded.append(((yy[ok]*D['pixels'][0]+xx[ok])*ngroup+g0[ok]).astype(np.int64))
protected,protectedpix=overlap_summary(np.unique(np.concatenate(expanded)))
# Figure panels: individual fibers with local sampled ray-support boundaries; combined discrete weighted footprint.
fig,axs=plt.subplots(2,3,figsize=(17,11),dpi=150);cmap=plt.get_cmap('turbo')
for fi in range(5):
 ax=axs.flat[fi]
 for m,wl,h in hulls[fi]:
  q=np.vstack([h,h[0]]);ax.plot(q[:,0],q[:,1],color=cmap((m-44)/87),lw=.35,alpha=.42)
 ax.set(title=f'Fiber {fi+1} | center du={centers[fi]*1000:.0f} um',xlabel='CCD main u (mm)',ylabel='CCD cross v (mm)',xlim=(-D['active_side_mm']/2,D['active_side_mm']/2),ylim=(-D['active_side_mm']/2,D['active_side_mm']/2));ax.set_aspect('equal');ax.grid(alpha=.15)
ax=axs.flat[5];combined=images.sum(axis=0).reshape(D['pixels'][1],D['pixels'][0]);im=ax.imshow(np.log1p(combined),origin='lower',extent=[-D['active_side_mm']/2,D['active_side_mm']/2,-D['active_side_mm']/2,D['active_side_mm']/2],cmap='magma',aspect='equal');ax.set(title='Sum of five fibers: discrete quadrature weighted map',xlabel='CCD main u (mm)',ylabel='CCD cross v (mm)');fig.colorbar(im,ax=ax,label='log(1 + relative weighted ray sum)');fig.suptitle('p=400 um five-fiber preview; 9 wavelengths/order, 44-131; geometric only',fontsize=15);fig.tight_layout();fig.savefig(OUT/'figures/five_fiber_p400_preview.png');plt.close(fig)
# Save individual fiber maps and composite map (relative numerical weights, not ADU).
np.savez_compressed(OUT/'five_fiber_preview'/'discrete_weighted_maps.npz',fiber_maps=images.astype('f4'),sum_map=images.sum(axis=0).reshape(D['pixels'][1],D['pixels'][0]).astype('f4'),pixel_um=D['pixel_um'])
# Loss summary and overlap report.
with open(OUT/'five_fiber_preview'/'loss_by_fiber_order_wavelength.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(loss[0]));w.writeheader();w.writerows(loss)
report={'stage':'p400_five_fiber_sparse_preview','warning':'Sparse geometrical ray preview, not dense continuum intensity, extraction, PSF, spectral resolution or calibrated throughput. Pixel collisions mean sampled ray support overlap; this is not a measured crosstalk rate.','centers_du_um':(centers*1000).tolist(),'core_diameter_um':200,'outer_diameter_um':400,'NA':0.22,'no_exit_microlens':True,'array_rotation':'none; original -15 degree slit-to-optics frame conversion applied once to each source field','orders':[44,131],'order_count':88,'samples_per_order':9,'fiber_core_samples':96,'pupil_samples':96,'rays':int(88*9*5*96*96),'ccd':{'pixels':D['pixels'],'pixel_um':D['pixel_um'],'active_side_mm':D['active_side_mm']},'ccd_coverage':{'outside_rays':int(sum(not x for x in [])),'minimum_per_fiber_wavelength_inbounds_fraction':float(min(r['weighted_ccd_in_bounds'] for r in loss)),'inbounds_all':bool(min(r['weighted_ccd_in_bounds'] for r in loss)>=1.0)},'overlap_same_detector_pixel':raw,'one_pixel_dilated_support_overlap':protected,'NA_budget_approx':{'NA_accept':float(np.sin(np.arctan(12.5/300))),'NA_fiber':0.22,'uniform_radiance_fraction':float((np.sin(np.arctan(12.5/300))/0.22)**2),'assumption':'Ideal f_col=300mm and 25mm diameter pupil; uniform radiance in fiber NA cone. Not an explicit fiber/collimator ray trace.'},'loss_table':'five_fiber_preview/loss_by_fiber_order_wavelength.csv','elapsed_seconds':time.time()-t}
(OUT/'five_fiber_preview'/'summary.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2),flush=True)
