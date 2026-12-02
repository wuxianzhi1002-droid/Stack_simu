from pathlib import Path
import argparse,csv,json,time
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd(); E=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor'; RAW=E/'raw'; CAL=E/'calibration'; FIG=E/'figures'; CP=E/'checkpoints'
NX,NY=1792,3584; PITCH=.0135; BIN=.01; NPIX=NX*NY; NBIN=40000; FLAT_SOURCE=1e-12

def extract(frame_path,flat_path,tag):
 t0=time.time(); science=np.load(frame_path)['expected_electrons'].astype(np.float32).ravel(); flat=np.load(flat_path)['fiber_expected_electrons'].astype(np.float32).reshape(5,NPIX); c=np.load(CAL/'dense_track_calibration_v1.npz')
 y=np.zeros((5,NBIN),np.float64); A=np.zeros((5,5,NBIN),np.float64); coverage=np.zeros((5,NBIN),np.int32)
 for g,(m,fi0) in enumerate(zip(c['orders'],c['fiber_ids'])):
  fi=int(fi0)-1; nodes=c['wavelength_nodes_nm'][g].astype(float); uv=c['centroid_uv_mm'][g].astype(float); cov=c['covariance_uv_mm2'][g].astype(float); valid=c['valid'][g]
  ys=np.zeros(NBIN,np.float64); am=np.zeros((5,NBIN),np.float64); pc=np.zeros(NBIN,np.int32)
  for j in range(len(nodes)-1):
   if not(valid[j] and valid[j+1]): continue
   p0=uv[j]; p1=uv[j+1]; d=p1-p0; L2=float(d@d)
   if L2<=0 or not np.isfinite(L2): continue
   normal=np.array([-d[1],d[0]])/np.sqrt(L2); C=.5*(cov[j]+cov[j+1]); sig=np.sqrt(max(0.,float(normal@C@normal))); radius=max(1.5*PITCH,3*sig+PITCH); margin=radius/PITCH+2
   x0=p0[0]/PITCH+NX/2; y0=p0[1]/PITCH+NY/2; x1=p1[0]/PITCH+NX/2; y1=p1[1]/PITCH+NY/2
   xa=max(0,int(np.floor(min(x0,x1)-margin))); xb=min(NX,int(np.ceil(max(x0,x1)+margin))+1); ya=max(0,int(np.floor(min(y0,y1)-margin))); yb=min(NY,int(np.ceil(max(y0,y1)+margin))+1)
   if xa>=xb or ya>=yb: continue
   yy,xx=np.mgrid[ya:yb,xa:xb]; pu=(xx+.5-NX/2)*PITCH; pv=(yy+.5-NY/2)*PITCH; qx=pu-p0[0]; qy=pv-p0[1]; t=(qx*d[0]+qy*d[1])/L2; perp=np.abs(qx*normal[0]+qy*normal[1]); keep=(t>=0)&(t<1)&(perp<=radius)
   if not keep.any(): continue
   lam=nodes[j]+t*(nodes[j+1]-nodes[j]); bi=np.floor((lam-200)/BIN).astype(np.int32); keep &= (bi>=0)&(bi<NBIN)
   if not keep.any(): continue
   ids=(yy*NX+xx)[keep].astype(np.int64); bins=bi[keep]; ys+=np.bincount(bins,weights=science[ids],minlength=NBIN); pc+=np.bincount(bins,minlength=NBIN).astype(np.int32)
   for src in range(5): am[src]+=np.bincount(bins,weights=flat[src,ids],minlength=NBIN)
  y[fi]+=ys; A[fi]+=am; coverage[fi]+=pc
 # Batch solve each lambda-bin 5x5 mixing matrix. Ill-conditioned or incomplete bins remain invalid.
 mats=np.moveaxis(A,2,0); rhs=np.moveaxis(y,1,0); flat_sum=mats.sum(axis=2); active=np.all(flat_sum>0,axis=1)&np.all(coverage>0,axis=0)
 cond=np.full(NBIN,np.inf); solution=np.full((NBIN,5),np.nan); active_ids=np.flatnonzero(active)
 if len(active_ids):
  cond[active_ids]=np.linalg.cond(mats[active_ids]); solvable=active_ids[np.isfinite(cond[active_ids])&(cond[active_ids]<1e12)]; good=solvable[cond[solvable]<1e6]; stable=solvable[cond[solvable]<1e3]
  if len(solvable): solution[solvable]=np.linalg.solve(mats[solvable],rhs[solvable])
 else: good=np.array([],dtype=int); solvable=np.array([],dtype=int); stable=np.array([],dtype=int)
 validbin=np.zeros(NBIN,bool); validbin[good]=True; stablebin=np.zeros(NBIN,bool); stablebin[stable]=True; solvedbin=np.zeros(NBIN,bool); solvedbin[solvable]=True; psd=solution*FLAT_SOURCE
 stats=[]; outputs=[]
 for fi in range(5):
  path=CAL/f'extracted_fiber{fi+1}_{tag}.csv'
  with path.open('w',encoding='utf-8',newline='') as f:
   w=csv.writer(f);w.writerow(['lambda_nm','spectral_power_density_W_per_nm','power_per_bin_W','valid_flag','diagnostic_stability_flag','science_expected_electrons_channel','flat_response_diagonal_expected_electrons','mixing_condition_number','geometric_pixel_membership_count'])
   for b in range(NBIN): w.writerow([200+(b+.5)*BIN,'' if not np.isfinite(psd[b,fi]) else f'{psd[b,fi]:.12g}','' if not np.isfinite(psd[b,fi]) else f'{psd[b,fi]*BIN:.12g}',int(validbin[b]),int(stablebin[b]),f'{rhs[b,fi]:.9g}',f'{mats[b,fi,fi]:.9g}',f'{cond[b]:.9g}' if np.isfinite(cond[b]) else '',int(coverage[fi,b])])
  goodf=validbin&np.isfinite(psd[:,fi]); solvedf=solvedbin&np.isfinite(psd[:,fi]); stablef=stablebin&np.isfinite(psd[:,fi]); stats.append({'fiber_id':fi+1,'valid_bins_main_1e6':int(goodf.sum()),'diagnostic_stable_bins_1e3':int(stablef.sum()),'diagnostic_solved_bins':int(solvedf.sum()),'total_bins':NBIN,'coverage_fraction_main':float(goodf.mean()),'median_valid_recovered_PSD_W_per_nm':float(np.median(psd[goodf,fi])) if goodf.any() else None,'integrated_valid_recovered_power_W':float(np.nansum(np.where(goodf,psd[:,fi],np.nan))*BIN),'negative_solved_bins':int(np.sum(solvedf&(psd[:,fi]<0))),'output_csv':str(path.relative_to(ROOT))})
  outputs.append(psd[:,fi])
 lam=200+(np.arange(NBIN)+.5)*BIN
 fig,axs=plt.subplots(5,1,figsize=(13,12),sharex=True)
 for fi in range(5): axs[fi].plot(lam[solvedbin],psd[solvedbin,fi]/1e-12,lw=.5);axs[fi].set_ylabel(f'Fiber {fi+1}\n10^-12 W/nm')
 axs[-1].set_xlabel('Wavelength (nm)');fig.suptitle(f'Flat-matrix blind extraction: {tag}');fig.tight_layout();fig.savefig(FIG/f'extracted_{tag}_five_panel.png',dpi=160);plt.close(fig)
 fig,ax=plt.subplots(figsize=(12,5))
 for fi in range(5): ax.plot(lam[solvedbin],psd[solvedbin,fi]/1e-12,lw=.5,label=f'Fiber {fi+1}')
 ax.set_xlabel('Wavelength (nm)');ax.set_ylabel('Recovered PSD (1e-12 W/nm)');ax.legend();ax.set_title(f'Blind extraction overlay: {tag}');fig.tight_layout();fig.savefig(FIG/f'extracted_{tag}_overlay.png',dpi=160);plt.close(fig)
 summary={'task_id':'TASK_OPTILAND_FIVE_FIBER_SPECTRUM_20261110_04','tag':tag,'status':'EXTRACTION_MATRIX_SOLVED' if len(good) else 'INCONCLUSIVE_SINGULAR_RESPONSE','science_frame':str(frame_path.relative_to(ROOT)),'independent_flat':str(flat_path.relative_to(ROOT)),'calibration':'17-node geometric centroid tracks; independent single-fiber flat responses form wavelength-bin mixing matrix','science_extractor_input':'simultaneous total expected-electron CCD frame only','bin_width_nm':BIN,'active_bins':int(active.sum()),'valid_bins_after_condition_gate_1e6':int(len(good)),'diagnostic_stable_bins_1e3':int(len(stable)),'diagnostic_solved_bins':int(len(solvable)),'main_condition_threshold':1e6,'diagnostic_stability_threshold':1e3,'condition_number_percentiles':np.quantile(cond[np.isfinite(cond)], [0,.5,.9,.99,1]).tolist() if np.isfinite(cond).any() else [],'negative_solved_bins_by_fiber':[int(np.sum(np.isfinite(psd[:,i])&(psd[:,i]<0))) for i in range(5)],'main_invalid_bin_count':int(NBIN-len(good)),'fibers':stats,'limitations':['Uses a geometric pixel-track aperture without diffraction PSF.','Flat response matrix inherits the 0.005 nm independent-flat spectral sampling.','extractor calibration code does not read the science input spectrum or individual science frames.'],'elapsed_s':time.time()-t0}
 np.savez_compressed(CAL/f'response_matrix_{tag}_v1.npz',mixing_matrix_electrons_per_W_per_nm=(A/FLAT_SOURCE).astype(np.float32),science_channel_electrons=y.astype(np.float32),condition_number=cond.astype(np.float32),recovered_psd_W_per_nm=psd.astype(np.float32),valid_flag=validbin,coverage=coverage)
 (CP/f'extraction_{tag}_v3.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False));return summary
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--science',required=True);ap.add_argument('--flat',required=True);ap.add_argument('--tag',required=True);a=ap.parse_args();extract(ROOT/a.science,ROOT/a.flat,a.tag)
