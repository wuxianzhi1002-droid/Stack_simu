from __future__ import annotations
import importlib.util,json,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def load(n,f):
 s=importlib.util.spec_from_file_location(n,HERE/f);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
w=load('wave','wavefront_huygens_pilot.py');tabpath=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(tabpath.read_text(encoding='utf-8'));src=next(x for x in tab['nodes'] if int(x['fiber'])==5 and int(x['node'])==21);origin=np.array([src['field_x_mm'],src['field_y_mm'],0.]);lam=365.5;order=61;na=w.CFG['na'];cam=w.SURF['Camera_OAP'];cx,cy,kx,ky=w.g.curvatures(cam)
def basis(u,v,deg): return [(i,j) for t in range(deg+1) for i in range(t,-1,-1) for j in [t-i]]
def design(u,v,terms): return np.column_stack([u**i*v**j for i,j in terms])
def surf_factor(x,y):
 sl=np.asarray([w.g.sag_gradient(float(a),float(b),cx,cy,kx,ky)[1:3] for a,b in zip(x,y)]);return np.sqrt(1+np.sum(sl*sl,axis=1))
def fit_level(nr,nphi):
 pup=w.pupil_data(origin,lam,order,nr,nphi);uv=pup['directions'][:,:2]/na;xy=pup['local'][:,:2];wt=pup['weights'];area=pup['area'];hold=np.arange(len(uv))%5==0;train=~hold;res={'nr':nr,'nphi':nphi,'rays':len(uv),'holdout_n':int(hold.sum()),'levels':[]}
 for deg in (4,6,8,10):
  terms=basis(uv[train,0],uv[train,1],deg);A=design(uv[train,0],uv[train,1],terms);co=np.linalg.lstsq(A,xy[train],rcond=None)[0];pred=design(uv[hold,0],uv[hold,1],terms)@co;err=pred-xy[hold];dist=np.linalg.norm(err,axis=1)*1000
  # Derive surface Jacobian from mapping derivatives; compare against triangulated cell area/solid-angle weight.
  def deriv(U,V):
   dxdu=np.zeros_like(U);dxdv=np.zeros_like(U);dydu=np.zeros_like(U);dydv=np.zeros_like(U)
   for c,(i,j) in zip(co,terms):
    if i: dxdu+=c[0]*i*U**(i-1)*V**j; dydu+=c[1]*i*U**(i-1)*V**j
    if j: dxdv+=c[0]*j*U**i*V**(j-1); dydv+=c[1]*j*U**i*V**(j-1)
   return dxdu,dxdv,dydu,dydv
  dxdu,dxdv,dydu,dydv=deriv(uv[hold,0],uv[hold,1]);J=abs(dxdu*dydv-dxdv*dydu)*surf_factor(pred[:,0],pred[:,1]);Jcloud=(area/wt)[hold];rel=(J/Jcloud)-1
  res['levels'].append({'degree':deg,'xy_holdout_rms_um':float(np.sqrt(np.mean(dist**2))),'xy_holdout_p95_um':float(np.percentile(dist,95)),'xy_holdout_max_um':float(np.max(dist)),'J_fit_vs_Delaunay_cell_p50_abs_rel':float(np.percentile(abs(rel),50)),'J_fit_vs_Delaunay_cell_p95_abs_rel':float(np.percentile(abs(rel),95)),'J_fit_vs_Delaunay_cell_max_abs_rel':float(np.max(abs(rel)))})
 # Independently finite-difference ray map at 24 interior source directions, two step sizes.
 rng=np.random.default_rng(75061);ids=np.flatnonzero(np.linalg.norm(uv,axis=1)<.85);sel=rng.choice(ids,min(24,len(ids)),replace=False);h=na/250
 fdrows=[]
 def mapuv(U,V):
  dirs=np.column_stack((U,V,np.sqrt(1-U*U-V*V))); vals=[]
  for d in dirs:
   q=w.trace_path(origin,d,lam/1000,order);vals.append(q['hits'][-1]['local'][:2] if q['status']=='ok' else [np.nan,np.nan])
  return np.asarray(vals)
 for hh in [h,h/2]:
  u0=uv[sel,0];v0=uv[sel,1]; xp=mapuv(u0+hh,v0);xm=mapuv(u0-hh,v0);yp=mapuv(u0,v0+hh);ym=mapuv(u0,v0-hh);center=pup['local'][sel,:2];du=(xp-xm)/(2*hh);dv=(yp-ym)/(2*hh);print('SHAPES',xp.shape,xm.shape,yp.shape,ym.shape,center.shape,du.shape,dv.shape,flush=True);Jfd=abs(du[:,0]*dv[:,1]-dv[:,0]*du[:,1])*surf_factor(center[:,0],center[:,1]);
  # compare degree-8 map Jacobian and ray-cell J to the independent finite-difference map Jacobian
  terms8=basis(uv[:,0],uv[:,1],8);co8=np.linalg.lstsq(design(uv,terms8),pup['local'][:,:2],rcond=None)[0];U=u0;V=v0;dxdu=dxdv=dydu=dydv=np.zeros_like(U); dxdu=np.zeros_like(U);dxdv=np.zeros_like(U);dydu=np.zeros_like(U);dydv=np.zeros_like(U)
  for c,(i,j) in zip(co8,terms8):
   if i: dxdu+=c[0]*i*U**(i-1)*V**j;dydu+=c[1]*i*U**(i-1)*V**j
   if j: dxdv+=c[0]*j*U**i*V**(j-1);dydv+=c[1]*j*U**i*V**(j-1)
  Jfit=abs(dxdu*dydv-dxdv*dydu)*surf_factor(center[:,0],center[:,1]);Jcloud=area[sel]/wt[sel];ok=np.isfinite(Jfd)&(Jfd>0)
  fdrows.append({'h':float(hh),'valid':int(ok.sum()),'Jfit_vs_FD_p50_abs_rel':float(np.percentile(abs(Jfit[ok]/Jfd[ok]-1),50)),'Jfit_vs_FD_p95_abs_rel':float(np.percentile(abs(Jfit[ok]/Jfd[ok]-1),95)),'Jfit_vs_FD_max_abs_rel':float(np.max(abs(Jfit[ok]/Jfd[ok]-1))),'Jcloud_vs_FD_p50_abs_rel':float(np.percentile(abs(Jcloud[ok]/Jfd[ok]-1),50)),'Jcloud_vs_FD_p95_abs_rel':float(np.percentile(abs(Jcloud[ok]/Jfd[ok]-1),95)),'Jcloud_vs_FD_max_abs_rel':float(np.max(abs(Jcloud[ok]/Jfd[ok]-1)))})
 res['independent_finite_difference_jacobian']=fdrows;return res
levels=[fit_level(64,128),fit_level(128,128),fit_level(128,256)]
res={'identity':'v57 f5/m61/node21 pupil mapping Jacobian / apodization diagnostic','lambda_nm':lam,'order':order,'NA':na,'source_parameter':'nr,nphi are source direction-cosine/NA sampling, not image pupil grid spacing','mapping':'fit camera-local x,y as functions of source direction cosines u,v; J_surface=abs(det d(x,y)/d(u,v))*sqrt(1+zx^2+zy^2); compare with Delaunay triangle area / source weight','levels':levels,'source_table_sha256':hashlib.sha256(tabpath.read_bytes()).hexdigest().upper(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'limits':['Delaunay cell J is only an empirical ray-cloud quadrature reference. Finite-difference ray mapping is an independent local Jacobian check, but its own step-size convergence and edge behavior must be assessed.','This estimates the conditional equal-angular-power source apodization, not a measured fiber near/far-field distribution.']}
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/apodization_jacobian_m61_f5_365p5_v1';out.mkdir(parents=True,exist_ok=True);p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({'levels':[{k:v for k,v in L.items() if k!='levels'}|{'fit_levels':L['levels'],'fd':L['independent_finite_difference_jacobian']} for L in levels]},indent=2));print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
