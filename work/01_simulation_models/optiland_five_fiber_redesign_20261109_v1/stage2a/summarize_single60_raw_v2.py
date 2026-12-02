from pathlib import Path
import sys,json,hashlib,math,time
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd();OUT=ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a';OLD=ROOT/'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1';REVIEW=ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/review'
sys.path.insert(0,str(REVIEW));import audit_physical_prism_preflight_v1 as shared
sys.path.insert(0,str(OLD));import run_stage1 as base
sys.path.insert(0,str(OUT));import run_native_prism_screen as v1
up=base.cm.upstream;P,DP,MAT,MAPPING,IV=up.load_inputs();F=up.build_frames(MAPPING,DP);faces,cam,D,Q,out,newref=v1.variant('single60',None)
CFG=json.loads((OUT/'effective_config_v2.json').read_text(encoding='utf8'));orders=[44,45,46,66,90,131];datasets={};rows=[];allkeys=[];totalrays=0;totalweighted=[]
def segment(p0,d0,p1,center,normal,main,cross,half):
 den=d0@normal;num=(center-p0)@normal;t=np.full(len(den),np.nan);ok=np.abs(den)>1e-12;t[ok]=num[ok]/den[ok];length=np.linalg.norm(p1-p0,axis=1);event=(t>1e-6)&(t<length-1e-5)&ok;point=p0+np.nan_to_num(t)[:,None]*d0;du=(point-center)@main;dv=(point-center)@cross;event&=(np.abs(du)<=half)&(np.abs(dv)<=half);return event
center=np.asarray(D['center_design_mm'],float);normal=shared.unit(D['normal_design']);main=shared.unit(D['main_axis_design']);cross=shared.unit(D['cross_axis_design'])
for m in orders:
 p=OUT/'raw'/f'single60_m{m:03d}_native.npz';z=np.load(p);datasets[m]=z;n=len(z['ray_id']);totalrays+=n
 pos=np.asarray(z['stage_position_design_mm']);dire=np.asarray(z['stage_direction_design_lmn']);alive=np.asarray(z['stage_alive']);w=np.asarray(z['conditional_ray_weight'],float)/9.;u,v=np.asarray(z['ccd_uv_mm']).T;ix=np.asarray(z['ccd_ix4096']);iy=np.asarray(z['ccd_iy4096']);inside4096=np.asarray(z['ccd_inside4096']);inside2048=np.asarray(z['ccd_inside2048']);
 obs4096=np.zeros(n,bool);obs2048=np.zeros(n,bool);forward=[];prism_return=[]
 for seg in range(pos.shape[1]-1):
  p0=pos[:,seg];p1=pos[:,seg+1];d0=dire[:,seg];fwd=np.sum((p1-p0)*d0,axis=1)>1e-7;good=alive[:,seg]&fwd;forward.append((p1-p0)*d0)
  if seg<pos.shape[1]-2:
   obs4096 |= segment(p0,d0,p1,center,normal,main,cross,27.648)&good
   obs2048 |= segment(p0,d0,p1,center,normal,main,cross,13.824)&good
  for fi,(fh,fc,entry) in enumerate(faces):
   den=d0@fh;num=(fc-p0)@fh;t=np.full(n,np.nan);valid=np.abs(den)>1e-12;t[valid]=num[valid]/den[valid];length=np.linalg.norm(p1-p0,axis=1);hit=(t>1e-5)&(t<length-1e-5)&valid&good;point=p0+np.nan_to_num(t)[:,None]*d0;fu,fv,_,_=up.face_frame(fh,F['main'],F['H']);delta=point-fc;hit&=(np.abs(delta@fu)<=25)&(np.abs(delta@fv)<=20)
   if hit.any():prism_return.append({'segment':seg,'face':fi,'count':int(hit.sum())})
 valid4096=alive[:,-2]&inside4096&~obs4096;valid2048=alive[:,-2]&inside2048&~obs2048
 weighted_obs4096=float(np.sum(w*obs4096));weighted_obs2048=float(np.sum(w*obs2048));weighted_valid4096=float(np.sum(w*valid4096));weighted_valid2048=float(np.sum(w*valid2048))
 group=((np.asarray(z['fiber_id'],int)-1)*88+(m-44));pix=ix.astype(np.int64)+4096*iy.astype(np.int64);keys=np.unique(pix[valid4096]*440+group[valid4096]);allkeys.append(keys)
 rows.append({'order':m,'wavelength_range_nm':[float(np.min(z['wavelengths_nm'])),float(np.max(z['wavelengths_nm']))],'rays':n,'surface_alive_fraction':np.mean(alive,axis=0).tolist(),'4096_pre_oap_ccd_block_count':int(obs4096.sum()),'4096_pre_oap_ccd_block_fraction_of_all_rays':float(obs4096.mean()),'4096_pre_oap_ccd_block_fraction_weighted_conditional_mean9':weighted_obs4096,'2048_pre_oap_ccd_block_count':int(obs2048.sum()),'2048_pre_oap_ccd_block_fraction_weighted_conditional_mean9':weighted_obs2048,'valid_detector_rays_4096_after_block':int(valid4096.sum()),'valid_detector_rays_2048_after_block':int(valid2048.sum()),'valid_conditional_weighted_4096_mean9':weighted_valid4096,'valid_conditional_weighted_2048_mean9':weighted_valid2048,'ccd_uv_bounds_mm':[float(np.nanmin(u)),float(np.nanmax(u)),float(np.nanmin(v)),float(np.nanmax(v))],'unexpected_prism_reintersections':prism_return,'repaired_source_sidecar':f'raw/single60_m{m:03d}_source_index_repair_v2.npz'})
# Distinct fiber/order union supports over selected sampled wavelengths; count same-pixel support across groups.
keys=np.unique(np.concatenate(allkeys));pix=keys//440;group=keys%440;starts=np.r_[0,np.flatnonzero(pix[1:]!=pix[:-1])+1];ends=np.r_[starts[1:],len(keys)];paircounts={};wit=[]
for a,b in zip(starts,ends):
 ids=group[a:b]
 if len(ids)>1:
  for i in range(len(ids)):
   for j in range(i+1,len(ids)):
    pair=(int(ids[i]),int(ids[j]));paircounts[pair]=paircounts.get(pair,0)+1
  if len(wit)<100:wit.append({'pixel_id':int(pix[a]),'ix':int(pix[a]%4096),'iy':int(pix[a]//4096),'groups':ids.astype(int).tolist()})
pairs=sorted(paircounts.items(),key=lambda x:-x[1]);pairrows=[]
for (a,b),cnt in pairs:
 pairrows.append({'fiber_a':a//88+1,'order_a':a%88+44,'fiber_b':b//88+1,'order_b':b%88+44,'shared_pixels':cnt})
# Re-identify exact first sampled-ray witness for the top 25 distinct group pairs.
witnesses=[]
for (ga,gb),cnt in pairs[:25]:
 pixlist=np.intersect1d(np.unique((np.asarray(datasets[ga%88+44]['ccd_ix4096'],int)+4096*np.asarray(datasets[ga%88+44]['ccd_iy4096'],int))[((np.asarray(datasets[ga%88+44]['fiber_id'],int)-1)==ga//88)&np.asarray(datasets[ga%88+44]['stage_alive'])[:,-2]&np.asarray(datasets[ga%88+44]['ccd_inside4096'])]),np.unique((np.asarray(datasets[gb%88+44]['ccd_ix4096'],int)+4096*np.asarray(datasets[gb%88+44]['ccd_iy4096'],int))[((np.asarray(datasets[gb%88+44]['fiber_id'],int)-1)==gb//88)&np.asarray(datasets[gb%88+44]['stage_alive'])[:,-2]&np.asarray(datasets[gb%88+44]['ccd_inside4096'])]))
 if len(pixlist):
  target=int(pixlist[0]);rays=[]
  for g in (ga,gb):
   mm=g%88+44;zz=datasets[mm];pp=np.asarray(zz['ccd_ix4096'],int)+4096*np.asarray(zz['ccd_iy4096'],int);sel=((np.asarray(zz['fiber_id'],int)-1)==g//88)&(pp==target)&np.asarray(zz['stage_alive'])[:,-2]&np.asarray(zz['ccd_inside4096']);ids=np.flatnonzero(sel)
   if len(ids):
    i=int(ids[0]);rays.append({'fiber_id':int(zz['fiber_id'][i]),'order':mm,'ray_id':int(zz['ray_id'][i]),'lambda_index':int(zz['lambda_index'][i]),'wavelength_nm':float(zz['ray_wavelength_nm'][i]),'core_index_stored_raw':int(zz['core_index'][i]),'pupil_index':int(zz['pupil_index'][i]),'ccd_uv_mm':np.asarray(zz['ccd_uv_mm'][i]).tolist(),'source_lmn_design':np.asarray(zz['source_lmn_design'][i]).tolist()})
  if len(rays)==2:witnesses.append({'pixel_id':target,'ix':target%4096,'iy':target//4096,'group_a':ga,'group_b':gb,'shared_pixels_in_selected_support':cnt,'rays':rays})
# Make a review figure, sparse geometric hits only.
fig,axs=plt.subplots(2,3,figsize=(15,8),dpi=160,sharex=True,sharey=True);colors=plt.get_cmap('tab10')
for ax,m in zip(axs.ravel(),orders):
 z=datasets[m];uv=np.asarray(z['ccd_uv_mm']);fib=np.asarray(z['fiber_id']);ok=np.asarray(z['stage_alive'])[:,-2]&np.asarray(z['ccd_inside4096'])
 for f in range(1,6):
  sel=ok&(fib==f);ax.scatter(uv[sel,0],uv[sel,1],s=.18,alpha=.28,color=colors(f-1),label=f'F{f}',rasterized=True)
 ax.set_title(f'm={m}: 9 half-open λ nodes');ax.grid(alpha=.18);ax.set_aspect('equal',adjustable='box');ax.set_xlim(-27.648,27.648);ax.set_ylim(-27.648,27.648)
axs[-1,0].set_xlabel('CCD main u (mm)');axs[-1,1].set_xlabel('CCD main u (mm)');axs[-1,2].set_xlabel('CCD main u (mm)');axs[0,0].set_ylabel('CCD cross v (mm)');axs[1,0].set_ylabel('CCD cross v (mm)');axs[0,0].legend(fontsize=7,ncol=2);fig.suptitle('Single 60° minimum-deviation prism, sampled native rays (all six orders only)');fig.tight_layout();img=OUT/'figures'/'single60_sampled_native_hits.png';fig.savefig(img);plt.close(fig)
manifest=json.loads((OUT/'checkpoints'/'single60_execution_v1.json').read_text(encoding='utf8')); summary={'task_id':CFG['task_id'],'candidate':'single60_minimum_deviation_M0p1_p0p8','scope':'six sampled orders x nine half-open FSR nodes, finite 112 core and 40 pupil points; not 88-order validation','candidate_geometry':CFG['actual_native_geometry']['single60'],'native_rays':totalrays,'candidate_elapsed_from_v1_log_only':None,'NA_boundary':{'Mdu':.1,'Mdv':.1,'accepted_uniform_radiance_fraction':.1*.1*(12.5/math.sqrt(300**2+12.5**2)/.22)**2},'detector_obstruction_corrected':{'method':'only alive, forward-propagating segment rays are tested against finite CCD plane before modeled OAP/CCD sequence','4096_weighted_conditional_mean_by_order':[{'order':r['order'],'fraction':r['4096_pre_oap_ccd_block_fraction_weighted_conditional_mean9']} for r in rows],'2048_weighted_conditional_mean_by_order':[{'order':r['order'],'fraction':r['2048_pre_oap_ccd_block_fraction_weighted_conditional_mean9']} for r in rows]},'sampled_fiber_order_overlap':{'scope':'only six traced orders; all five fibers; 9 sampled wavelengths/order','overlapping_group_pairs':len(pairrows),'pairs':pairrows,'native_ray_witnesses':witnesses},'rows':rows,'raw_files':[{'path':x['path'],'sha256':x['sha256'],'bytes':x['bytes']} for x in manifest['raw_files']],'repair_manifest_path':'checkpoints/single60_source_repair_v2.json','figure':img.relative_to(ROOT).as_posix(),'failure':'at least one distinct fiber/order pair shares identical detector pixels, and 4096 CCD plane intercepts live rays before the OAP; candidate is rejected as a usable separated 5-fiber layout at these sampled conditions. 2048 has no pre-OAP intercept in this sample but has smaller detector active area and does not remove same-pixel collisions.'}
out=OUT/'checkpoints'/'single60_native_screen_v2.json';out.write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps({'task_id':summary['task_id'],'summary_path':str(out),'rays':totalrays,'overlapping_group_pairs':len(pairrows),'witnesses':len(witnesses),'obstruction4096_weighted':[r['4096_pre_oap_ccd_block_fraction_weighted_conditional_mean9'] for r in rows],'obstruction2048_weighted':[r['2048_pre_oap_ccd_block_fraction_weighted_conditional_mean9'] for r in rows],'figure':str(img)},indent=2))