import csv,json,sys,time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT));import run_stage1 as s
P,Dp,mat,mapping,intervals=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);c1,c2,n400,_=s.cm.upstream.prism_pose(P,F,mat);D=s.cm.candidate_detector();centers=np.array([-.8,-.4,0,.4,.8]);ncore=96;npup=96;npix=D['pixels'][0]*D['pixels'][1];ng=440;keys_list=[];images=np.zeros((5,npix),np.float64);loss=[];hulls=[[] for _ in range(5)];outside=0;t=time.time()
for b in intervals:
 m=int(b['m']);oi=m-44;z=np.load(OUT/'five_fiber_preview'/'order_hits'/f'order_{m:03d}.npz');lams=z['wavelengths_nm'].astype(float);dw=np.empty(9);dw[0]=(lams[1]-lams[0])/2;dw[-1]=(lams[-1]-lams[-2])/2;dw[1:-1]=(lams[2:]-lams[:-2])/2
 lamid=z['lambda_index'];fiber=z['fiber_id'].astype(int)-1;inside=z['inside'];intensity=z['intensity'];pix=z['ix'].astype(np.int64)+D['pixels'][0]*z['iy'].astype(np.int64);good=inside&(intensity>0);outside+=int((~inside).sum());weight=intensity*5*dw[lamid]
 for fi in range(5):
  sel=(fiber==fi)&good;images[fi]+=np.bincount(pix[sel],weights=weight[sel],minlength=npix)
 keys_list.append(np.unique(pix[good]*ng+(fiber[good]*88+oi)))
 alive=z['stage_alive']
 for li,wl in enumerate(lams):
  for fi in range(5):
   sel=(lamid==li)&(fiber==fi);a=alive[sel];ii=inside[sel];loss.append({'order':m,'wavelength_nm':float(wl),'fiber_id':fi+1,'weighted_alive_by_surface':json.dumps([float(v.mean()) for v in a.T]),'weighted_ccd_in_bounds':float(np.mean(ii&a[:,-1])),'input_weight':1.0})
   idx=np.flatnonzero(sel);xy=np.column_stack([z['u_mm'][idx],z['v_mm'][idx]]);hulls[fi].append((m,float(wl),s.hull(xy)))
base=np.unique(np.concatenate(keys_list))
def overlap(enc):
 pp=enc//ng;gg=enc%ng;cnt=np.bincount(pp,minlength=npix);starts=np.r_[0,np.flatnonzero(pp[1:]!=pp[:-1])+1];ends=np.r_[starts[1:],len(pp)];multi=np.flatnonzero((ends-starts)>1);cp=pp[starts[multi]];pairs={}
 for idx in multi:
  ids=gg[starts[idx]:ends[idx]]
  for i in range(len(ids)):
   for j in range(i+1,len(ids)):
    q=(int(ids[i]),int(ids[j]));pairs[q]=pairs.get(q,0)+1
 top=sorted(pairs.items(),key=lambda x:x[1],reverse=True)[:100]
 return {'multi_group_pixels':len(cp),'max_groups_in_one_pixel':int(cnt.max()),'pair_count':len(pairs),'top_pairs':[{'fiber_a':a//88+1,'order_a':a%88+44,'fiber_b':b//88+1,'order_b':b%88+44,'shared_pixels':n} for (a,b),n in top]},cp
raw,rawpix=overlap(base);pix=base//ng;grp=base%ng;x=pix%D['pixels'][0];y=pix//D['pixels'][0];expanded=[]
for dx in (-1,0,1):
 for dy in (-1,0,1):
  xx=x+dx;yy=y+dy;ok=(xx>=0)&(xx<D['pixels'][0])&(yy>=0)&(yy<D['pixels'][1]);expanded.append(((yy[ok]*D['pixels'][0]+xx[ok])*ng+grp[ok]).astype(np.int64))
protected,protpix=overlap(np.unique(np.concatenate(expanded)))
fig,axs=plt.subplots(2,3,figsize=(17,11),dpi=150);cm0=plt.get_cmap('turbo')
for fi,ax in enumerate(axs.flat[:5]):
 for m,wl,h in hulls[fi]:
  q=np.vstack([h,h[0]]);ax.plot(q[:,0],q[:,1],color=cm0((m-44)/87),lw=.35,alpha=.42)
 ax.set(title=f'Fiber {fi+1} | center du={centers[fi]*1000:.0f} um',xlabel='CCD main u (mm)',ylabel='CCD cross v (mm)',xlim=(-D['active_side_mm']/2,D['active_side_mm']/2),ylim=(-D['active_side_mm']/2,D['active_side_mm']/2));ax.set_aspect('equal');ax.grid(alpha=.15)
ax=axs.flat[5];combined=images.sum(0).reshape(D['pixels'][1],D['pixels'][0]);im=ax.imshow(np.log1p(combined),origin='lower',extent=[-D['active_side_mm']/2,D['active_side_mm']/2,-D['active_side_mm']/2,D['active_side_mm']/2],cmap='magma',aspect='equal');ax.set(title='Sum: discrete quadrature-weighted ray map',xlabel='CCD main u (mm)',ylabel='CCD cross v (mm)');fig.colorbar(im,ax=ax,label='log(1 + relative ray weight)');fig.suptitle('p=400 um sparse five-fiber preview; 9 wavelength nodes/order; geometric only',fontsize=14);fig.tight_layout();fig.savefig(OUT/'figures/five_fiber_p400_preview.png');plt.close(fig)
np.savez_compressed(OUT/'five_fiber_preview'/'discrete_weighted_maps.npz',fiber_maps=images.astype('f4'),sum_map=combined.astype('f4'),pixel_um=D['pixel_um'])
with open(OUT/'five_fiber_preview'/'loss_by_fiber_order_wavelength.csv','w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(loss[0]));w.writeheader();w.writerows(loss)
rep={'stage':'p400_five_fiber_sparse_preview','warning':'Sparse geometrical ray preview, not dense continuum intensity, extraction, PSF, resolution or calibrated throughput. Pixel collisions mean sampled ray-support overlap, not a measured crosstalk rate.','centers_du_um':(centers*1000).tolist(),'core_diameter_um':200,'outer_diameter_um':400,'NA':0.22,'no_exit_microlens':True,'array_rotation':'none; original -15 degree frame transform applied exactly once','orders':[44,131],'order_count':88,'samples_per_order':9,'core_samples':96,'pupil_samples':96,'rays':int(88*9*5*96*96),'outside_detector_ray_hits':outside,'ccd_coverage':{'minimum_inbounds_fraction':float(min(r['weighted_ccd_in_bounds'] for r in loss)),'all_inbounds':bool(min(r['weighted_ccd_in_bounds'] for r in loss)>=1.0)},'ccd':{'pixels':D['pixels'],'pixel_um':D['pixel_um'],'active_side_mm':D['active_side_mm']},'overlap_same_pixel':raw,'one_pixel_dilated_support_overlap':protected,'NA_budget_approx':{'NA_accept':float(np.sin(np.arctan(12.5/300))),'NA_fiber':0.22,'uniform_radiance_fraction':float((np.sin(np.arctan(12.5/300))/0.22)**2),'assumption':'Ideal f_col=300 mm, 25 mm pupil; uniform radiance inside the fiber NA cone. Not an explicit collimator/fiber coupling trace.'},'loss_table':'five_fiber_preview/loss_by_fiber_order_wavelength.csv','elapsed_postprocess_seconds':time.time()-t}
(OUT/'five_fiber_preview'/'summary.json').write_text(json.dumps(rep,indent=2),encoding='utf8');print(json.dumps(rep,indent=2),flush=True)
