from __future__ import annotations
import csv, hashlib, json, math, os, sys, time, warnings
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parents[4]
TASK_ROOT=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1'
BASE=TASK_ROOT/'mother/executor'
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
import build_entrance_native_isolated_v1 as N
import baseline_coarse_native_v1 as C
from optiland import optic
from optiland.rays import RealRays
from optiland.physical_apertures import RectangularAperture

TASK='TASK_OPTILAND_THREE_ROUTES_20261114_01_B'
SCENE=BASE/'raw/baseline_source_scene_32core_48mirror_v1.npz'
SCENE_CP=BASE/'checkpoints/baseline_source_scene_32core_48mirror_v1.json'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def unit(x):
 a=np.asarray(x,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def scalar_unit(x):
 a=np.asarray(x,float);return a/np.linalg.norm(a)
def route_fractions(wl):
 # Geometry bookkeeping only. Actual coating efficiency is separately bounded by catalog intervals.
 r1=1.0 if wl<=295.0 else 0.0 if wl>=315.0 else (315.0-wl)/20.0
 r2=1.0 if wl<=450.0 else 0.0 if wl>=467.0 else (467.0-wl)/17.0
 return {'UV':r1,'MID':(1.0-r1)*r2,'RED':(1.0-r1)*(1.0-r2)}

def frame_for_plane(normal, chief):
 n=scalar_unit(normal);u=scalar_unit(chief-np.dot(chief,n)*n);v=scalar_unit(np.cross(n,u))
 return np.column_stack([u,v,n])

def native_plate(p,d,center,normal,wl_nm,mode,dimensions=(35.6,25.2),thickness=1.05,n_index=1.46,chief=None):
 # Trace the splitter plane / finite substrate using native Optiland standard surfaces.
 n=scalar_unit(normal);basis=frame_for_plane(n,chief if chief is not None else np.mean(d,axis=0));pL=(p-center)@basis;dL=d@basis
 op=optic.Optic(name=f'Route B native dichroic substrate {mode}')
 op.surfaces.add(index=0,surface_type='standard',z=-100.0,material='air',comment='Splitter input reference')
 ap=RectangularAperture(-dimensions[0]/2,dimensions[0]/2,-dimensions[1]/2,dimensions[1]/2)
 if mode=='R':
  op.surfaces.add(index=1,surface_type='standard',z=0.0,material='mirror',aperture=ap,comment='Catalog part finite mirror-face geometric reflection; coating efficiency not represented')
 else:
  # Catalog gives 1.05 mm plate thickness, but substrate glass identity is not specified here.
  # Constant n=1.46 is a geometry-only estimate; no throughput implication.
  from optiland.materials import BaseMaterial
  class PlateIndex(BaseMaterial):
   def _calculate_n(self,wavelength,**kwargs): return np.ones_like(np.asarray(wavelength,float))*float(n_index)
   def _calculate_k(self,wavelength,**kwargs): return np.zeros_like(np.asarray(wavelength,float))
   def to_dict(self):
    x=super().to_dict();x.update({'model':'route_B geometry-only constant substrate index','n':float(n_index),'source':'unknown catalog substrate; assumed only to estimate plate walkoff'});return x
  glass=PlateIndex()
  op.surfaces.add(index=1,surface_type='standard',z=0.0,material=glass,aperture=ap,comment='Catalog splitter entrance interface; index estimated')
  op.surfaces.add(index=2,surface_type='standard',z=float(thickness),material='air',aperture=ap,comment='Catalog splitter exit interface; 1.05 mm nominal thickness')
 r=RealRays(x=pL[:,0].copy(),y=pL[:,1].copy(),z=pL[:,2].copy(),L=dL[:,0].copy(),M=dL[:,1].copy(),N=dL[:,2].copy(),intensity=np.ones(len(pL)),wavelength=np.full(len(pL),float(wl_nm)/1000.))
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  for s in op.surfaces[1:]: s.trace(r)
 q=np.column_stack([r.x,r.y,r.z]);v=np.column_stack([r.L,r.M,r.N]);outp=center+q@basis.T;outd=unit(v@basis.T);alive=np.asarray(r.i,float)>0
 return {'position':outp,'direction':outd,'alive':alive,'basis':basis,'local_hit':q,'local_direction':v,'model':op}

def splitter_specs(ctx,layout='wide'):
 d0=scalar_unit(ctx['si']);patch=np.asarray(ctx['patch_design'],float)
 if layout=='wide': d1,d2=20.0,45.0;axis=scalar_unit(ctx['ci'])
 elif layout=='compact': d1,d2=15.0,35.0;axis=scalar_unit(ctx['ai'])
 else: raise ValueError(layout)
 center1=patch+d1*d0;center2=patch+d2*d0
 b_uv=axis;b_mid=-axis
 n1=scalar_unit(d0-b_uv);n2=scalar_unit(d0-b_mid)
 return {'d0':d0,'patch':patch,'center1':center1,'center2':center2,'b_uv':b_uv,'b_mid':b_mid,'n1':n1,'n2':n2,'layout':layout}

def make_context_and_scene():
 cp=json.loads(SCENE_CP.read_text(encoding='utf-8'))
 if cp.get('sha256')!=sha(SCENE): raise RuntimeError('Frozen mother source scene hash mismatch')
 ctx=N.make_context();a=np.load(SCENE,allow_pickle=False);scene={k:a[k] for k in a.files}
 return ctx,scene

def chief_route_point(ctx,sp,channel,wl_nm=400.0):
 chief=N.trace_front(ctx,np.asarray(ctx['source_center_design'])[None,:],np.asarray(ctx['source_normal_design'])[None,:],wl_nm)
 p=chief['mirror_hit_design_mm'];d=chief['mirror_output_direction_design']
 q1=native_plate(p,d,sp['center1'],sp['n1'],wl_nm,'R' if channel=='UV' else 'T',chief=sp['d0'])
 if channel=='UV': return q1['position'][0]
 q2=native_plate(q1['position'],q1['direction'],sp['center2'],sp['n2'],wl_nm,'R' if channel=='MID' else 'T',chief=sp['d0'])
 return q2['position'][0]

TRANSFORM_CACHE={}
def fixed_channel_transform(ctx,channel,layout='wide'):
 key=(layout,channel)
 if key in TRANSFORM_CACHE:return TRANSFORM_CACHE[key]
 sp=splitter_specs(ctx,layout)
 if channel=='UV': Q=Rotation.align_vectors(sp['b_uv'][None,:],sp['d0'][None,:])[0].as_matrix();canonical=sp['center1']
 elif channel=='MID': Q=Rotation.align_vectors(sp['b_mid'][None,:],sp['d0'][None,:])[0].as_matrix();canonical=sp['center2']
 else: Q=np.eye(3);canonical=sp['center2']
 t=chief_route_point(ctx,sp,channel,400.0)-Q@canonical
 TRANSFORM_CACHE[key]={'Q':Q,'t':t,'canonical':canonical,'reference_wavelength_nm':400.0,'layout':layout,'channel':channel}
 return TRANSFORM_CACHE[key]

def trace_split_route(ctx,scene,wl_nm,channel,layout='wide'):
 sp=splitter_specs(ctx,layout);transform=fixed_channel_transform(ctx,channel,layout);Q=transform['Q'];t=transform['t'];canonical=transform['canonical'];p0=scene['mirror_hit_design_mm'];d0=scene['mirror_output_direction_design'];w0=scene['weight_after_oap'].copy()
 w0*=~scene['fiber_facet_obstruction_mask']
 # D1 is the FF310 45-degree catalog part. R is assigned to UV, T enters D2.
 if channel=='UV':
  q1=native_plate(p0,d0,sp['center1'],sp['n1'],wl_nm,'R',chief=sp['d0']);p=q1['position'];d=q1['direction'];alive=q1['alive'];nominal=route_fractions(wl_nm)['UV'];local={'d1':q1,'d2':None}
  nominal=route_fractions(wl_nm)['UV']
  local={'d1':q1,'d2':None}
 elif channel=='MID':
  q1=native_plate(p0,d0,sp['center1'],sp['n1'],wl_nm,'T',chief=sp['d0']);q2=native_plate(q1['position'],q1['direction'],sp['center2'],sp['n2'],wl_nm,'R',chief=sp['d0']);p=q2['position'];d=q2['direction'];alive=q1['alive']&q2['alive'];nominal=route_fractions(wl_nm)['MID'];local={'d1':q1,'d2':q2}
  nominal=route_fractions(wl_nm)['MID'];local={'d1':q1,'d2':q2}
 elif channel=='RED':
  q1=native_plate(p0,d0,sp['center1'],sp['n1'],wl_nm,'T',chief=sp['d0']);q2=native_plate(q1['position'],q1['direction'],sp['center2'],sp['n2'],wl_nm,'T',chief=sp['d0']);p=q2['position'];d=q2['direction'];alive=q1['alive']&q2['alive'];nominal=route_fractions(wl_nm)['RED'];local={'d1':q1,'d2':q2}
  nominal=route_fractions(wl_nm)['RED'];local={'d1':q1,'d2':q2}
 else: raise ValueError(channel)
 # Rigidly transform each physical branch into a canonical module frame. The same transform is applied to all source/pupil rays.
 pc=(p-t)@Q;dc=d@Q
 geomw=w0*alive.astype(float)
 scene2={'source_position_design_mm':(scene['source_position_design_mm']-t)@Q,'source_direction_design':scene['source_direction_design']@Q,'mirror_hit_design_mm':pc,'mirror_output_direction_design':dc,'weight_after_checked_front_obstructions':geomw*float(nominal),'fiber_id':scene['fiber_id'],'core_id':scene['core_id'],'mirror_id':scene['mirror_id'],'input_weight_full_source':scene['input_weight_full_source'],'weight_after_oap':scene['weight_after_oap']}
 ctx_trace=dict(ctx);ctx_trace['f']=float('nan')
 rec=C.direct_scene_trace(ctx_trace,scene2,float(wl_nm),int(next(x['m'] for x in ctx['intervals'] if float(x['lo'])<=wl_nm<float(x['hi']))))
 D=ctx['detector'];end=rec['position_design_mm'][:,-1];delta=end-np.asarray(D['center_design_mm']);u=delta@N.unit(D['main_axis_design']);v=delta@N.unit(D['cross_axis_design']);half=np.array(D['pixels'])*D['pixel_um']/2000.;alive_ccd=rec['weight_by_surface'][:,-1]>0;inside=alive_ccd&(np.abs(u)<=half[0])&(np.abs(v)<=half[1]);rec.update({'ccd_uv_mm':np.column_stack([u,v]),'ccd_inside':inside,'branch_global_transform_R':Q,'branch_global_translation_mm':t,'transform_reference_wavelength_nm':400.0,'splitter_basis_reference_direction_design':sp['d0'],'route_nominal_split_fraction':float(nominal),'splitter_aperture_alive':alive,'splitter_d1_position_global_mm':local['d1']['position'],'splitter_d1_alive':local['d1']['alive'],'splitter_d2_position_global_mm':local['d2']['position'] if local['d2'] is not None else np.full_like(p,np.nan),'splitter_d2_alive':local['d2']['alive'] if local['d2'] is not None else np.zeros(len(p),bool),'splitter_path_position_global_mm':t+rec['position_design_mm']@Q.T,'route_input_weight_full_NA':w0,'route_geometry_input_weight':geomw*float(nominal),'route_local_scene':scene2})
 return rec

def run_pilots(layout='wide'):
 ctx,scene=make_context_and_scene();picks=[('UV',131,200.0),('UV',92,285.0),('MID',65,400.0),('MID',58,450.0),('RED',44,599.9)]
 out=[]
 with threadpool_limits(limits=1):
  for ch,m,wl in picks:
   fn=OUT/'raw'/f'pilot_{layout}_{ch}_m{m:03d}_{wl:.3f}nm_v3.npz';cp=OUT/'checkpoints'/f'pilot_{layout}_{ch}_m{m:03d}_{wl:.3f}nm_v3.json'
   if cp.exists() and fn.exists():
    old=json.loads(cp.read_text(encoding='utf-8'))
    if old.get('sha256')==sha(fn):out.append(old);continue
   rec=trace_split_route(ctx,scene,wl,ch,layout);m_actual=int(rec['order']);
   np.savez_compressed(fn,task_id=np.asarray(TASK),channel=np.asarray(ch),order=np.int16(m_actual),wavelength_nm=np.float64(wl),fiber_id=scene['fiber_id'],core_id=scene['core_id'],pupil_id=scene['mirror_id'],source_position_design_mm=scene['source_position_design_mm'],source_direction_design=scene['source_direction_design'],input_weight_full_NA=rec['route_input_weight_full_NA'],route_geometry_input_weight=rec['route_geometry_input_weight'],route_nominal_split_fraction=np.float64(rec['route_nominal_split_fraction']),splitter_D1_position_global_mm=rec['splitter_d1_position_global_mm'],splitter_D1_alive=rec['splitter_d1_alive'],splitter_D2_position_global_mm=rec['splitter_d2_position_global_mm'],splitter_D2_alive=rec['splitter_d2_alive'],branch_global_transform_R=rec['branch_global_transform_R'],branch_global_translation_mm=rec['branch_global_translation_mm'],position_module_design_mm=rec['position_design_mm'],position_global_mm=rec['splitter_path_position_global_mm'],direction_module_design=rec['direction_design'],weight_by_surface=rec['weight_by_surface'],alive_by_surface=rec['weight_by_surface']>0,early_CCD_intersection=rec['early_CCD_intersection'],return_prism_intersection=rec['return_prism_intersection'],entrance_OAP_return_intersection=rec['entrance_OAP_return_intersection'],ccd_uv_mm=rec['ccd_uv_mm'],ccd_inside=rec['ccd_inside'])
   row={'task_id':TASK,'layout':layout,'channel':ch,'requested_order':m,'actual_order':m_actual,'wavelength_nm':wl,'status':'COMPLETE','ray_condition_histories':len(scene['fiber_id']),'route_fraction_nominal_geometry_only':rec['route_nominal_split_fraction'],'D1_pass':int(np.sum(rec['splitter_d1_alive'])),'D2_pass':int(np.sum(rec['splitter_d2_alive'])),'CCD_positive_rays':int(np.sum(rec['weight_by_surface'][:,-1]>0)),'CCD_inside_positive_rays':int(np.sum(rec['ccd_inside'])),'branch_translation_mm':rec['branch_global_translation_mm'].tolist(),'branch_rotation':rec['branch_global_transform_R'].tolist(),'raw_file':fn.name,'sha256':sha(fn)}
   cp.write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');out.append(row);print(json.dumps(row,separators=(',',':')),flush=True)
 return out

if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--pilots',action='store_true');ap.add_argument('--layout',choices=['wide','compact'],default='wide');args=ap.parse_args()
 if args.pilots:print(json.dumps(run_pilots(args.layout),ensure_ascii=False,indent=2))
