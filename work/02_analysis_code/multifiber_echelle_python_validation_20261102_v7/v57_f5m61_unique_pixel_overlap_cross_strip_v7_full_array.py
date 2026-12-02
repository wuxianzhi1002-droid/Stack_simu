from pathlib import Path
import importlib.util,json,hashlib,time,math
import numpy as np
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';sp=importlib.util.spec_from_file_location('w',CODE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
TAB=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(TAB.read_text(encoding='utf-8'));src=[x for x in tab['nodes'] if int(x['fiber'])==5];org=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in src]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in src]),0.])
LAM=365.5;ORDER=61;NA=w.CFG['na'];lammm=LAM*1e-6;k=2*np.pi/lammm
start=time.time()
# Actual tilted detector coordinate system and local linear dispersion basis.
det=w.SURF['Fixed_8192_detector'];cam=w.SURF['Camera_OAP'];chief=w.chief_detector(org,LAM/1000,ORDER);chiefxy=np.asarray(chief['xy']);q0=det['P']+np.r_[chiefxy,0.]@det['R'].T
tr0=w.trace_path(org,[0,0,1],LAM/1000,ORDER);p0=tr0['hits'][-1]['p'];d0=np.asarray(tr0['direction']);z=float((q0-p0)@d0)
lo=w.chief_detector(org,(LAM-.005)/1000,ORDER)['xy'];hi=w.chief_detector(org,(LAM+.005)/1000,ORDER)['xy'];disp=(hi-lo)/.01;dh=disp/np.linalg.norm(disp);cross=np.array([-dh[1],dh[0]]);disp_um_nm=float(np.linalg.norm(disp)*1000)
cx,cy,kx,ky=w.g.curvatures(cam)
def saggrad(x,y):
 rad=1-(1+kx)*cx*cx*x*x-(1+ky)*cy*cy*y*y;s=np.sqrt(rad);N=cx*x*x+cy*y*y;den=1+s;sv=N/den;gx=(2*cx*x*den+N*(1+kx)*cx*cx*x/s)/(den*den);gy=(2*cy*y*den+N*(1+ky)*cy*cy*y/s)/(den*den);return sv,gx,gy
def terms_for(deg):return [(i,t-i) for t in range(deg+1) for i in range(t,-1,-1)]
def design(u,v,terms):return np.column_stack([u**i*v**j for i,j in terms])
def fwhm(x,y):
 y=np.asarray(y,float);x=np.asarray(x,float);p=int(np.argmax(y));h=y[p]/2;L=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
# Direct trace training rays at 128x256; reserve deterministic 20% for holdout.
nr0,nphi0=128,256;dirs,_=w.angle_rule(nr0,nphi0,NA);uv=dirs[:,:2]/NA;local=[];points=[];opls=[];normals=[];fail={};t0=time.time()
for d in dirs:
 q=w.trace_path(org,d,LAM/1000,ORDER)
 if q['status']!='ok':fail[q['status']]=fail.get(q['status'],0)+1;local.append([np.nan,np.nan]);points.append([np.nan]*3);opls.append(np.nan);normals.append([np.nan]*3)
 else:local.append(q['hits'][-1]['local'][:2]);points.append(q['hits'][-1]['p']);opls.append(q['opl_mm']);normals.append(q['hits'][-1]['n'])
local=np.asarray(local);points=np.asarray(points);opls=np.asarray(opls);normals=np.asarray(normals);valid=np.isfinite(opls);r0=np.linalg.norm(q0[None,:]-points[valid],axis=1);W=opls[valid]+r0;W-=np.mean(W);uvv=uv[valid];xy=local[valid];keep=np.arange(len(W))%5!=0;hold=~keep;terms=terms_for(8);A=design(uvv[:,0],uvv[:,1],terms);coefxy=np.linalg.lstsq(A[keep],xy[keep],rcond=None)[0];coefw=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0];xyerr=(A[hold]@coefxy-xy[hold])*1000;opderr=(A[hold]@coefw-W[hold])*1e6
fitdiag={'rays':int(len(W)),'failed':fail,'holdout_rule':'indices modulo 5, 20% holdout','degree':8,'map_holdout_p95_um':float(np.quantile(np.linalg.norm(xyerr,axis=1),.95)),'map_holdout_max_um':float(np.max(np.linalg.norm(xyerr,axis=1))),'opd_holdout_p95_nm':float(np.quantile(np.abs(opderr),.95)),'opd_holdout_max_nm':float(np.max(np.abs(opderr))),'fit_elapsed_s':time.time()-t0}
def poly(u,v,co):
 out=np.zeros((len(u),co.shape[1])) if co.ndim==2 else np.zeros(len(u))
 for c,(i,j) in zip(co,terms):out+=((u**i)*(v**j))[:,None]*c if co.ndim==2 else ((u**i)*(v**j))*c
 return out
def dpoly(u,v,co):
 xu=np.zeros(len(u));xv=np.zeros(len(u));yu=np.zeros(len(u));yv=np.zeros(len(u))
 for c,(i,j) in zip(co,terms):
  if i:xu+=c[0]*i*u**(i-1)*v**j;yu+=c[1]*i*u**(i-1)*v**j
  if j:xv+=c[0]*j*u**i*v**(j-1);yv+=c[1]*j*u**i*v**(j-1)
 return xu,xv,yu,yv

def make_quadrature(nr,nphi):
 gx,gw=np.polynomial.legendre.leggauss(nr);rr=(gx+1)*.5;wr=gw*.5;ph=(np.arange(nphi)+.5)*(2*np.pi/nphi);co=np.cos(ph);si=np.sin(ph)
 U=(rr[:,None]*co[None,:]).ravel();V=(rr[:,None]*si[None,:]).ravel();X,Y=poly(U,V,coefxy).T;Wq=poly(U,V,coefw);xu,xv,yu,yv=dpoly(U,V,coefxy);sv,gxv,gyv=saggrad(X,Y);J=np.abs(xu*yv-xv*yu)*np.sqrt(1+gxv*gxv+gyv*gyv)
 Rcam=np.asarray(cam['R']);Pq=np.asarray(cam['P'])+(Rcam@np.column_stack((X,Y,sv)).T).T;N=(Rcam@np.column_stack((-gxv,-gyv,np.ones(len(X)))).T).T;N/=np.linalg.norm(N,axis=1)[:,None]
 rref=np.linalg.norm(q0[None,:]-Pq,axis=1);cos0=np.abs(np.einsum('ij,ij->i',(q0[None,:]-Pq)/rref[:,None],N));cosplane=np.abs(N@d0);zwt=np.repeat(rr*wr,nphi)*(2*np.pi/nphi)
 amp=np.sqrt(np.maximum(J,0))*zwt*(cos0/np.maximum(cosplane,1e-12))*(z/rref);phasebase=Wq-rref
 return Pq,N,amp,phasebase

def fields_at_offsets(nr,nphi,offsets,outputdir,label):
 Pq,N,amp,phasebase=make_quadrature(nr,nphi);outs=[];count=len(offsets);tstart=time.time()
 for ii,off in enumerate(offsets):
  loc=chiefxy+dh*(off/1000.);Q=det['P']+np.r_[loc,0.]@det['R'].T;dv=Q[None,:]-Pq;r=np.linalg.norm(dv,axis=1);ob=np.abs(np.einsum('ij,ij->i',dv/r[:,None],N));phase=np.remainder(k*(phasebase+r),2*np.pi);field=np.sum(amp*ob*np.exp(1j*phase)/(lammm*r));outs.append(float(abs(field)**2));
  if (ii+1)%5==0 or ii==count-1:
   row={'identity':'point-source direct RS intensity line samples on physical tilted sensor; geometric output only, not final extraction','fiber':5,'source_center_mm':org.tolist(),'wavelength_nm':LAM,'order':ORDER,'quadrature':[nr,nphi],'offsets_um':list(map(float,offsets[:ii+1])),'intensity':outs,'holdout':fitdiag,'dispersion_um_per_nm':disp_um_nm,'fixed_cross_coordinate':'chief line (cross=0); no cross-aperture integration','elapsed_s':time.time()-tstart}
   (outputdir/f'checkpoint_{label}.json').write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8');print(json.dumps({'level':label,'progress':ii+1,'total':count,'offset_um':float(off),'elapsed_s':round(time.time()-tstart,1)}),flush=True)
 return outs
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_center_cross_strip_convergence_v1';out.mkdir(parents=True,exist_ok=True)
detR=np.asarray(det['R']);detP=np.asarray(det['P'])
def eval_batch(loc_um,Pq,N,amp,phasebase,nr,nphi):
 Q=detP+(np.column_stack((loc_um/1000.,np.zeros(len(loc_um))))@detR.T);outI=[];block=2 if nr*nphi>1000000 else 16
 for st in range(0,len(Q),block):
  qb=Q[st:st+block];dv=qb[:,None,:]-Pq[None,:,:];r=np.linalg.norm(dv,axis=2);ob=np.abs(np.einsum('bij,ij->bi',dv/r[:,:,None],N));phase=np.remainder(k*(phasebase[None,:]+r),2*np.pi);F=np.sum(amp[None,:]*ob*np.exp(1j*phase)/(lammm*r),axis=1);outI.extend((np.abs(F)**2).tolist())
 return np.asarray(outI)
PIX=9.;edge=-36864.;corners=np.array([[-36864.,-36864.],[-36864.,36864.],[36864.,-36864.],[36864.,36864.]])
sproj=(corners-chiefxy*1000.)@dh
smin=float(np.floor((sproj.min()-9.)/PIX)*PIX);smax=float(np.ceil((sproj.max()+9.)/PIX)*PIX)
sbins=np.arange(smin,smax+PIX*.5,PIX);cross=np.array([-dh[1],dh[0]]);ns_levels=(1,)
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_unique_pixel_overlap_cross_strip_v7_full_array';out.mkdir(parents=True,exist_ok=True)
# Convex clipping: pixel square clipped by the four strip/bin half-planes.
def clip(poly,n,b):
 if len(poly)==0:return poly
 outp=[]
 for i,A0 in enumerate(poly):
  B0=poly[(i+1)%len(poly)];fa=float(n@A0-b);fb=float(n@B0-b);ina=fa<=1e-9;inb=fb<=1e-9
  if ina:outp.append(A0)
  if ina!=inb:outp.append(A0+(fa/(fa-fb))*(B0-A0))
 return np.asarray(outp,float)
def area(poly):
 if len(poly)<3:return 0.
 return abs(float(np.dot(poly[:,0],np.roll(poly[:,1],-1))-np.dot(poly[:,1],np.roll(poly[:,0],-1))))*.5
# Per-bin exact geometric intersection of each unique active sensor pixel with a 9um x 900um extraction cell.
px_to_cells={};cell_meta=[];target_area=9.*900.;cumulative_area=[];tgeom=time.time()
for ib,s0 in enumerate(sbins):
 center=chiefxy*1000.+s0*dh;h=4.5*dh;w=450.*cross;cellpoly=np.array([center-h-w,center+h-w,center+h+w,center-h+w])
 lo2=cellpoly.min(axis=0);hi2=cellpoly.max(axis=0);ix0=max(0,int(np.floor((lo2[0]-edge)/PIX))-1);ix1=min(8191,int(np.floor((hi2[0]-edge)/PIX))+1);iy0=max(0,int(np.floor((lo2[1]-edge)/PIX))-1);iy1=min(8191,int(np.floor((hi2[1]-edge)/PIX))+1)
 inarea=0.;ninter=0
 for iy in range(iy0,iy1+1):
  y0=edge+iy*PIX;y1=y0+PIX
  for ix in range(ix0,ix1+1):
   x0=edge+ix*PIX;x1=x0+PIX;sq=np.array([[x0,y0],[x1,y0],[x1,y1],[x0,y1]],float);p=sq
   for n,b in ((dh,float(dh@center+4.5)),(-dh,float(-dh@center+4.5)),(cross,float(cross@center+450.)),(-cross,float(-cross@center+450.))):p=clip(p,n,b)
   a=area(p)
   if a>1e-8:
    px_to_cells.setdefault((ix,iy),[]).append((ib,a));inarea+=a;ninter+=1
 cumulative_area.append(inarea);cell_meta.append({'s_um':float(s0),'active_intersection_area_um2':inarea,'target_strip_area_um2':target_area,'active_area_fraction':inarea/target_area,'intersecting_pixel_count':ninter})
 if (ib+1)%25==0:print(json.dumps({'geometry_bins':ib+1,'total_bins':len(sbins),'unique_pixels':len(px_to_cells),'elapsed_s':round(time.time()-tgeom,1)}),flush=True)
pixels=np.array(sorted(px_to_cells),dtype=np.int32);npx=len(pixels);pixel_cells=[px_to_cells[tuple(map(int,p))] for p in pixels]
# Save geometry/weight manifest before expensive optical propagation.
fitmeta=fitdiag.copy()
geom={'identity':'unique active global pixels; exact square-pixel intersection area with fixed rotated 9um x 900um cells','source_center_mm':org.tolist(),'wavelength_nm':LAM,'order':ORDER,'chief_xy_mm':chiefxy.tolist(),'dispersion_hat':dh.tolist(),'cross_hat':cross.tolist(),'dispersion_bins_um':sbins.tolist(),'strip_halfwidth_um':450.,'pixel_pitch_um':PIX,'global_pixel_origin_um':[edge,edge],'unique_pixel_count':npx,'cell_active_intersection':cell_meta,'max_active_area_deficit_um2':float(max(max(0.,target_area-x) for x in cumulative_area)),'out_of_array_loss_fraction_by_bin':[float(max(0.,1.-x/target_area)) for x in cumulative_area],'fit_holdout':fitmeta}
(out/'geometry.json').write_text(json.dumps(geom,indent=2)+'\n',encoding='utf-8')
manifest={'identity':'F5 physical-center point source, 365.5nm,m61; unique-pixel exact overlap geometry; pixel area integration by midpoint tensor quadrature','status':'RUNNING_OPTICAL_LEVELS','unique_pixels':npx,'completed':[],'levels':[]};(out/'checkpoint.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
# Propagate pixel subpoints with direct RS; chunked NPZs are restart evidence. No normalization or background subtraction.
for nr,nphi,label in [(32,256,'NR32_NPHI256_FULL_ARRAY')]:
 Pq,N,amp,phasebase=make_quadrature(nr,nphi);leveldir=out/label;leveldir.mkdir(exist_ok=True);pixel_I={}
 for ns in ns_levels:
  offsets=(np.arange(ns)+.5)/ns-.5;allxy=np.empty((npx*ns*ns,2),float)
  for pi,(ix,iy) in enumerate(pixels):
   xc=edge+(ix+.5)*PIX;yc=edge+(iy+.5)*PIX;allxy[pi*ns*ns:(pi+1)*ns*ns]=np.array([[xc+ox*PIX,yc+oy*PIX] for oy in offsets for ox in offsets])
  vals=np.empty(len(allxy),float);chunkpix=256;chunks=[];tlev=time.time()
  for first in range(0,npx,chunkpix):
   last=min(npx,first+chunkpix);a=first*ns*ns;b=last*ns*ns;vals[a:b]=eval_batch(allxy[a:b],Pq,N,amp,phasebase,nr,nphi)
   fn=leveldir/f'pixel_chunk_ns{ns}_{first:06d}_{last:06d}.npz';np.savez_compressed(fn,pixels=pixels[first:last],intensity_samples=vals[a:b].reshape(last-first,ns*ns));chunks.append(fn.name)
   print(json.dumps({'grid':label,'subpixels_per_axis':ns,'pixels_done':last,'pixel_total':npx,'elapsed_s':round(time.time()-tlev,1)}),flush=True)
  pixmean=vals.reshape(npx,ns*ns).mean(axis=1);profile=np.zeros(len(sbins),float)
  for ip,entries in enumerate(pixel_cells):
   I=pixmean[ip]
   for ib,overlap in entries:profile[ib]+=I*overlap
  peak=int(np.argmax(profile));half=profile[peak]/2;L=next((i for i in range(peak-1,-1,-1) if profile[i]<half<=profile[i+1]),None);R=next((i for i in range(peak,len(profile)-1) if profile[i]>=half>profile[i+1]),None);xl=None if L is None else float(sbins[L]+(half-profile[L])*(sbins[L+1]-sbins[L])/(profile[L+1]-profile[L]));xr=None if R is None else float(sbins[R]+(half-profile[R])*(sbins[R+1]-sbins[R])/(profile[R]-profile[R+1]));fw=None if xl is None or xr is None else xr-xl
  total=float(profile.sum());cdf=np.cumsum(profile);q={}
  for prob in (.01,.05,.5,.95,.99):
   idx=min(int(np.searchsorted(cdf,prob*total)),len(sbins)-1);q[str(prob)]=float(sbins[idx])
  row={'identity':'unique active detector pixels, per-pixel midpoint area integration, exact overlap weights to fixed strip/bin; raw modeled intensity, no background subtraction','grid':[nr,nphi],'subpixels_per_pixel_axis':ns,'pixel_count':npx,'profile_raw_area_integral':profile.tolist(),'integrated_area_intensity_sum':total,'profile_quantile_um':q,'central_90_width_um':q['0.95']-q['0.05'],'global_peak_bin_um':float(sbins[peak]),'peak_value_raw':float(profile[peak]),'edge_bins_raw':[float(profile[0]),float(profile[-1])],'left_half_crossing_um':xl,'right_half_crossing_um':xr,'fwhm_um':fw,'fwhm_nm':None if fw is None else fw/disp_um_nm,'profile_baseline_not_removed':True,'absolute_scale':'RS model intensity multiplied by overlap area (um^2), arbitrary optical normalization; use only within identical bound input/solver','max_active_area_deficit_um2':geom['max_active_area_deficit_um2'],'out_of_array_area_loss_fraction_max':max(geom['out_of_array_loss_fraction_by_bin']),'chunks':chunks,'elapsed_s':time.time()-tlev,'caveats':['point source, not full 400um core','single order, no order efficiency or inter-order weights','pixel midpoint quadrature not yet converged; compare 3x3 vs5x5','full wavelength range not assessed']}
  rp=leveldir/f'profile_ns{ns}.json';rp.write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8');manifest['completed'].append(rp.relative_to(out).as_posix());manifest['status']='PROFILE_LEVEL_COMPLETE';manifest['levels'].append({'grid':label,'ns':ns,'profile_path':rp.relative_to(out).as_posix(),'integrated_area_intensity_sum':total,'fwhm_nm':row['fwhm_nm'],'quantiles_um':q});(out/'checkpoint.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
res={'identity':'v57 F5 physical center, 365.5nm m61; unique pixel exact overlap weighted fixed ±450um cross strip; xdisp covers projected full active detector array','source_center_mm':org.tolist(),'pixel_pitch_um':PIX,'dispersion_um_per_nm':disp_um_nm,'ray_fit':fitmeta,'geometry_path':'geometry.json','status':'LOCAL_POINT_DIAGNOSTIC_ONLY','levels':manifest['levels'],'elapsed_s':time.time()-start,'background_rule':'none specified in taskbook; raw profile retained without subtracting background'}
p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper(),flush=True)
