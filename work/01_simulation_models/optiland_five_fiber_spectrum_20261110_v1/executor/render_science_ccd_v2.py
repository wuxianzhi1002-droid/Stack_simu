from pathlib import Path
import json, hashlib, math, time
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd(); OUT=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor'; RAW=OUT/'raw'; CP=OUT/'checkpoints'; FIG=OUT/'figures'; CAL=OUT/'calibration'
BASE=json.loads((ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/dispatch/frozen_baseline_v1.json').read_text(encoding='utf-8'))
D=BASE['detector']; nx,ny=map(int,D['pixels']); pitch=float(D['pixel_um'])/1000; NPIX=nx*ny
S0=float(BASE['source_power']['S0_per_full_fiber_W_per_nm']); acc=float(BASE['source_power']['entrance_acceptance_factor_estimate']); QE=.8
def eta(w): return .25*(1+.20*np.cos(2*np.pi*(w-200)/400))
def render(step,tag,response=True,source_psd=None):
 source=S0 if source_psd is None else float(source_psd)
 t0=time.time(); imgs=np.zeros((5,NPIX),np.float64); imgs_e=np.zeros((5,NPIX),np.float64); total_bins=0; sums=np.zeros((5,4),np.float64); losses={'outside':0,'preccd':0,'prism_return':0,'nonalive':0}
 import csv
 with (CAL/'wavelength_solution_9train_8holdout_v1.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
 byorder={int(r['order']):r for r in rows if int(r['fiber_id'])==1}; ranges={m:(float(r['lambda_lo_nm']),float(r['lambda_hi_nm'])) for m,r in byorder.items()}; orders=sorted(ranges)
 for oi,m in enumerate(orders,1):
  lo,hi=ranges[m]; count=int(math.ceil((hi-lo)/step)); edges=np.linspace(lo,hi,count+1); centers=(edges[:-1]+edges[1:])/2; widths=np.diff(edges); total_bins+=count
  z=np.load(RAW/f'native_kernel_m{m:03d}_v2.npz',mmap_mode='r'); nodes=z['wavelength_nm']; uv=z['ccd_uv_mm']; wgt=z['weight_by_surface'][:,:,-1]; inside=z['ccd_inside']; pre=z['preccd_obstruction']; ret=z['return_prism']; fib=z['fiber_id']
  for chunk0 in range(0,count,128):
   chunk1=min(count,chunk0+128); cc=centers[chunk0:chunk1]; wwavelength=widths[chunk0:chunk1]
   k=np.clip(np.searchsorted(nodes,cc,side='right')-1,0,len(nodes)-2); frac=((cc-nodes[k])/(nodes[k+1]-nodes[k])).astype(np.float32)
   for fi in range(1,6):
    rid=np.flatnonzero(fib==fi); rr=rid[None,:]; kk=k[:,None]; ff=frac[:,None]
    uu=uv[kk,rr,0]*(1-ff)+uv[kk+1,rr,0]*ff; vv=uv[kk,rr,1]*(1-ff)+uv[kk+1,rr,1]*ff
    w0=wgt[kk,rr]; w1=wgt[kk+1,rr]; rayw=w0*(1-ff)+w1*ff
    good=(w0>0)&(w1>0)&inside[kk,rr]&inside[kk+1,rr]&(~pre[kk,rr])&(~pre[kk+1,rr])&(~ret[kk,rr])&(~ret[kk+1,rr])
    ix=np.floor(uu/pitch+nx/2).astype(np.int32); iy=np.floor(vv/pitch+ny/2).astype(np.int32); good &= (ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
    losses['nonalive']+=int((w0<=0).sum()+(w1<=0).sum());losses['outside']+=int((~inside[kk,rr]).sum());losses['preccd']+=int(pre[kk,rr].sum());losses['prism_return']+=int(ret[kk,rr].sum())
    px=(iy.astype(np.int64)*nx+ix).ravel(); lam=np.broadcast_to(cc[:,None],uu.shape).ravel(); dw=np.broadcast_to(wwavelength[:,None],uu.shape).ravel(); wg=rayw.ravel(); ok=good.ravel()
    power=source*acc*dw*wg
    imgs[fi-1]+=np.bincount(px[ok],weights=power[ok],minlength=NPIX)
    if response:
     eweight=power*eta(lam)*QE*.1/(6.62607015e-34*2.99792458e8/(lam*1e-9));imgs_e[fi-1]+=np.bincount(px[ok],weights=eweight[ok],minlength=NPIX)
    sums[fi-1,0]+=float(power[ok].sum());sums[fi-1,1]+=int(ok.sum());sums[fi-1,2]+=len(cc)*len(rid);sums[fi-1,3]+=float(wwavelength.sum())
  if oi%10==0 or oi==len(orders): print(json.dumps({'event':'render_progress','tag':tag,'orders_done':oi,'total_orders':len(orders),'bins':total_bins,'elapsed_s':round(time.time()-t0,1)}),flush=True)
  z.close()
 summed=imgs.sum(0).reshape(ny,nx); e_sum=imgs_e.sum(0).reshape(ny,nx)
 np.savez_compressed(RAW/f'ccd_{tag}_five_fiber_contributions.npz',fiber_contribution_W_per_pixel=imgs.reshape(5,ny,nx).astype(np.float32),summed_W_per_pixel=summed.astype(np.float32),fiber_expected_electrons=imgs_e.reshape(5,ny,nx).astype(np.float32),summed_expected_electrons=e_sum.astype(np.float32),source_psd_W_per_nm=np.array(S0),entrance_factor=np.array(acc),step_nm=np.array(step),orders=np.array(orders))
 np.savez_compressed(RAW/f'ccd_{tag}_simultaneous_frame.npz',expected_electrons=e_sum.astype(np.float32),expected_ADU=((e_sum+.02*.1)/2+100).astype(np.float32),geometric_W_per_pixel=summed.astype(np.float32),eta_applied=np.array(response),QE=np.array(QE if response else 1.),bias_ADU=np.array(100.),dark_e_per_pixel_s=np.array(.02),read_noise_e_rms_parameter_only=np.array(3.))
 fig,ax=plt.subplots(figsize=(12,7));im=ax.imshow(np.log10(np.maximum(summed,1e-30)),origin='lower',aspect='auto',cmap='magma');ax.set_title(f'{tag}: five-fiber geometric CCD, log10(W/pixel), step<={step:g} nm');ax.set_xlabel('CCD pixel X');ax.set_ylabel('CCD pixel Y');fig.colorbar(im,ax=ax,label='log10 W/pixel');fig.tight_layout();fig.savefig(FIG/f'ccd_{tag}_five_fiber_log.png',dpi=160);plt.close(fig)
 fig,axs=plt.subplots(5,1,figsize=(12,12),sharex=True,sharey=True)
 for j,ax in enumerate(axs): ax.imshow(np.log10(np.maximum(imgs[j].reshape(ny,nx),1e-30)),origin='lower',aspect='auto',cmap='magma');ax.set_ylabel(f'Fiber {j+1}')
 axs[-1].set_xlabel('CCD pixel X');fig.suptitle(f'{tag}: individual fiber geometric contributions');fig.tight_layout();fig.savefig(FIG/f'ccd_{tag}_individual_fibers_log.png',dpi=160);plt.close(fig)
 summary={'task_id':BASE['task_id'],'tag':tag,'status':'CCD_RENDER_COMPLETE','wavelength_step_max_nm':step,'orders':len(orders),'bins':total_bins,'detector_shape':[ny,nx],'pixel_um':D['pixel_um'],'source_psd_W_per_nm_per_fiber':source,'entrance_acceptance_factor_applied_once':acc,'conditional_rays_per_fiber_per_order':1536,'source_unaccepted_integrated_power_per_fiber_W':source*400,'entrance_accepted_input_power_per_fiber_W':source*acc*400,'geometric_received_W_by_fiber':sums[:,0].tolist(),'accepted_ray_samples_by_fiber':sums[:,1].tolist(),'interpolated_ray_samples_by_fiber':sums[:,2].tolist(),'conditional_inside_efficiency_by_fiber':(sums[:,1]/np.maximum(sums[:,2],1)).tolist(),'diagnostic_state_occurrences':losses,'elapsed_s':time.time()-t0,'artifacts':[str((RAW/f'ccd_{tag}_five_fiber_contributions.npz').relative_to(ROOT)),str((RAW/f'ccd_{tag}_simultaneous_frame.npz').relative_to(ROOT)),str((FIG/f'ccd_{tag}_five_fiber_log.png').relative_to(ROOT)),str((FIG/f'ccd_{tag}_individual_fibers_log.png').relative_to(ROOT))]}
 (CP/f'ccd_render_{tag}.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps({'event':'render_done','summary':summary},ensure_ascii=False),flush=True);return summary
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--step',type=float,default=.005);ap.add_argument('--tag',default='coarse005');ap.add_argument('--no-response',action='store_true');ap.add_argument('--source-psd',type=float,default=None);a=ap.parse_args();render(a.step,a.tag,not a.no_response,a.source_psd)
