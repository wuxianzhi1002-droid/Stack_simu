import sys,json,math,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(HERE))
import build_entrance_native_v1 as N
ctx=N.make_context();old=json.loads((HERE/'results_fullNA_acceptance_v1.json').read_text(encoding='utf-8'))
files=[np.load(HERE/'raw'/f'fullNA_8192_fiber{f}_v1.npz') for f in range(1,6)]
H=ctx['H'];B=ctx['B'];vert=ctx['vertex_design'];si=ctx['si'];srcN=ctx['source_normal_design'];ex=ctx['source_ex_design'];ey=ctx['source_ey_design'];ctr=ctx['source_center_design']
def parent(p):return (B.T@(np.asarray(p)-vert).T).T
# Source endpoint including the complete 400 um cladding circles.
th=math.radians(-15);rot=np.array([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]])
circle=np.asarray([[.2*math.cos(2*math.pi*j/720),.2*math.sin(2*math.pi*j/720)] for j in range(720)])
centers=np.array([-1.6,-.8,0,.8,1.6]);od=[]
for c in centers:
 for uv in circle:
  x,y=rot@np.array([c,0.])+uv;od.append(ctr+x*ex+y*ey)
od=np.asarray(od);source_q=parent(od)
accepted_hit=[];accepted_dir=[];accepted_source=[];perfiber=[]
for f,z in enumerate(files,1):
 m=z['mirror_accepted'].astype(bool);accepted_hit.append(z['mirror_hit_design_mm'][m]);accepted_dir.append(z['mirror_output_direction_design'][m]);accepted_source.append(z['source_position_design_mm'][m])
 h=z['mirror_hit_design_mm'][m];d=z['mirror_output_direction_design'][m];den=d@si
 # old source/input reference plane is optical z=-20 mm, parallel to the frozen incident axis.
 t=(-20.-h@si)/den;forward=t>0
 if not np.all(forward): raise RuntimeError('non-forward OAP-to-input-plane rays')
 g=h+d*t[:,None]
 accepted_hit[-1]=h;accepted_dir[-1]=d
 gq=parent(g);hq=parent(h);sq=parent(z['source_position_design_mm'][m])
 perfiber.append({'fiber_id':f,'accepted_ray_count':int(m.sum()),'parent_source_bounds':{'lo':sq.min(0).tolist(),'hi':sq.max(0).tolist()},'parent_mirror_bounds':{'lo':hq.min(0).tolist(),'hi':hq.max(0).tolist()},'parent_input_reference_bounds':{'lo':gq.min(0).tolist(),'hi':gq.max(0).tolist()}})
# common bounding helpers
def bounds(a):return {'lo_parent_xyz_mm':a.min(0).tolist(),'hi_parent_xyz_mm':a.max(0).tolist(),'span_parent_xyz_mm':(a.max(0)-a.min(0)).tolist()}
hits=np.concatenate(accepted_hit);dirs=np.concatenate(accepted_dir)
den=dirs@si;t=(-20.-hits@si)/den;ref=hits+dirs*t[:,None]
qparts={'fiber_OD_source':source_q,'accepted_OAP_footprint':parent(hits),'accepted_output_at_old_input_plane':parent(ref)}
# Box containment, relative to fixed parent vertex coordinate system.
box={'lo':[-20.,-30.,-10.],'hi':[55.,30.,110.]}
checks={}
for name,a in qparts.items():
 qlo=a.min(0);qhi=a.max(0);checks[name]={'bounds':bounds(a),'within_75x60x120_box':bool(np.all(qlo>=box['lo']) and np.all(qhi<=box['hi'])),'minimum_box_margin_mm':np.minimum(qlo-np.array(box['lo']),np.array(box['hi'])-qhi).tolist()}
# Check both real front-leg segments against each unchanged finite prism face.
def seg_plane_hits(P0,P1):
 out=[]
 for j,(hn,center,entry) in enumerate(ctx['faces'],1):
  hn=hn/np.linalg.norm(hn);fu,fv,_,_=N.cm.upstream.face_frame(hn,ctx['F']['main'],H)
  den=(P1-P0)@hn; num=(center-P0)@hn
  frac=np.divide(num,den,out=np.full_like(num,np.nan),where=np.abs(den)>1e-12)
  hit=P0+frac[:,None]*(P1-P0);uv=np.column_stack([(hit-center)@fu,(hit-center)@fv]);mask=(frac>=0)&(frac<=1)&(np.abs(uv[:,0])<=25)&(np.abs(uv[:,1])<=20)
  out.append({'prism_face':j,'segment_intersections_inside_clear_aperture':int(mask.sum()),'min_segment_fraction':float(np.nanmin(frac)),'max_segment_fraction':float(np.nanmax(frac))})
 return out
source_all=np.concatenate(accepted_source);hit_all=np.concatenate(accepted_hit);dir_all=np.concatenate(accepted_dir);ref_all=hit_all+dir_all*((-20.-hit_all@si)/(dir_all@si))[:,None]
prism={'source_to_oap':seg_plane_hits(source_all,hit_all),'oap_to_old_input_reference':seg_plane_hits(hit_all,ref_all)}
# Reflected rays crossing any fiber/cladding OD disk at the fixed facet plane.
den=dir_all@srcN;t=((ctr-hit_all)@srcN)/den;facet=hit_all+t[:,None]*dir_all;du=(facet-ctr)@ex;dv=(facet-ctr)@ey
rotinv=rot.T;duv=np.column_stack([du,dv])@rotinv.T;hits_fiber=[]
for j,c in enumerate(centers,1):
 m=(duv[:,0]-c)**2+duv[:,1]**2<=.2**2
 hits_fiber.append({'fiber_id':j,'reflected_rays_intersecting_400um_OD':int(m.sum())})
out={'task_id':old['task_id'],'status':'v2_corrected_geometry_audit','supersedes_field':'results_fullNA_acceptance_v1.json accepted_ray_sampled_front_envelope (old reference plane was z=0; correct old model input reference is z=-20 along si)','acceptance':old['full_NA_levels'],'coarse_fine_delta':old['fine_minus_coarse'],'fine_independent_integral_delta':old['fine_minus_independent_preflight'],'full_NA_each_fiber_over_40_percent':old['full_NA_each_fiber_over_40_percent'],'native_histories':old['native_histories'],'complete_fiber_OD_support_parent_mm':bounds(source_q),'accepted_ray_sampled_bounds_by_stage':checks,'reserved_box_parent_local_mm':{'lo':box['lo'],'hi':box['hi'],'span':[75,60,120],'contains_all_sampled_stages':all(v['within_75x60x120_box'] for v in checks.values()),'scope':'allocation envelope only; mount, ferrule and connectors not CAD validated'},'unchanged_prism_collision_checks':prism,'reflected_beam_source_facet_obstruction':{'plane':'physical fiber facet plane','fiber_400um_OD_intersections':hits_fiber,'count_union':sum(x['reflected_rays_intersecting_400um_OD'] for x in hits_fiber)},'per_fiber_sampled_bounds':perfiber,'limitations':['Finite 8192 angular x 32 core quadrature, not a strict continuous bound.','Paraxial ray support does not validate a mechanical mount or external connectors.']}
N.dump(HERE/'results_front_geometry_v2.json',out)
# Preserve superseded v1 artifact, mark it without altering it via a separate notice.
(HERE/'results_fullNA_acceptance_v1_superseded.json').write_text(json.dumps({'superseded_file':'results_fullNA_acceptance_v1.json','reason':'Its front-envelope block used the z=0 grating plane rather than the legacy object/input reference plane z=-20*si. Full-NA acceptance values remain valid. Correct envelope is in results_front_geometry_v2.json.'},indent=2),encoding='utf-8')
print(json.dumps({'event':'front_geometry_v2_complete','accepted_acceptance':[r['native_mirror_acceptance'] for r in old['full_NA_levels']['8192']],'bbox':{k:v['bounds']['span_parent_xyz_mm'] for k,v in checks.items()},'reserve_box_contains':out['reserved_box_parent_local_mm']['contains_all_sampled_stages'],'prism':prism,'fiber_obstructions':hits_fiber},indent=2))
