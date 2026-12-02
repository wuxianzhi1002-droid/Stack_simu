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
old=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_pixel_area_profile_row_v3';out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_pixel_area_profile_row_extended_v5';out.mkdir(parents=True,exist_ok=True)
pix=9.;edge=-36864.;ixc=int(np.floor((chiefxy[0]*1000-edge)/pix));iyc=int(np.floor((chiefxy[1]*1000-edge)/pix));j=iyc
ixall=np.arange(ixc-200,ixc+201);cent=np.column_stack((edge+(ixall+.5)*pix,np.full(len(ixall),edge+(j+.5)*pix)));sall=(cent-chiefxy[None,:]*1000)@dh;sel=(sall>=-250)&(sall<=550);wanted=ixall[sel];smap={int(i):float(s) for i,s in zip(ixall,sall)}
results=[];start=time.time()
def one_intensity(loc_um,Pq,N,amp,phasebase):
 Q=det['P']+np.r_[np.asarray(loc_um)/1000.,0.]@det['R'].T;dv=Q[None,:]-Pq;r=np.linalg.norm(dv,axis=1);ob=np.abs(np.einsum('ij,ij->i',dv/r[:,None],N));phase=np.remainder(k*(phasebase+r),2*np.pi);F=np.sum(amp*ob*np.exp(1j*phase)/(lammm*r));return float(abs(F)**2)
for ns in (3,5):
 olddata=json.loads((old/f'checkpoint_512x4096_{ns}x{ns}.json').read_text(encoding='utf-8'));oldmap={int(ix):float(v) for ix,v in zip(olddata['pixel_index_x'],olddata['mean_pixel_intensity'])};missing=[int(i) for i in wanted if int(i) not in oldmap];Pq,N,amp,phasebase=make_quadrature(512,4096);suboff=(np.arange(ns)+.5)/ns-.5;new=[]
 for ii,ix in enumerate(missing):
  total=0.
  for oy in suboff:
   for ox in suboff: total+=one_intensity([edge+(ix+.5+ox)*pix,edge+(j+.5+oy)*pix],Pq,N,amp,phasebase)
  v=total/(ns*ns);new.append([ix,v])
  if (ii+1)%5==0 or ii+1==len(missing):
   (out/f'checkpoint_missing_{ns}x{ns}.json').write_text(json.dumps({'grid':[512,4096],'nsub':ns,'pixel_index_y':j,'computed_missing':new,'total_missing':len(missing),'elapsed_s':time.time()-start},indent=2)+'\n',encoding='utf-8');print(json.dumps({'nsub':ns,'progress':ii+1,'total':len(missing),'elapsed_s':round(time.time()-start,1)}),flush=True)
 full={**oldmap,**{int(i):float(v) for i,v in new}};ix=[int(i) for i in wanted];s=[smap[i] for i in ix];order=sorted(range(len(ix)),key=lambda q:s[q]);s=[s[q] for q in order];y=[full[ix[q]] for q in order];peak=max(range(len(y)),key=y.__getitem__);half=y[peak]/2;L=next((q for q in range(peak-1,-1,-1) if y[q]<half<=y[q+1]),None);R=next((q for q in range(peak,len(y)-1) if y[q]>=half>y[q+1]),None);xl=None if L is None else s[L]+(half-y[L])*(s[L+1]-s[L])/(y[L+1]-y[L]);xr=None if R is None else s[R]+(half-y[R])*(s[R+1]-s[R])/(y[R+1]-y[R]);fw=None if xl is None or xr is None else xr-xl
 row={'grid':[512,4096],'nsub':ns,'dispersion_domain_um':[s[0],s[-1]],'pixel_index_y':j,'pixel_index_x':ix,'pixel_center_dispersion_um':s,'mean_pixel_intensity':y,'global_peak_um':s[peak],'left_half_um':xl,'right_half_um':xr,'fwhm_um':fw,'fwhm_nm':None if fw is None else fw/disp_um_nm,'crossing_method':'linear interpolation between adjacent pixel-center area integrals; sorted physical dispersion coordinate','new_pixel_count':len(missing),'total_pixel_count':len(ix),'source_checkpoint_sha256':hashlib.sha256((old/f'checkpoint_512x4096_{ns}x{ns}.json').read_bytes()).hexdigest().upper()}
 results.append(row);(out/f'profile_512x4096_{ns}x{ns}.json').write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
res={'identity':'extended 9um pixel-area profile along chief-containing sensor row, F5 physical center, 365.5nm m61','source_center_mm':org.tolist(),'dispersion_um_per_nm':disp_um_nm,'pixel_pitch_um':9.0,'levels':results,'limits':['single point source','central detector row only; cross window ±450um not integrated','profile sampled from −250 to +550um along dispersion'],'elapsed_s':time.time()-start}
p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper(),flush=True)
