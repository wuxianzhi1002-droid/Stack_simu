from pathlib import Path
import argparse,csv,json,time
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd(); E=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor'; RAW=E/'raw'; CAL=E/'calibration'; FIG=E/'figures'; CP=E/'checkpoints'
NX,NY=1792,3584; PITCH=.0135; BIN=.01; NPIX=NX*NY; NBIN=40000

def extract(frame_path,flat_path,tag):
 t0=time.time(); science=np.load(frame_path)['expected_electrons'].astype(np.float32).ravel(); flat=np.load(flat_path)['fiber_expected_electrons'].astype(np.float32); c=np.load(CAL/'dense_track_calibration_v1.npz'); curves=[]
 for g,(m,fi) in enumerate(zip(c['orders'],c['fiber_ids'])):
  nodes=c['wavelength_nodes_nm'][g].astype(float); uv=c['centroid_uv_mm'][g].astype(float); cov=c['covariance_uv_mm2'][g].astype(float); valid=c['valid'][g]
  sci=np.zeros(NBIN,np.float64); flt=np.zeros(NBIN,np.float64); pixcount=np.zeros(NBIN,np.int32)
  for j in range(len(nodes)-1):
   if not(valid[j] and valid[j+1]): continue
   a=uv[j]; b=uv[j+1]; d=b-a; L2=float(d@d)
   if L2<=0 or not np.isfinite(L2): continue
   normal=np.array([-d[1],d[0]])/np.sqrt(L2); C=.5*(cov[j]+cov[j+1]); sig=np.sqrt(max(0.,float(normal@C@normal)))
   radius=max(1.5*PITCH,3*sig+PITCH); margin=radius/PITCH+2
   x0=a[0]/PITCH+NX/2; y0=a[1]/PITCH+NY/2; x1=b[0]/PITCH+NX/2; y1=b[1]/PITCH+NY/2
   xa=max(0,int(np.floor(min(x0,x1)-margin))); xb=min(NX,int(np.ceil(max(x0,x1)+margin))+1); ya=max(0,int(np.floor(min(y0,y1)-margin))); yb=min(NY,int(np.ceil(max(y0,y1)+margin))+1)
   if xa>=xb or ya>=yb: continue
   yy,xx=np.mgrid[ya:yb,xa:xb]; pxu=(xx+.5-NX/2)*PITCH; pyv=(yy+.5-NY/2)*PITCH; qx=pxu-a[0]; qy=pyv-a[1]
   t=(qx*d[0]+qy*d[1])/L2; perp=np.abs(qx*normal[0]+qy*normal[1]); keep=(t>=0)&(t<1)&(perp<=radius)
   if not keep.any(): continue
   lam=nodes[j]+t*(nodes[j+1]-nodes[j]); bi=np.floor((lam-200)/BIN).astype(np.int32); keep &= (bi>=0)&(bi<NBIN)
   if not keep.any(): continue
   ids=(yy*NX+xx)[keep].astype(np.int64); bins=bi[keep]; sci[bins]+=science[ids]; flt[bins]+=flat[int(fi)-1].ravel()[ids]; pixcount[bins]+=1
  curves.append({'order':int(m),'fiber_id':int(fi),'sci_e':sci,'flat_e':flt,'pixel_membership_count':pixcount})
 # stitch assigned FSRs; every wavelength is in exactly one half-open order by frozen intervals.
 output=[]; stats=[]; flat_source=1e-12
 for fi in range(1,6):
  psd=np.full(NBIN,np.nan); validbin=np.zeros(NBIN,bool); fe=np.zeros(NBIN); se=np.zeros(NBIN); pc=np.zeros(NBIN,np.int32)
  for q in curves:
   if q['fiber_id']!=fi: continue
   ids=np.flatnonzero(q['flat_e']>0); missing=(ids[validbin[ids]])
   if len(missing): raise RuntimeError(f'overlapping order intervals for fiber {fi} bins {missing[:5]}')
   fe[ids]=q['flat_e'][ids];se[ids]=q['sci_e'][ids];pc[ids]=q['pixel_membership_count'][ids];validbin[ids]=True
  psd[validbin]=se[validbin]/fe[validbin]*flat_source
  path=E/'calibration'/f'wavelength_solution_9train_8holdout_v1.csv'
  hold={}
  with path.open(encoding='utf-8-sig',newline='') as f:
   for r in csv.DictReader(f): hold[(int(r['order']),int(r['fiber_id']))]=float(r['heldout_anchor_lambda_max_abs_milli_nm'])/1000
  holdcurve=np.full(NBIN,np.nan)
  for q in curves:
   if q['fiber_id']!=fi: continue
   ids=np.flatnonzero(q['flat_e']>0); lo,hi=200+ids[0]*BIN,200+(ids[-1]+1)*BIN; ib=np.arange(NBIN); mask=(ib>=ids[0])&(ib<=ids[-1]); holdcurve[mask]=hold.get((q['order'],fi),np.nan)
  out=E/'calibration'/f'extracted_fiber{fi}_{tag}.csv'
  with out.open('w',encoding='utf-8',newline='') as f:
   w=csv.writer(f);w.writerow(['lambda_nm','spectral_power_density_W_per_nm','power_per_bin_W','valid_flag','science_expected_electrons','independent_flat_expected_electrons','geometric_pixel_membership_count','wavelength_holdout_max_abs_error_nm'])
   for i in range(NBIN):w.writerow([200+(i+.5)*BIN,'' if not validbin[i] else f'{psd[i]:.12g}', '' if not validbin[i] else f'{psd[i]*BIN:.12g}',int(validbin[i]),f'{se[i]:.9g}',f'{fe[i]:.9g}',int(pc[i]),'' if not np.isfinite(holdcurve[i]) else f'{holdcurve[i]:.9g}'])
  good=validbin&np.isfinite(psd); err=psd[good]/flat_source-1 if good.any() else np.array([]); stats.append({'fiber_id':fi,'valid_bins':int(good.sum()),'total_bins':NBIN,'coverage_fraction':float(good.mean()),'recovered_median_over_flat':float(np.median(psd[good]/flat_source)) if good.any() else None,'recovered_mean_over_flat':float(np.mean(psd[good]/flat_source)) if good.any() else None,'rms_relative_error_vs_uniform_flat':float(np.sqrt(np.mean(err**2))) if len(err) else None,'max_abs_relative_error_vs_uniform_flat':float(np.max(np.abs(err))) if len(err) else None,'integrated_recovered_power_W':float(np.nansum(psd)*BIN),'output_csv':str(out.relative_to(ROOT))})
  output.append((fi,psd,validbin))
 fig,axs=plt.subplots(5,1,figsize=(13,12),sharex=True)
 for fi,psd,mask in output: axs[fi-1].plot(np.arange(NBIN)[mask]*BIN+200.005,psd[mask]/flat_source,lw=.5);axs[fi-1].axhline(1,color='k',lw=.5);axs[fi-1].set_ylabel(f'Fiber {fi}\nratio')
 axs[-1].set_xlabel('Wavelength (nm)');fig.suptitle(f'Blind extraction from simultaneous CCD: {tag}');fig.tight_layout();fig.savefig(FIG/f'extracted_{tag}_five_panel.png',dpi=160);plt.close(fig)
 fig,ax=plt.subplots(figsize=(12,5))
 for fi,psd,mask in output: ax.plot(np.arange(NBIN)[mask]*BIN+200.005,psd[mask]/flat_source,lw=.5,label=f'Fiber {fi}')
 ax.axhline(1,color='k',lw=.7);ax.set_xlabel('Wavelength (nm)');ax.set_ylabel('Recovered / flat input');ax.legend();ax.set_title(f'Blind extraction overlay: {tag}');fig.tight_layout();fig.savefig(FIG/f'extracted_{tag}_overlay.png',dpi=160);plt.close(fig)
 summary={'task_id':'TASK_OPTILAND_FIVE_FIBER_SPECTRUM_20261110_04','tag':tag,'status':'EXTRACTION_COMPLETE','science_frame':str(frame_path.relative_to(ROOT)),'flat_frame':str(flat_path.relative_to(ROOT)),'calibration':'dense geometric centroid tracks plus independent flat contribution frames','extractor_reads_science_contribution_frames':False,'extractor_reads_science_ray_tags':False,'bin_width_nm':BIN,'fibers':stats,'limitations':['Pixel-aperture track assignment is geometric, not PSF-aware.','Flat correction removes per-channel geometric response but not unknown cross-fiber contamination.','Errors are evaluated against the known synthetic flat only after extraction.'],'elapsed_s':time.time()-t0}
 (CP/f'extraction_{tag}.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False));return summary
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--science',required=True);ap.add_argument('--flat',required=True);ap.add_argument('--tag',required=True);a=ap.parse_args();extract(ROOT/a.science,ROOT/a.flat,a.tag)
