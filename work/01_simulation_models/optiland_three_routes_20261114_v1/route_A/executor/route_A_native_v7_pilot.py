from __future__ import annotations
import os,sys,json,math,hashlib,time,csv,warnings,traceback,copy
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from threadpoolctl import threadpool_limits
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
TASK=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1'
MOTHER=TASK/'mother/executor'
for p in (MOTHER,MOTHER/'upstream',MOTHER/'upstream/step1'): sys.path.insert(0,str(p))
import build_entrance_native_isolated_v1 as N
import baseline_coarse_native_v1 as C
from optiland import optic
from optiland.rays import RealRays
from optiland.physical_apertures import RectangularAperture,OffsetRadialAperture
from optiland.interactions.diffractive_model import DiffractiveInteractionModel
TASK_ID='TASK_OPTILAND_THREE_ROUTES_20261114_01_A'
SURFACES=['echelle','prism_entry','prism_exit','cross_grating','camera_OAP','CCD']
def unit(v):
 a=np.asarray(v,float); return a/np.linalg.norm(a,axis=-1,keepdims=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(path,obj): Path(path).write_text(json.dumps(obj,indent=2,ensure_ascii=False,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item() if isinstance(x,np.generic) else str(x))+'\n',encoding='utf-8')
class RouteAReflectiveGrating(DiffractiveInteractionModel):
 model_id='STACK_routeA_reflective_grating_masked_v1'
 def interact_real_rays(self,rays):
  nx,ny,nz=self.geometry.surface_normal(rays); gx,gy,gz=self.geometry.grating_vector(rays)
  n=np.stack([np.asarray(nx,float),np.asarray(ny,float),np.asarray(nz,float)],axis=-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
  g=np.stack([np.asarray(gx,float),np.asarray(gy,float),np.asarray(gz,float)],axis=-1); g-=np.sum(g*n,axis=-1,keepdims=True)*n; g/=np.linalg.norm(g,axis=-1,keepdims=True)
  s=np.stack([np.asarray(rays.L,float),np.asarray(rays.M,float),np.asarray(rays.N,float)],axis=-1); s/=np.linalg.norm(s,axis=-1,keepdims=True)
  inc=np.sum(s*n,axis=-1); wl=np.asarray(rays.w,float); per=float(np.asarray(self.geometry.grating_period,float)); order=float(np.asarray(self.geometry.grating_order,float))
  tang=s-inc[...,None]*n-order*wl[...,None]/per*g; rad=1.-np.sum(tang*tang,axis=-1); prop=rad>=-1e-12
  # Keep invalid orders in the population, assign zero weight, and give the dead ray a finite mirror direction for later surfaces.
  refl=s-2*inc[...,None]*n; root=np.sqrt(np.maximum(rad,0.)); out=np.where(prop[...,None],tang-np.sign(inc)[...,None]*root[...,None]*n,refl)
  rays.L=out[:,0]; rays.M=out[:,1]; rays.N=out[:,2]
  if np.any(~prop): rays.i=np.asarray(rays.i,float).copy(); rays.i[~prop]=0.
  self._routeA_last_nonprop=~prop
  return self._apply_coating_and_bsdf(rays,nx,ny,nz)
 def interact_paraxial_rays(self,rays): raise NotImplementedError('RealRays only')
 def to_dict(self):
  d=super().to_dict(); d.update({'model_id':self.model_id,'period_unit':'um','wavelength_unit':'um','nonpropagating_orders':'preserved with zero intensity and finite specular placeholder direction'}); return d

def grating_layout(din,target,preferred_cross,period_um):
 din=unit(din); target=unit(target); cross=unit(preferred_cross-np.dot(preferred_cross,din)*din)
 n0=unit(din-target)
 a=0.4/period_um
 t1=unit(np.cross(n0,din)); t2=unit(np.cross(din,t1))
 b1=unit(np.cross(target,preferred_cross)); b2=unit(np.cross(target,b1))
 def vectors(x):
  n=unit(n0+x[0]*t1+x[1]*t2)
  g0=cross-np.dot(cross,n)*n
  if np.linalg.norm(g0)<1e-10: g0=preferred_cross-np.dot(preferred_cross,n)*n
  gp=unit(g0); gt=unit(np.cross(n,gp)); phi=x[2]
  g=unit(math.cos(phi)*gp+math.sin(phi)*gt)
  inc=np.dot(din,n); tangent=din-inc*n-a*g; rad=1-np.dot(tangent,tangent)
  out=tangent-np.sign(inc)*math.sqrt(max(0.,rad))*n
  return n,g,out,rad,inc
 def fn(x):
  n,g,out,rad,inc=vectors(x)
  if rad<0: return np.array([10+abs(rad),10+abs(rad),x[0]*1e-8,x[1]*1e-8,x[2]*1e-8])
  return np.array([np.dot(out-target,b1),np.dot(out-target,b2),x[0]*1e-8,x[1]*1e-8,x[2]*1e-8])
 sol=least_squares(fn,[0.,0.,0.],xtol=1e-14,ftol=1e-14,gtol=1e-14,max_nfev=1500)
 n,g,out,rad,inc=vectors(sol.x)
 lx=-g; ly=unit(np.cross(n,lx)); basis=np.column_stack([lx,ly,n])
 return {'normal_design':n,'grating_vector_design':g,'groove_direction_design':ly,'outgoing_design':out,'pointing_residual':float(np.linalg.norm(out-target)),'radicand':float(rad),'incidence_cosine':float(inc),'euler_opt':Rotation.from_matrix(N.make_context()['H'].T@basis).as_euler('xyz'),'basis_design':basis,'solver_x':sol.x.tolist(),'solver_status':int(sol.status)}

def make_candidate_model(ctx,m,density,q,layout,detector_scale=True):
 F=ctx['F']; H=ctx['H']; mats=ctx['mat']; model=N.screen.cm.upstream.build_system(ctx['P'],F,mats,int(m),'dispersive_CaF2',ctx['faces'][0][1],ctx['faces'][1][1],N.screen.cm.upstream.sellmeier_nm(400.,mats))
 # Candidate cross-grating is 25 mm beyond the frozen CaF2 exit reference center along representative chief ray.
 gpos=np.asarray(ctx['_routeA_grating_pos'],float); p=H.T@gpos; eu=layout['euler_opt']
 model.surfaces.add(index=len(model.surfaces),surface_type='grating',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(eu[0]),ry=float(eu[1]),rz=float(eu[2]),grating_order=int(q),grating_period=1000.0/float(density),groove_orientation_angle=math.pi/2,material='mirror',aperture=RectangularAperture(-70.,70.,-70.,70.),comment=f'Route A reflective cross grating {density:g} lines/mm, branch q={q}; 140x140 mm clear aperture')
 model.surfaces[-1].interaction_model=RouteAReflectiveGrating(parent_surface=model.surfaces[-1],is_reflective=True,coating=None,bsdf=None)
 cam=copy.deepcopy(layout['camera']); det=copy.deepcopy(layout['detector'])
 if detector_scale:
  cam['clear_radius_mm']=74.0
  det['pixels']=[10368,10368]; det['pixel_um']=13.5; det['physical_extent_u_v_mm']=[139.968,139.968]
 Rloc=np.column_stack([unit(cam['ex']),unit(cam['ey']),unit(cam['axis'])]); vv=H.T@cam['vertex_design_mm']; er=Rotation.from_matrix(H.T@Rloc).as_euler('xyz')
 model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(vv[0]),y=float(vv[1]),z=float(vv[2]),rx=float(er[0]),ry=float(er[1]),rz=float(er[2]),radius=cam['radius_mm'],conic=-1.,material='mirror',aperture=OffsetRadialAperture(cam['clear_radius_mm'],offset_x=cam['offset_mm'],offset_y=0.),comment='Native camera OAP; clear diameter 148 mm, f=450 mm')
 D=det; center=np.asarray(D['center_design_mm']); normal=unit(D['normal_design']); main=unit(D['main_axis_design']); cross=unit(D['cross_axis_design'])
 if np.linalg.det(np.column_stack([main,cross,normal]))<0: cross=-cross
 ep=Rotation.from_matrix(H.T@np.column_stack([main,cross,normal])).as_euler('xyz'); co=H.T@center; hu,hv=np.asarray(D['pixels'])*D['pixel_um']/2000.
 model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(co[0]),y=float(co[1]),z=float(co[2]),rx=float(ep[0]),ry=float(ep[1]),rz=float(ep[2]),material='air',aperture=RectangularAperture(-hu,hu,-hv,hv),comment='Fixed physical CCD; 139.968x139.968 mm, 13.5 um sampling')
 return model,det

def run_condition(ctx,scene,m,wl,density,q,layout,keep=True,raw_name=None):
 model,D=make_candidate_model(ctx,m,density,q,layout)
 H=ctx['H']; pos0=scene['mirror_hit_design_mm']; d0=scene['mirror_output_direction_design']; p=(H.T@pos0.T).T; d=(H.T@d0.T).T
 r=RealRays(x=p[:,0],y=p[:,1],z=p[:,2],L=d[:,0],M=d[:,1],N=d[:,2],intensity=scene['weight_after_checked_front_obstructions'].copy(),wavelength=np.full(len(p),wl/1000.))
 positions=[pos0.copy()]; dirs=[unit(d0)]; weights=[np.asarray(r.i,float).copy()]; reasons=np.full(len(p),'usable_after_entrance',dtype='U48'); nonprop=np.zeros(len(p),bool); early=np.zeros(len(p),bool); prism_block=np.zeros(len(p),bool); oap_return=np.zeros(len(p),bool); grating_early=np.zeros(len(p),bool); forward_mm=[]
 for si,surf in enumerate(model.surfaces[1:]):
  before=np.asarray(r.i,float).copy()
  with warnings.catch_warnings(): warnings.simplefilter('ignore',RuntimeWarning); surf.trace(r)
  # Cross grating branches that do not propagate are retained at this surface with zero intensity.
  if si==3: nonprop=np.asarray(getattr(surf.interaction_model,'_routeA_last_nonprop',np.zeros(len(p),bool)),bool)
  nowp=(H@np.column_stack([r.x,r.y,r.z]).T).T; nowd=unit((H@np.column_stack([r.L,r.M,r.N]).T).T); noww=np.asarray(r.i,float).copy()
  segvec=nowp-positions[-1]; segdist=np.sum(segvec*dirs[-1],axis=1); forward_mm.append(segdist); back=(before>0)&(~np.isfinite(segdist)|(segdist<=1e-8));
  if np.any(back): r.i[back]=0.; noww=np.asarray(r.i,float).copy(); reasons[back]='nonforward_surface_intersection'
  if si < 3:
   # A large finite grating must not obstruct any upstream segment before its assigned encounter.
   nn=unit(layout['normal_design']); gp=np.asarray(layout['cross_grating_position_design_mm']); den=segvec@nn; tt=np.divide((gp-positions[-1])@nn,den,out=np.full(len(p),np.inf),where=np.abs(den)>1e-14); hp=positions[-1]+tt[:,None]*segvec; bb=np.asarray(layout['basis_design'],float); gu=(hp-gp)@bb[:,0]; gv=(hp-gp)@bb[:,1]; grating_early|=(tt>1e-9)&(tt<1-1e-9)&(np.abs(gu)<=70.)&(np.abs(gv)<=70.)&(before>0)
  if si >= 4:
   # Return-path intercepts with the CaF2 faces, entrance OAP, and the moved CCD plane.
   A=positions[-1]; Bp=nowp; sv=Bp-A
   for hn,fc,_entry in ctx['faces']:
    hn=unit(hn); den=sv@hn; tt=np.divide((fc-A)@hn,den,out=np.full(len(p),np.inf),where=np.abs(den)>1e-14); hp=A+tt[:,None]*sv; fu,fv,_,_=N.cm.upstream.face_frame(hn,ctx['F']['main'],ctx['H']); uv=np.column_stack([(hp-fc)@fu,(hp-fc)@fv]); prism_block|=(tt>1e-9)&(tt<1-1e-9)&(np.abs(uv[:,0])<=25.)&(np.abs(uv[:,1])<=20.)&(before>0)
   loc=(ctx['B'].T@(A-ctx['vertex_design']).T).T; dl=(ctx['B'].T@sv.T).T; qa=-(dl[:,0]**2+dl[:,1]**2)/(4*ctx['f']); qb=dl[:,2]-(loc[:,0]*dl[:,0]+loc[:,1]*dl[:,1])/(2*ctx['f']); qc=loc[:,2]-(loc[:,0]**2+loc[:,1]**2)/(4*ctx['f']); disc=qb*qb-4*qa*qc; sq=np.sqrt(np.maximum(disc,0)); r1=np.divide(-qb-sq,2*qa,out=np.full(len(p),np.nan),where=np.abs(qa)>1e-14); r2=np.divide(-qb+sq,2*qa,out=np.full(len(p),np.nan),where=np.abs(qa)>1e-14); rt=np.where((r1>1e-8)&(r1<1-1e-8),r1,np.where((r2>1e-8)&(r2<1-1e-8),r2,np.nan)); xx=loc[:,0]+rt*dl[:,0]; yy=loc[:,1]+rt*dl[:,1]; oap_return|=np.isfinite(rt)&(((xx-25.)**2+yy**2)<=12.5**2)&(before>0)
   if si==4:
    Dplane=layout['detector']; cn=unit(Dplane['normal_design']); cc=np.asarray(Dplane['center_design_mm']); tdet=np.divide((cc-A)@cn,sv@cn,out=np.full(len(p),np.inf),where=np.abs(sv@cn)>1e-14); ph=A+tdet[:,None]*sv; uu=(ph-cc)@unit(Dplane['main_axis_design']); vv=(ph-cc)@unit(Dplane['cross_axis_design']); hx,hy=np.asarray(Dplane['pixels'])*Dplane['pixel_um']/2000.; early|=(tdet>1e-9)&(tdet<1-1e-9)&(np.abs(uu)<=hx)&(np.abs(vv)<=hy)&(before>0)
   block=(prism_block|oap_return|early|grating_early)&(before>0)
   if np.any(block): r.i[block]=0.; noww=np.asarray(r.i,float).copy(); reasons[block & prism_block]='return_prism_obstruction'; reasons[block & oap_return]='entrance_OAP_return_obstruction'; reasons[block & early]='CCD_intercept_before_camera'; reasons[block & grating_early]='cross_grating_obstructs_upstream_path'
  reason=(before>0)&(noww<=0)
  if si==3: reasons[reason & nonprop]='cross_grating_nonpropagating_order'; reasons[reason & ~nonprop]='cross_grating_aperture_or_no_hit'
  else: reasons[reason]='native_surface_aperture_or_no_intersection'
  positions.append(nowp); dirs.append(nowd); weights.append(noww)
  if si==3:
   nn=unit(layout['normal_design']); gg=unit(layout['grating_vector_design']); inc0=np.sum(dirs[-2]*nn,axis=1); tang0=dirs[-2]-inc0[:,None]*nn-(float(q)*float(wl)/1000.)/(1000./float(density))*gg; rad0=1.-np.sum(tang0*tang0,axis=1); prop0=rad0>=-1e-12; refl0=dirs[-2]-2*inc0[:,None]*nn; exp0=np.where(prop0[:,None],tang0-np.sign(inc0)[:,None]*np.sqrt(np.maximum(rad0,0.))[:,None]*nn,refl0); direction_resid=float(np.max(np.linalg.norm(nowd[before>0]-exp0[before>0],axis=1))) if np.any(before>0) else 0.
 # CCD coordinates; last surface position is active detector hit or invalid; preserve masks from native intensity and aperture.
 Dside=np.asarray(D.get('physical_extent_u_v_mm',[139.968,139.968])); cc=np.asarray(D['center_design_mm']); delta=positions[-1]-cc; u=delta@unit(D['main_axis_design']); v=delta@unit(D['cross_axis_design']); pitch=.0135; finite=np.isfinite(u)&np.isfinite(v); pix=np.full((len(u),2),-1,dtype=np.int32); pix[finite,0]=np.floor(u[finite]/pitch+10368/2).astype(np.int32); pix[finite,1]=np.floor(v[finite]/pitch+10368/2).astype(np.int32); alive=(weights[-1]>0)&finite; inside=alive&(np.abs(u)<=Dside[0]/2)&(np.abs(v)<=Dside[1]/2)
 filename=raw_name or f'routeA_v7_pilot_d{density:g}_q{q:+d}_m{m:03d}_wl{wl:.6f}.npz'
 if keep:
  np.savez_compressed(HERE/'raw'/filename,task_id=np.asarray(TASK_ID),density_lines_mm=np.float64(density),cross_order=np.int16(q),echelle_order=np.int16(m),wavelength_nm=np.float64(wl),fiber_id=scene['fiber_id'],core_id=scene['core_id'],pupil_id=scene['mirror_id'],source_weight_fullNA=scene['input_weight_full_source'],weight_after_entrance=scene['weight_after_oap'],weight_after_front_obstruction=scene['weight_after_checked_front_obstructions'],position_design_mm=np.stack(positions,axis=1),direction_design=np.stack(dirs,axis=1),weight_by_surface=np.stack(weights,axis=1),forward_distance_by_segment_mm=np.stack(forward_mm,axis=1),cross_grating_nonpropagating=nonprop,return_prism_obstruction=prism_block,entrance_OAP_return_obstruction=oap_return,early_CCD_intercept=early,cross_grating_upstream_obstruction=grating_early,loss_reason=reasons,ccd_uv_mm=np.column_stack([u,v]),pixel_index=pix,ccd_active=inside)
 return {'order':int(m),'wavelength_nm':float(wl),'density_lines_mm':float(density),'cross_order':int(q),'rays':len(p),'fullNA_source_weight':{str(f):float(scene['input_weight_full_source'][scene['fiber_id']==f].sum()) for f in range(1,6)},'entrance_weight':{str(f):float(scene['weight_after_oap'][scene['fiber_id']==f].sum()) for f in range(1,6)},'weight_after_cross_grating':{str(f):float(weights[4][scene['fiber_id']==f].sum()) for f in range(1,6)},'weight_at_camera_OAP':{str(f):float(weights[5][scene['fiber_id']==f].sum()) for f in range(1,6)},'weight_at_CCD':{str(f):float(weights[6][scene['fiber_id']==f].sum()) for f in range(1,6)},'inside_CCD':{str(f):float(weights[-1][(scene['fiber_id']==f)&inside].sum()) for f in range(1,6)},'nonprop_rays':int(nonprop.sum()),'ccd_positive_count':int(alive.sum()),'ccd_inside_count':int(inside.sum()),'local_uv_bounds_mm':[[float(np.nanmin(u[alive])) if alive.any() else None,float(np.nanmax(u[alive])) if alive.any() else None],[float(np.nanmin(v[alive])) if alive.any() else None,float(np.nanmax(v[alive])) if alive.any() else None]],'surface_labels':['entrance_OAP','echelle','prism_entry','prism_exit','cross_grating','camera_OAP','CCD'],'layout_residual':layout['pointing_residual'],'native_cross_grating_direction_residual':float(locals().get('direction_resid',float('nan'))),'minimum_forward_segment_mm_among_transmitted':float(min(np.min(f[(weights[i]>0)&(weights[i+1]>0)]) for i,f in enumerate(forward_mm) if np.any((weights[i]>0)&(weights[i+1]>0)))) if any(np.any((weights[i]>0)&(weights[i+1]>0)) for i in range(len(forward_mm))) else None,'return_prism_block_count':int(prism_block.sum()),'entrance_OAP_return_count':int(oap_return.sum()),'early_CCD_intercept_count':int(early.sum()),'cross_grating_upstream_obstruction_count':int(grating_early.sum()),'raw_file':filename}

def main():
 import argparse
 ap=argparse.ArgumentParser(); ap.add_argument('--pilot',action='store_true'); ap.add_argument('--full-density',type=float); ap.add_argument('--full-q',type=int,default=1); args=ap.parse_args()
 ctx=N.make_context(); scene=C.make_scene(ctx,4,8,2,24)
 # Store/hash the exact new-task inherited inputs and shared-source dependencies before execution.
 if not hasattr(ctx,'get'): raise RuntimeError('context invalid')
 # Baseline representative ray from fully traced shared system, built from same full-NA source quadrature.
 ref=C.direct_scene_trace(ctx,scene,400.0,65)
 core=C.disk(4,8,.1); pupil=C.disk(2,24,12.5); ix=np.where((scene['fiber_id']==3)&(scene['core_id']==int(np.argmin(np.linalg.norm(core,axis=1)))))[0]; ri=int(ix[np.argmin(np.linalg.norm(pupil[scene['mirror_id'][ix]],axis=1))])
 pexit=ref['position_design_mm'][ri,3]; din=unit(ref['direction_design'][ri,3]); gpos=pexit+150.*din
 main=unit(ctx['F']['main']); cross=unit(np.asarray(ctx['F']['cross_hint'])-np.dot(ctx['F']['cross_hint'],din)*din)
 target=unit(math.cos(math.radians(30.))*din+math.sin(math.radians(30.))*cross)
 # Move OAP+CCD as one rigid group to a public 30-degree folded chief path; do not refocus/re-aim per order or wavelength.
 oldcam=copy.deepcopy(ctx['camera']); olddet=copy.deepcopy(ctx['detector']); rot,_=Rotation.align_vectors(target[None,:],unit(oldcam['axis'])[None,:]); R=rot.as_matrix(); patch=gpos+200.*target
 cam=copy.deepcopy(oldcam); cam['axis']=unit(R@unit(oldcam['axis'])); cam['ex']=unit(R@unit(oldcam['ex'])); cam['ey']=unit(R@unit(oldcam['ey'])); cam['patch_center_design_mm']=patch; cam['vertex_design_mm']=patch+R@(np.asarray(oldcam['vertex_design_mm'])-np.asarray(oldcam['patch_center_design_mm']))
 det=copy.deepcopy(olddet); det['center_design_mm']=patch+R@(np.asarray(olddet['center_design_mm'])-np.asarray(oldcam['patch_center_design_mm'])); det['normal_design']=unit(R@unit(olddet['normal_design'])); det['main_axis_design']=unit(R@unit(olddet['main_axis_design'])); det['cross_axis_design']=unit(R@unit(olddet['cross_axis_design'])); det['pixels']=[10368,10368]; det['pixel_um']=13.5; det['physical_extent_u_v_mm']=[139.968,139.968]
 ctx['_routeA_grating_pos']=gpos
 dump(HERE/'checkpoints'/'routeA_chief_layout_source_v5.json',{'source_condition':{'m':65,'wavelength_nm':400.,'fiber_id':3,'representative_core_id':int(scene['core_id'][ri]),'representative_pupil_id':int(scene['mirror_id'][ri]),'source_direction_design':din,'prism_exit_position_design_mm':pexit,'cross_grating_position_design_mm':gpos,'camera_patch_design_mm':patch,'target_direction_design':target,'preferred_cross_direction':cross,'fixed_fold_deg':30.0,'cross_grating_distance_after_prism_exit_mm':150.,'camera_patch_distance_after_grating_mm':200.},'camera':cam,'detector':det,'route':'frozen entrance OAP + echelle + CaF2 prism + reflective cross-grating + rigidly relocated native camera OAP/CCD'})
 densities=[25.,50.,75.,100.]
 if args.full_density is not None: densities=[float(args.full_density)]
 results=[]
 with threadpool_limits(limits=1):
  for density in densities:
   layout=grating_layout(din,target,cross,1000./density); layout['density_lines_mm']=density; layout['cross_grating_position_design_mm']=gpos.tolist(); layout['candidate_surface_size_mm']=[140.,140.]; layout['camera']=cam; layout['detector']=det; layout['fixed_fold_deg']=30.0
   dump(HERE/'models'/f'routeA_candidate_d{density:g}_v7.json',layout)
   if args.pilot:
    cases=[(131,200.0),(65,400.0),(44,599.9)]
    for m,wl in cases:
     for branch in (0,-2,-1,1,2):
      try:
       rec=run_condition(ctx,scene,m,wl,density,branch,layout,True);results.append(rec); print(json.dumps({'event':'pilot_complete','branch':branch,**rec},separators=(',',':')),flush=True)
      except Exception as e:
       er={'density_lines_mm':density,'order':m,'cross_order':branch,'wavelength_nm':wl,'status':'ERROR','exception':repr(e),'traceback':traceback.format_exc()};dump(HERE/'logs'/f'pilot_error_v3_d{density:g}_q{branch:+d}_m{m:03d}_wl{wl:.2f}.json',er); print(json.dumps(er),flush=True)
  if results: dump(HERE/'results'/'routeA_pilot_candidates_v7_d{density:g}.json',results)
  if args.full_density is not None:
   density=float(args.full_density); layout=json.loads((HERE/'models'/f'routeA_candidate_d{density:g}_v7.json').read_text(encoding='utf-8')); summary=[]
   for order in ctx['intervals']:
    m=int(order['m']); low=float(order['lo']); high=float(order['hi']); waves=np.linspace(low,high,17); waves[-1]=np.nextafter(high,low)
    for li,wl in enumerate(waves):
     raw=HERE/'raw'/f'routeA_formal_v6_d{density:g}_q{args.full_q:+d}_m{m:03d}_wl{li:02d}.npz'; cp=HERE/'checkpoints'/f'routeA_formal_v6_d{density:g}_q{args.full_q:+d}_m{m:03d}_wl{li:02d}.json'
     if raw.exists() and cp.exists() and json.loads(cp.read_text(encoding='utf-8')).get('sha256')==sha(raw): rec=json.loads(cp.read_text(encoding='utf-8'))
     else:
      rec=run_condition(ctx,scene,m,float(wl),density,args.full_q,layout,True,raw.name); new=HERE/'raw'/raw.name; rec['sha256']=sha(new); dump(cp,rec)
     summary.append(rec); print(json.dumps({'event':'full_condition_complete','order':m,'lambda_index':li,'lambda_nm':float(wl),'density_lines_mm':density,'q':args.full_q,'inside_ccd_by_fiber':rec['inside_CCD'],'sha256':rec.get('sha256')},separators=(',',':')),flush=True)
   dump(HERE/'results'/f'routeA_full_summary_v6_d{density:g}_q{args.full_q:+d}_v6.json',summary)
if __name__=='__main__':
 try: main()
 except Exception:
  p=Path(__file__).resolve().parent/'logs'/'routeA_fatal_v6.txt';p.write_text(traceback.format_exc(),encoding='utf-8');raise
