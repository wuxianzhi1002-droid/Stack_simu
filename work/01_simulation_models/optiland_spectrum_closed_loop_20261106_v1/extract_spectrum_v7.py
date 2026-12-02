"""Blind flux-conserving CCD extraction from arrays, calibration and flat response.

This module never reads science truth, line labels, or ray wavelength tags.
"""
import json
from pathlib import Path
import numpy as np
def _design(xy,origin,scale,terms):
 q=(np.asarray(xy,float)-np.asarray(origin,float))/np.asarray(scale,float);return np.column_stack([q[:,0]**i*q[:,1]**j for i,j in terms])
def _lambda_xy(xy,mp):
 terms=[tuple(t) for t in mp["terms"]];return _design(xy,mp["origin"],mp["scale"],terms)@np.asarray(mp["coef"],float)*float(mp["lambda_scale"])+float(mp["lambda_center"])
def _cdf(edges,vals):
 a,b,c=np.sort(np.asarray(vals,float),axis=1).T;e=np.asarray(edges,float);out=np.zeros_like(e);out[e>=c[:,None]]=1.0
 den1=(b-a)*(c-a);m=(e>=a[:,None])&(e<b[:,None])&(den1[:,None]>0);out[m]=(e[m]-np.broadcast_to(a[:,None],e.shape)[m])**2/np.broadcast_to(den1[:,None],e.shape)[m]
 den2=(c-a)*(c-b);m=(e>=b[:,None])&(e<c[:,None])&(den2[:,None]>0);aa=np.broadcast_to((c-a)[:,None],e.shape);bb=np.broadcast_to((c-b)[:,None],e.shape);cc=np.broadcast_to(c[:,None],e.shape);out[m]=1-(cc[m]-e[m])**2/(aa[m]*bb[m])
 return np.clip(out,0,1)
def build_sparse_transfer(calibration_path,settings):
 """Convert each uniquely owned CCD pixel area to local wavelength-bin fractions."""
 z=np.load(calibration_path);owner=z["order_owner"].astype(np.int16);sol=json.loads(Path(settings["wavelength_solution_path"]).read_text(encoding="utf-8"));N=int(settings["pixel_count"]);pitch=float(settings["pixel_pitch_mm"]);lo=float(settings["lambda_min_nm"]);step=float(settings["delta_lambda_nm"]);nb=int(settings["n_lambda_bins"]);half=pitch/2
 active=np.flatnonzero(owner.ravel()>=0);o_all=owner.ravel()[active];sort=np.argsort(o_all,kind="stable");active=active[sort];o_all=o_all[sort];orders=sorted(map(int,sol));order_row={m:i for i,m in enumerate(orders)}
 rec_pix=[];rec_ord=[];rec_bin=[];rec_frac=[];under=np.zeros(N*N,float);over=np.zeros(N*N,float);mass=np.zeros(N*N,float);max_bins=0
 for m in orders:
  pix=active[o_all==m];mp=sol[str(m)];row=order_row[m]
  for st in range(0,len(pix),20000):
   ids=pix[st:st+20000];ix=ids%N;iy=ids//N;u=(ix-N/2+.5)*pitch;v=(iy-N/2+.5)*pitch
   xy=np.stack([np.column_stack([u-half,v-half]),np.column_stack([u+half,v-half]),np.column_stack([u+half,v+half]),np.column_stack([u-half,v+half])],axis=1).reshape(-1,2);l4=_lambda_xy(xy,mp).reshape(-1,4)
   # Each square pixel is split into two equal-area triangles.
   tri=np.stack([l4[:,[0,1,2]],l4[:,[0,2,3]]],axis=1).reshape(-1,3);tri_pix=np.repeat(ids,2);a,b,c=np.sort(tri,axis=1).T;k0=np.floor((a-lo)/step).astype(np.int64);k1=np.floor((c-lo)/step).astype(np.int64);counts=np.maximum(1,k1-k0+1);B=int(counts.max());max_bins=max(max_bins,B);jj=np.arange(B+1);edge_idx=k0[:,None]+jj[None,:];edges=lo+edge_idx*step;cdf=_cdf(edges,tri);frac=np.diff(cdf,axis=1)*.5;bin_idx=edge_idx[:,:-1];keep=(jj[None,:-1]<counts[:,None])&(frac>1e-15)&(bin_idx>=0)&(bin_idx<nb)
   rr,cc=np.nonzero(keep)
   if len(rr):rec_pix.append(tri_pix[rr].astype(np.uint32));rec_ord.append(np.full(len(rr),row,np.uint8));rec_bin.append(bin_idx[rr,cc].astype(np.int32));rec_frac.append(frac[rr,cc].astype(np.float64))
   under[ids]+=(_cdf(np.full((len(ids)*2,1),lo),tri)[:,0].reshape(-1,2).sum(axis=1)*.5)
   over[ids]+=(1-_cdf(np.full((len(ids)*2,1),lo+nb*step),tri)[:,0].reshape(-1,2).sum(axis=1)*.5)
   inrange_mass=np.sum(np.where((bin_idx>=0)&(bin_idx<nb),frac,0.0),axis=1);mass[ids]+=inrange_mass.reshape(-1,2).sum(axis=1)
 transfer={"pixel_id":np.concatenate(rec_pix),"order_row":np.concatenate(rec_ord),"bin_id":np.concatenate(rec_bin),"fraction":np.concatenate(rec_frac).astype(np.float64),"orders":np.asarray(orders,np.int16),"underflow_fraction":under.astype(np.float64),"overflow_fraction":over.astype(np.float64),"owner":owner}
 # Merge the two triangle contributions when they map the same detector pixel to the same wavelength bin.
 key=transfer["pixel_id"].astype(np.int64)*nb+transfer["bin_id"].astype(np.int64);order=np.argsort(key,kind="stable");ks=key[order];unique,starts=np.unique(ks,return_index=True);transfer["pixel_id"]=(unique//nb).astype(np.uint32);transfer["bin_id"]=(unique%nb).astype(np.int32);transfer["order_row"]=transfer["order_row"][order][starts];transfer["fraction"]=np.add.reduceat(transfer["fraction"][order],starts).astype(np.float64)
 transfer["inrange_fraction"]=np.bincount(transfer["pixel_id"].astype(np.int64),weights=transfer["fraction"],minlength=N*N).astype(np.float64)
 return transfer,{"transfer_nonzeros":int(len(transfer["pixel_id"])),"active_pixels":int(len(active)),"max_local_bin_span":int(max_bins),"inrange_fraction_min":float(transfer["inrange_fraction"][active].min()),"inrange_fraction_max":float(transfer["inrange_fraction"][active].max()),"mean_underflow_fraction":float(under[active].mean()),"mean_overflow_fraction":float(over[active].mean()),"outside_global_range_pixels":int(np.count_nonzero((under[active]+over[active])>1e-10))}
def rebin_by_order(frame_e,transfer,settings):
 frame=np.asarray(frame_e,float).ravel();nb=int(settings["n_lambda_bins"]);no=len(transfer["orders"]);ix=transfer["pixel_id"].astype(np.int64);w=frame[ix]*transfer["fraction"].astype(float);flat=np.bincount(transfer["order_row"].astype(np.int64)*nb+transfer["bin_id"],weights=w,minlength=no*nb);return flat.reshape(no,nb)
def variance_by_order(frame_e,calibration,settings,exposure_s=None):
 frame=np.asarray(frame_e,float).ravel();nb=int(settings["n_lambda_bins"]);no=len(calibration["orders"]);pid=calibration["pixel_id"].astype(np.int64);bid=calibration["bin_id"].astype(np.int64);orderrow=calibration["order_row"].astype(np.int64);frac=calibration["fraction"].astype(np.float64)
 # Coalesce duplicate triangle fragments before squaring their pixel/bin weight.
 key=pid*nb+bid;sort=np.argsort(key,kind="stable");ks=key[sort];unique,starts=np.unique(ks,return_index=True);pid2=unique//nb;bid2=unique%nb;ow=orderrow[sort][starts];frac2=np.add.reduceat(frac[sort],starts)
 exposure=float(settings.get("science_exposure_s",0) if exposure_s is None else exposure_s);var=np.maximum(frame[pid2],0.0)+float(settings.get("dark_e_per_pixel_s",0))*exposure+float(settings.get("read_noise_e_rms",0))**2;weights=frac2*frac2;flat=np.bincount(ow*nb+bid2,weights=var*weights,minlength=no*nb);return flat.reshape(no,nb)
def extract_flat_response(flat_e,calibration,settings):
 by_order=rebin_by_order(flat_e,calibration,settings);var_by_order=variance_by_order(flat_e,calibration,settings,settings.get("flat_exposure_s",settings.get("science_exposure_s",0)));total=by_order.sum(axis=0);var_total=var_by_order.sum(axis=0);dl=float(settings["delta_lambda_nm"]);t=float(settings["flat_exposure_s"]);S=float(settings["flat_W_per_nm"]);R=total/(t*S*dl);return {"flat_counts_by_order":by_order,"flat_counts_total":total,"flat_variance_by_order":var_by_order,"variance_electrons_total":var_total,"response_e_per_J":R,"valid":np.isfinite(R)&(R>float(settings.get("minimum_response_e_per_J",0.0))),"underflow_e":float(np.dot(np.asarray(flat_e).ravel(),calibration["underflow_fraction"])),"overflow_e":float(np.dot(np.asarray(flat_e).ravel(),calibration["overflow_fraction"]))}
def extract_spectrum(science_e,calibration,flat_response,settings):
 """Blind extractor API: science CCD, calibration, independently measured flat response, settings only."""
 by_order=rebin_by_order(science_e,calibration,settings);variance_byorder=variance_by_order(science_e,calibration,settings);variance_total=variance_byorder.sum(axis=0);counts=by_order.sum(axis=0);R=np.asarray(flat_response["response_e_per_J"],float);valid=np.asarray(flat_response["valid"],bool)&(R>0);dl=float(settings["delta_lambda_nm"]);t=float(settings["science_exposure_s"]);P=np.full_like(R,np.nan);P[valid]=counts[valid]/(t*R[valid]*dl);return {"science_counts_by_order":by_order,"science_counts_total":counts,"science_variance_by_order":variance_byorder,"science_variance_total":variance_total,"power_W_per_nm":P,"power_bin_W":P*dl,"valid":valid,"underflow_e":float(np.dot(np.asarray(science_e).ravel(),calibration["underflow_fraction"])),"overflow_e":float(np.dot(np.asarray(science_e).ravel(),calibration["overflow_fraction"]))}
