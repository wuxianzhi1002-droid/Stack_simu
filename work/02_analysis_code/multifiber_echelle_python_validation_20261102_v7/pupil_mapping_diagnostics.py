"""Map source direction-cosine cells onto the v57 Camera_OAP exit pupil."""
from __future__ import annotations
import importlib.util,json
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay,ConvexHull
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
spec=importlib.util.spec_from_file_location('wavefront_pilot',HERE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
g=w.g;nd=next(q for q in g.load(ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json')['nodes'] if q['fiber']==1 and q['node']==21);origin=np.array([nd['field_x_mm'],nd['field_y_mm'],0.]);lam_nm=400.;order=56
records=[]
for nr,nphi in ((16,64),(32,64),(32,128)):
 pupil=w.pupil_data(origin,lam_nm,order,nr,nphi);dire,wt=w.angle_rule(nr,nphi,w.CFG['na']);xy=pupil['local'][:,:2];tri=Delaunay(xy);simp=tri.simplices
 p0=xy[simp[:,0]];p1=xy[simp[:,1]];p2=xy[simp[:,2]];cross=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]
 axy=np.abs(cross(p1-p0,p2-p0))/2;uv=dire[:,:2];uv0=uv[simp[:,0]];uv1=uv[simp[:,1]];uv2=uv[simp[:,2]];auv=np.abs(cross(uv1-uv0,uv2-uv0))/2;J=axy/np.maximum(auv,1e-300)
 surfJ=np.sqrt(1+np.sum(np.array([w.g.sag_gradient(x,y,*((lambda q:(q[0],q[1],q[2],q[3]))(w.g.curvatures(w.SURF['Camera_OAP']))))[1:3] for x,y in xy])**2,axis=1))
 area=np.bincount(simp.ravel(),weights=np.repeat((axy*np.mean(surfJ[simp],axis=1))/3,3),minlength=len(xy));hull=ConvexHull(xy);cen=xy.mean(0);ev=np.linalg.eigvalsh(np.cov(xy.T));rho=np.linalg.norm(xy-cen,axis=1)
 rec={'grid':[nr,nphi],'N':len(xy),'local_xy_min_max_mm':[xy.min(0).tolist(),xy.max(0).tolist()],'centroid_mm':cen.tolist(),'covariance_eigenvalues_mm2':ev.tolist(),'covariance_ellipse_axis_ratio':float(np.sqrt(ev[-1]/ev[0])),'rho_percentiles_mm':np.percentile(rho,[0,10,25,50,75,90,99,100]).tolist(),'convex_hull_projected_area_mm2':float(hull.volume),'surface_area_lumped_mm2':float(area.sum()),'surface_jacobian_percentiles':np.percentile(surfJ,[0,10,50,90,100]).tolist(),'triangle_mapping_jacobian_dxy_duv_mm2':np.percentile(J,[0,1,10,50,90,99,100]).tolist(),'area_per_input_power_percentiles_mm2':np.percentile(area/wt,[0,10,50,90,100]).tolist(),'pupil_irradiance_proportional_weight_over_area_percentiles':np.percentile(wt/area,[0,10,50,90,100]).tolist(),'max_boundary_radius_mm':float(rho.max())}
 records.append(rec)
 if (nr,nphi)==(32,128):
  np.savez_compressed(RES/'v57_exit_pupil_mapping_f01n21_400nm_32x128.npz',xy_mm=xy.astype(np.float64),input_direction_cosines=dire[:,:2].astype(np.float64),direction_weights=wt.astype(np.float64),surface_node_area_mm2=area.astype(np.float64),mapping_jacobian_mm2_per_uv=J.astype(np.float64),triangles=simp.astype(np.int32))
  try:
   import matplotlib.pyplot as plt
   fig,ax=plt.subplots(1,3,figsize=(15,4.8),constrained_layout=True)
   sc=ax[0].scatter(xy[:,0],xy[:,1],c=np.log10(wt/area),s=5,cmap='viridis');ax[0].set_title('Exit pupil: log10(power / surface area)');ax[0].set_xlabel('Camera_OAP local x (mm)');ax[0].set_ylabel('local y (mm)');ax[0].set_aspect('equal');fig.colorbar(sc,ax=ax[0],label='log10 relative irradiance')
   sc=ax[1].scatter(dire[:,0],dire[:,1],c=np.log10(area/wt),s=5,cmap='plasma');ax[1].set_title('Source angle to exit pupil Jacobian');ax[1].set_xlabel('input u');ax[1].set_ylabel('input v');ax[1].set_aspect('equal');fig.colorbar(sc,ax=ax[1],label='log10 dA/dPower (mm²)')
   sc=ax[2].scatter(xy[:,0],xy[:,1],c=np.linalg.norm(dire[:,:2],axis=1),s=5,cmap='plasma');ax[2].set_title('Mapped input angular radius');ax[2].set_xlabel('Camera_OAP local x (mm)');ax[2].set_ylabel('local y (mm)');ax[2].set_aspect('equal');fig.colorbar(sc,ax=ax[2],label='input direction-cosine radius')
   fig.savefig(RES/'v57_exit_pupil_mapping_f01n21_400nm_32x128.png',dpi=180);plt.close(fig)
  except Exception as e:rec['plot_error']=str(e)
out={'model':'v57; R1/R2/C OAP, Echelle, three prism pairs, single Camera_OAP; source point from v60 source node table','source':{'fiber':1,'node':21,'field_xy_mm':origin[:2].tolist(),'wavelength_nm':lam_nm,'order':order,'NA':w.CFG['na']},'records':records,'field_warning':'u,v are source launch direction cosines. area/weight estimates exit surface area per source power cell. This is ray mapping, not yet a certified physical irradiance map; coherent source angular distribution and polarization remain assumptions.'}
(RES/'v57_exit_pupil_mapping_diagnostics.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
