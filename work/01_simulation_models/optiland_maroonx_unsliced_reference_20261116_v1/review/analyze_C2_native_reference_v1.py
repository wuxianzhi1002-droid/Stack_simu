"""Root C2 local native->CCD/pupil/line diagnostic, no native solve. Full denominators retained."""
from pathlib import Path
import json,hashlib,importlib.util,numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
P=load('profile_geometry',T/'review/geometric_reference_profile_v1.py');I=load('independent_bins',T/'review/independent_pixel_bin_profile_v1.py');B=load('bodies',T/'review/B3_global_body_controls_v1.py');K=load('polygon',T/'review/angular_reference_kernel_v2.py')
functions=[('primary',lambda x,y:B.B.shell_hit(x,y,np.zeros(3),np.eye(3),B.f,[B.off,0],300,30)),('echelle',lambda x,y:B.B.slab_hit(x,y,B.G,B.GB,250,100,30)),('fold',lambda x,y:B.B.slab_hit(x,y,B.C,B.FB,180,10,30)),('relay',lambda x,y:B.B.shell_hit(x,y,B.RV,B.RB,B.f,[B.off,0],300,30))]+[(name+'_glass',lambda x,y,eq=g['eq']:B.poly_hit(x,y,eq)) for name,g in B.GL.items()]

def analyze(p3,arm,lam,ncore,nangle,cal,save_path=None):
 p3=Path(p3);sha=hashlib.sha256(p3.read_bytes()).hexdigest()
 with np.load(p3) as d:
  ids={k:d[k].copy() for k in ['ray_id','source_row_id','fiber_id','core_id','angle_id','source_weight','is_geometry_control','accepted_branch','source_lambda_nm','echelle_order']};p=d['positions'][:,-1];di=d['directions'][:,-1];active=d['valid'][:,-1].astype(bool);ct=ids['is_geometry_control'].astype(bool);q=P.mapping(arm,p,di,active);a=next(a for a in P.G['arms'] if a['name']==arm);z=np.array(a['nominal_axis_global']);x=np.array(a['x_axis_global']);y=np.cross(z,x);U=np.column_stack([x,y]);C=np.array(a['lens_center_mm']);fr=P.CF[arm];pose=P.POSE[arm+'_pose'];de,tx,ty=[pose[k] for k in ['delta_mm','dz_dx','dz_dy']]
  den=di@z;t=((C-p)@z)/den;L=p+t[:,None]*di;A=(L-C)@U;V=(di@U)/den[:,None]-A/275.;Z=(275.+de+tx*A[:,0]+ty*A[:,1])/(1-tx*V[:,0]-ty*V[:,1]);expected=C+(A+Z[:,None]*V)@U.T+Z[:,None]*z;post=V@U.T+z;post/=np.linalg.norm(post,axis=1)[:,None];res=max(float(np.max(np.abs(expected[active]-q['hit'][active]))),float(np.max(np.abs(post[active]-q['post'][active]))));body=[]
  for j,(u,v) in enumerate([(p,q['lens_hit']),(q['lens_hit'],q['hit'])]):
   for name,fn in functions:
    h=fn(u[active],v[active])
    if h.any():body.append(dict(segment=j,body=name,count=int(h.sum())))
  pupil=[];Dmax=0.;groups_ok=True
  for fi in range(1,6):
   for ctrl in [False,True]:
    base=(ids['fiber_id']==fi)&(ct==ctrl)
    for ci in np.unique(ids['core_id'][base]):
     sel=base&(ids['core_id']==ci)&active;pts=q['lens_hit'][sel];groups_ok=groups_ok and len(pts)==nangle+int(ctrl);D=float(pdist(pts).max());Dmax=max(Dmax,D);pupil.append(dict(fiber=fi,is_control=ctrl,core_id=int(ci),rays=len(pts),D_mm=D))
  tests=dict(camera_scalar_residual=res<1e-8,complete_active_CCD=np.array_equal(q['inside'],active),all_native_source_accepted=np.array_equal(active,ids['accepted_branch'].astype(bool)),declared_bodies=not body,pupil_groups=groups_ok and len(pupil)==5*(2*ncore+1),pupil_F2=275./Dmax>=2,full_population=len(active)==10*ncore*nangle+5*(ncore+1)*(nangle+1))
  fibers=[];hulls=[];profile_arrays={}
  for fi in range(1,6):
   fid=ids['fiber_id']==fi;science=fid&~ct;sel=science&active;w=ids['source_weight'][sel];chief,r=P.wavelength_gradient(cal,lam,fi);offset=(q['uv'][sel]-chief)@r;pr=[I.bin_profile(offset,w,r,s) for s in [.00005,.000025]];allpts=q['uv'][fid&active];hulls.append(allpts[ConvexHull(allpts).vertices]);centroid=np.average(q['uv'][sel],axis=0,weights=w);inputw=float(ids['source_weight'][science].sum());ccd=float(ids['source_weight'][science&q['inside']].sum());tests[f'fiber{fi}_inputCCD']=abs(inputw-1)<1e-12 and abs(ccd-.4)<1e-12
   fibers.append(dict(fiber=fi,source_power=inputw,CCD_power=ccd,centroid_uv_pixel=(centroid/.015).tolist(),chief_uv_pixel=(chief/.015).tolist(),lambda_gradient_nm_per_mm=r.tolist(),profiles=[{k:v for k,v in s.items() if k not in ['x_nm','density_per_nm']} for s in pr],profile_grid_relative_change=abs(pr[-1]['FWHM_nm']-pr[-2]['FWHM_nm'])/pr[-1]['FWHM_nm']))
   profile_arrays[f'fiber{fi}_lambda_offset_nm']=pr[-1]['x_nm'];profile_arrays[f'fiber{fi}_density']=pr[-1]['density_per_nm']
  gaps=[dict(first=i+1,second=j+1,gap_px=float(K.hull_gap(hulls[i],hulls[j])/.015)) for i in range(5) for j in range(i+1,5)]
  if save_path is not None:
   save_path=Path(save_path);save_path.parent.mkdir(parents=True,exist_ok=True)
   if not save_path.exists():np.savez_compressed(save_path,**ids,sampling_config_id=d['sampling_config_id'],native_raw_sha256=np.array(sha),camera_lens_hit_global_mm=q['lens_hit'],camera_post_direction=q['post'],camera_plane_hit_global_mm=q['hit'],camera_plane_uv_mm=q['uv'],camera_ccd_inside=q['inside'],native_valid=active,native_loss_reason=d['loss_reason'],**profile_arrays)
   else:
    with np.load(save_path) as s:assert str(s['native_raw_sha256'])==sha
  return dict(native_B3_raw=str(p3.resolve().relative_to(ROOT)).replace('\\','/'),native_B3_sha256=sha,ncore=ncore,nangle=nangle,arm=arm,lambda_nm=lam,tests={k:bool(v) for k,v in tests.items()},passed=all(tests.values()),world_scalar_max_residual=res,pupil_F_min=275./Dmax,pupil_groups=len(pupil),downstream_body_findings=body,fibers=fibers,same_lambda_gaps=gaps,minimum_same_lambda_gap_px=min(x['gap_px'] for x in gaps),mapped_and_profile_raw=str(Path(save_path).resolve().relative_to(ROOT)).replace('\\','/') if save_path else None,scope='One wavelength full source CCD/point-pupil/same-lambda envelope and geometric pixel-profile only. Same-lambda gap is not full interorder spectral-envelope convergence; no actual PSF or blind spectrum extraction.')
