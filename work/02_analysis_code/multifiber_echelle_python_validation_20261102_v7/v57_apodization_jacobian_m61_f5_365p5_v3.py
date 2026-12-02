from __future__ import annotations
import importlib.util,json,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def load(n,f):
 s=importlib.util.spec_from_file_location(n,HERE/f);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
w=load('wave','wavefront_huygens_pilot.py');tabpath=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(tabpath.read_text(encoding='utf-8'));src=next(x for x in tab['nodes'] if int(x['fiber'])==5 and int(x['node'])==21);origin=np.array([src['field_x_mm'],src['field_y_mm'],0.]);lam=365.5;order=61;na=w.CFG['na'];cam=w.SURF['Camera_OAP'];cx,cy,kx,ky=w.g.curvatures(cam)
def terms(deg):return [(i,j) for t in range(deg+1) for i in range(t,-1,-1) for j in [t-i]]
def design(u,v,T):return np.column_stack([u**i*v**j for i,j in T])
def surf_factor(x,y):
 sl=np.asarray([w.g.sag_gradient(float(a),float(b),cx,cy,kx,ky)[1:3] for a,b in zip(np.ravel(x),np.ravel(y))]);return np.sqrt(1+np.sum(sl*sl,axis=1))
def derivative(co,T,U,V):
 dxdu=np.zeros_like(U);dxdv=np.zeros_like(U);dydu=np.zeros_like(U);dydv=np.zeros_like(U)
 for c,(i,j) in zip(co,T):
  if i: dxdu+=c[0]*i*U**(i-1)*V**j;dydu+=c[1]*i*U**(i-1)*V**j
  if j: dxdv+=c[0]*j*U**i*V**(j-1);dydv+=c[1]*j*U**i*V**(j-1)
 return dxdu,dxdv,dydu,dydv
def fit_level(nr,nphi):
 rays,wt=w.angle_rule(nr,nphi,na);uv=rays[:,:2]/na;pup=w.pupil_data(origin,lam,order,nr,nphi);xy=pup['local'][:,:2];area=pup['area'];weights=pup['weights'];hold=np.arange(len(uv))%5==0;train=~hold;row={'nr':nr,'nphi':nphi,'source_rays':len(rays),'accepted_rays':len(xy),'accepted_weight':pup['accepted_fraction'],'holdout_n':int(hold.sum()),'polynomial_levels':[]}
 for deg in (4,6,8,10):
  T=terms(deg);co=np.linalg.lstsq(design(uv[train,0],uv[train,1],T),xy[train],rcond=None)[0];pred=design(uv[hold,0],uv[hold,1],T)@co;dist=np.linalg.norm(pred-xy[hold],axis=1)*1000;du,dv,ev,fv=derivative(co,T,uv[hold,0],uv[hold,1]);Jfit=abs(du*fv-dv*ev)*surf_factor(pred[:,0],pred[:,1]);Jcloud=(area/weights/np.pi)[hold];rel=Jfit/Jcloud-1;row['polynomial_levels'].append({'degree':deg,'xy_holdout_rms_um':float(np.sqrt(np.mean(dist**2))),'xy_holdout_p95_um':float(np.percentile(dist,95)),'xy_holdout_max_um':float(np.max(dist)),'Jfit_vs_raycell_p50_abs_rel':float(np.percentile(abs(rel),50)),'Jfit_vs_raycell_p95_abs_rel':float(np.percentile(abs(rel),95)),'Jfit_vs_raycell_max_abs_rel':float(np.max(abs(rel)))})
 rng=np.random.default_rng(75061);ids=np.flatnonzero(np.linalg.norm(uv,axis=1)<.85);sel=rng.choice(ids,min(24,len(ids)),replace=False);h=1/250
 def mapuv(U,V):
  pu=U*na;pv=V*na;dirs=np.column_stack((pu,pv,np.sqrt(1-pu*pu-pv*pv)));vals=[]
  for d in dirs:
   q=w.trace_path(origin,d,lam/1000,order);vals.append(q['hits'][-1]['local'][:2] if q['status']=='ok' else [np.nan,np.nan])
  return np.asarray(vals)
 T8=terms(8);co8=np.linalg.lstsq(design(uv[:,0],uv[:,1],T8),xy,rcond=None)[0];U=uv[sel,0];V=uv[sel,1];center=xy[sel];du,dv,ev,fv=derivative(co8,T8,U,V);Jfit=abs(du*fv-dv*ev)*surf_factor(center[:,0],center[:,1]);fd=[]
 for hh in (h,h/2):
  dU=(mapuv(U+hh,V)-mapuv(U-hh,V))/(2*hh);dV=(mapuv(U,V+hh)-mapuv(U,V-hh))/(2*hh);Jfd=abs(dU[:,0]*dV[:,1]-dU[:,1]*dV[:,0])*surf_factor(center[:,0],center[:,1]);Jcloud=area[sel]/weights[sel]/np.pi;ok=np.isfinite(Jfd)&(Jfd>0);fd.append({'h_normalized_direction_cosine':float(hh),'valid':int(ok.sum()),'poly8_vs_FD_p50_abs_rel':float(np.percentile(abs(Jfit[ok]/Jfd[ok]-1),50)) if ok.any() else None,'poly8_vs_FD_p95_abs_rel':float(np.percentile(abs(Jfit[ok]/Jfd[ok]-1),95)) if ok.any() else None,'poly8_vs_FD_max_abs_rel':float(np.max(abs(Jfit[ok]/Jfd[ok]-1))) if ok.any() else None,'raycell_vs_FD_p50_abs_rel':float(np.percentile(abs(Jcloud[ok]/Jfd[ok]-1),50)) if ok.any() else None,'raycell_vs_FD_p95_abs_rel':float(np.percentile(abs(Jcloud[ok]/Jfd[ok]-1),95)) if ok.any() else None,'raycell_vs_FD_max_abs_rel':float(np.max(abs(Jcloud[ok]/Jfd[ok]-1))) if ok.any() else None})
 row['finite_difference_jacobian']=fd;return row
levels=[fit_level(64,128),fit_level(128,128),fit_level(128,256)]
res={'identity':'v57 f5/m61/node21 source-NA mapping Jacobian and conditional apodization diagnostic','lambda_nm':lam,'order':order,'source_NA':na,'clarification':'nr,nphi are source direction-cosine/NA sampling, not an image-pupil raster grid.','method':'Fit camera local x,y as functions of normalized input source direction cosines U=u/NA,V=v/NA. J_surface=abs(det d(x,y)/d(U,V))*sqrt(1+z_x^2+z_y^2); compare with triangulated exit surface area/source weight divided by pi and independent central finite-difference ray maps.','levels':levels,'source_table_sha256':hashlib.sha256(tabpath.read_bytes()).hexdigest().upper(),'wavefront_script_sha256':hashlib.sha256((HERE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'limits':['Equal power per source direction cell is a conditional illumination model; measured fiber radiance/apodization is unavailable.','Delaunay area is empirical ray-cloud quadrature; finite-difference ray map needs step-size and sampling convergence.']}
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/apodization_jacobian_m61_f5_365p5_v3';out.mkdir(parents=True,exist_ok=True);p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(levels,indent=2));print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
