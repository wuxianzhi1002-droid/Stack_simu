from pathlib import Path
import importlib.util,json,hashlib,time
import numpy as np
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';sp=importlib.util.spec_from_file_location('w',CODE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
TAB=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(TAB.read_text(encoding='utf-8'));src=[x for x in tab['nodes'] if int(x['fiber'])==5];org=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in src]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in src]),0.]);LAM=365.5;ORDER=61;NA=w.CFG['na'];nr,nphi=128,256
pup=w.pupil_data(org,LAM,ORDER,nr,nphi);dire,weights=w.angle_rule(nr,nphi,NA);uv=dire[:,:2]/NA;xy=np.asarray(pup['local'])[:,:2];terms=[(i,t-i) for t in range(9) for i in range(t,-1,-1)];A=np.column_stack([uv[:,0]**i*uv[:,1]**j for i,j in terms]);keep=np.arange(len(uv))%5!=0;coef=np.linalg.lstsq(A[keep],xy[keep],rcond=None)[0]
cam=w.SURF['Camera_OAP'];cx,cy,kx,ky=w.g.curvatures(cam)
def grad(x,y):
 rad=1-(1+kx)*cx*cx*x*x-(1+ky)*cy*cy*y*y;s=np.sqrt(rad);N=cx*x*x+cy*y*y;den=1+s;gx=(2*cx*x*den+N*(1+kx)*cx*cx*x/s)/(den*den);gy=(2*cy*y*den+N*(1+ky)*cy*cy*y/s)/(den*den);return gx,gy
def fit_j(u,v):
 xu=xv=yu=yv=0.
 for c,(i,j) in zip(coef,terms):
  if i:xu+=c[0]*i*u**(i-1)*v**j;yu+=c[1]*i*u**(i-1)*v**j
  if j:xv+=c[0]*j*u**i*v**(j-1);yv+=c[1]*j*u**i*v**(j-1)
 x=sum(c[0]*u**i*v**j for c,(i,j) in zip(coef,terms));y=sum(c[1]*u**i*v**j for c,(i,j) in zip(coef,terms));gx,gy=grad(x,y);return abs(xu*yv-xv*yu)*np.sqrt(1+gx*gx+gy*gy)
def direct(U,V):
 d=[NA*U,NA*V,np.sqrt(1-(NA*U)**2-(NA*V)**2)];q=w.trace_path(org,d,LAM/1000,ORDER)
 if q['status']!='ok':return None
 return np.asarray(q['hits'][-1]['local'][:2])
rng=np.random.default_rng(6203);r=np.sqrt(rng.uniform(0,.96**2,48));ph=rng.uniform(0,2*np.pi,len(r));pts=np.column_stack((r*np.cos(ph),r*np.sin(ph)));levels=[];start=time.time()
for h in [.004,.002,.001]:
 errors=[];fails=0
 for u,v in pts:
  xp=direct(u+h,v);xm=direct(u-h,v);yp=direct(u,v+h);ym=direct(u,v-h)
  if any(x is None for x in [xp,xm,yp,ym]):fails+=1;continue
  xu=(xp[0]-xm[0])/(2*h);yu=(xp[1]-xm[1])/(2*h);xv=(yp[0]-ym[0])/(2*h);yv=(yp[1]-ym[1])/(2*h);x=(xp+xm+yp+ym)/4;gx,gy=grad(*x);jfd=abs(xu*yv-xv*yu)*np.sqrt(1+gx*gx+gy*gy);jf=fit_j(u,v);errors.append(abs(jf-jfd)/jfd)
 e=np.asarray(errors);levels.append({'h_normalized_direction_cosine':h,'points':len(e),'failures':fails,'J_fit_vs_direct_FD_relative_abs':{'p50':float(np.quantile(e,.5)),'p95':float(np.quantile(e,.95)),'max':float(e.max())}})
 print(json.dumps(levels[-1]),flush=True)
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_fiber_center_jacobian_fd_audit_v1';out.mkdir(parents=True,exist_ok=True);d={'identity':'independent finite-difference validation of fitted v57 ray-map surface Jacobian at physical F5 fiber center','source_center_mm':org.tolist(),'wavelength_nm':LAM,'order':ORDER,'NA':NA,'fit_grid':[nr,nphi],'fit_degree':8,'validation_points':len(pts),'seed':6203,'levels':levels,'source_table_sha256':hashlib.sha256(TAB.read_bytes()).hexdigest().upper(),'wavefront_sha256':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'elapsed_s':time.time()-start,'limitations':['validates smooth map Jacobian only locally; not the final complex pupil or output-plane integral','same-wavelength point-source model; no finite fiber or final extraction']};p=out/'result.json';p.write_text(json.dumps(d,indent=2)+'\n');print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
