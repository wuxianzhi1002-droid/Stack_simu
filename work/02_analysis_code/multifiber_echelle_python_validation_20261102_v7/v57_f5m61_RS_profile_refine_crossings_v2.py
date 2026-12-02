from pathlib import Path
import importlib.util,json,hashlib,time,math
import numpy as np
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';sp=importlib.util.spec_from_file_location('w',CODE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
TAB=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(TAB.read_text(encoding='utf-8'));src=[x for x in tab['nodes'] if int(x['fiber'])==5];org=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in src]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in src]),0.])
LAM=365.5;ORDER=61;NA=w.CFG['na'];lammm=LAM*1e-6;k=2*np.pi/lammm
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
outdir=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_RS_profile_refine_crossings_v2';outdir.mkdir(parents=True,exist_ok=True)
# Directly refine both nearest half-height crossings of the full coarse/fine profile and the broad peak plateau.
regions=[np.arange(-2.,13.01,1.),np.arange(455.,474.01,1.),np.arange(390.,451.01,1.)]
offsets=np.unique(np.concatenate(regions));rows=[];start=time.time()
for nr,nphi,label in [(512,4096,'512x4096'),(1024,8192,'1024x8192')]:
 vals=fields_at_offsets(nr,nphi,offsets,outdir,label+'_1um')
 arr=np.asarray(vals);peak=int(np.argmax(arr));half=arr[peak]/2
 left=None;right=None
 for i in range(peak-1,-1,-1):
  if arr[i]<half<=arr[i+1]:
   left=float(offsets[i]+(half-arr[i])*(offsets[i+1]-offsets[i])/(arr[i+1]-arr[i]));break
 for i in range(peak,len(arr)-1):
  if arr[i]>=half>arr[i+1]:
   right=float(offsets[i]+(half-arr[i])*(offsets[i+1]-offsets[i])/(arr[i+1]-arr[i]));break
 row={'grid':[nr,nphi],'offsets_um':offsets.tolist(),'intensity':vals,'global_peak_offset_um':float(offsets[peak]),'peak_intensity':float(arr[peak]),'half_height':float(half),'nearest_left_cross_um':left,'nearest_right_cross_um':right,'fwhm_um':None if left is None or right is None else right-left,'fwhm_nm':None if left is None or right is None else (right-left)/disp_um_nm}
 rows.append(row);(outdir/f'checkpoint_{label}.json').write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'level':label,'samples':len(offsets),'peak_um':row['global_peak_offset_um'],'left':left,'right':right,'fwhm_nm':row['fwhm_nm'],'elapsed_s':round(time.time()-start,1)}),flush=True)
# Same-coordinate complex amplitudes at peak/crossing probes for direct quadrature comparison.
probe=np.array([0.,4.,8.,12.,410.,424.,440.,458.,462.,466.,470.])
comp=[]
for nr,nphi,label in [(512,4096,'512x4096'),(1024,8192,'1024x8192')]:
 Pq,N,amp,phasebase=make_quadrature(nr,nphi);out=[]
 for off in probe:
  loc=chiefxy+dh*(off/1000.);Q=det['P']+np.r_[loc,0.]@det['R'].T;dv=Q[None,:]-Pq;r=np.linalg.norm(dv,axis=1);ob=np.abs(np.einsum('ij,ij->i',dv/r[:,None],N));phase=np.remainder(k*(phasebase+r),2*np.pi);field=np.sum(amp*ob*np.exp(1j*phase)/(lammm*r));out.append([float(field.real),float(field.imag),float(abs(field)**2)])
 comp.append({'grid':[nr,nphi],'probe_offsets_um':probe.tolist(),'complex_and_intensity':out})
res={'identity':'v57 F5 physical fiber center, 365.5nm m61, point-source actual tilted-detector RS line profile; 1um peak/crossing refinement, two pupil levels','source_center_mm':org.tolist(),'source_table_sha256':hashlib.sha256(TAB.read_bytes()).hexdigest().upper(),'wavefront_sha256':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'dispersion_um_per_nm':disp_um_nm,'holdout':fitdiag,'levels':rows,'same_coordinate_complex_probe':comp,'limits':['not finite 400um core','not pixel-area-integrated','not fixed cross-dispersion/order extraction','scalar coherent RS only','single wavelength/order; diagnostic, not final LSF'],'elapsed_s':time.time()-start}
p=outdir/'result.json';p.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper(),flush=True)
