from __future__ import annotations
import csv, importlib.util, json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
EX=Path(__file__).resolve().parent; ROOT=Path.cwd(); T=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1'; REVIEW=T/'review'
sys.path.insert(0,str(EX))
spec=importlib.util.spec_from_file_location('engine',EX/'route_c_engine_v4.py'); E=importlib.util.module_from_spec(spec);sys.modules[spec.name]=E;spec.loader.exec_module(E)
ctx=E.context();scene=E.build_scene(ctx)
# Reconstruct proposed corrected routing in the source-plane basis; input port at z=-120 mm, output at z=0.
L=120.; n=1001; z=np.linspace(0,L,n); t=z/L; S=10*t**3-15*t**4+6*t**5
ids=np.arange(-2,3,dtype=float); ia=E.INPUT_ARRAY_AXIS; oa=E.ROW_AXIS
A=ids[:,None]*.8*ia; B=ids[:,None]*.45*oa; shift=B-A
samez=float(min(np.linalg.norm(shift[0]+q*(shift[1]-shift[0])) for q in [0,1])) # analytic vector equality across adjacent rows
v0=.8*ia; dv=.45*oa-v0; tau=float(np.clip(-(v0@dv)/(dv@dv),0,1));samez_exact=float(np.linalg.norm(v0+tau*dv)); maxshift=float(np.max(np.linalg.norm(shift,axis=1))); slope=1.875*maxshift/L; min3d=samez_exact/math.sqrt(1+slope*slope); curvature=(10/math.sqrt(3))*maxshift/L**2; radius=1/curvature
local=A[:,None,:]+S[None,:,None]*shift[:,None,:]
# local x/y route coordinates -> frozen source plane world coordinates
world=(ctx['source_center'][None,None,:] + (local[:,:,0,None]*ctx['source_ex'][None,None,:]) + (local[:,:,1,None]*ctx['source_ey'][None,None,:]) + ((z[None,:,None]-L)*ctx['source_normal'][None,None,:]))
orig=np.load(REVIEW/'route_C_proposed_fiber_centerlines_v1.npz')
review_z=orig['fixture_xyz_mm'][:,:,2]
# Verify center coordinates equal coordinator's specified local path for all ids/nodes.
if not np.allclose(local,orig['fixture_xyz_mm'][:,:,:2],atol=1e-12): raise RuntimeError('Route centerline differs from proposed path')
# Verify ray output endpoints use the corrected pitch and transformed core IDs.
out_base=ctx['source_center']; out_uv=(scene['source_position_output_design_mm']-out_base)@np.column_stack([ctx['source_ex'],ctx['source_ey']]); outcenters=np.array([out_uv[scene['fiber_id']==f].mean(axis=0) for f in range(1,6)])
expected=ids[:,None]*.45*oa; port_delta=np.linalg.norm(outcenters-expected,axis=1)
# Input ports are the frozen physical input array centers, 120 mm upstream along the fiber axis.
in_base=ctx['source_center']-L*ctx['source_normal']; in_uv=(scene['source_position_input_design_mm']-in_base)@np.column_stack([ctx['source_ex'],ctx['source_ey']]); inc=np.array([in_uv[scene['fiber_id']==f].mean(axis=0) for f in range(1,6)]); input_delta=np.linalg.norm(inc-ids[:,None]*.8*ia,axis=1)
# Prism convex-body hull from actual frozen 50x40 entry and exit rectangles.
verts=[]; face_vertices=[]
for hn,center,_ in ctx['faces']:
 u,v,_,_=E.PR.face_frame(E.unit(hn),ctx['F']['main'],ctx['H']); c=np.asarray(center,float)
 vv=np.array([c+a*25*u+b*20*v for a in (-1,1) for b in (-1,1)])
 verts.extend(vv);face_vertices.append(vv)
hull=ConvexHull(np.asarray(verts));eq=hull.equations
face_on_hull=[]
for vv in face_vertices:
 residual=np.min(np.max(np.abs(vv@eq[:,:3].T+eq[:,3]),axis=0))
 face_on_hull.append(float(residual))
# Pilot traces with corrected pitch; test native forward progress and prism hull for each trace.
pilot=[]
for m,w in [(131,200.0),(65,400.0),(44,float(np.nextafter(next(x for x in ctx['intervals'] if x['m']==44)['hi'],next(x for x in ctx['intervals'] if x['m']==44)['lo'])) )]:
 rec=E.trace_condition(ctx,scene,m,w); p=rec['position_design_mm']; d=rec['direction_design']; W=rec['weight_by_surface']; steps=[]
 for j in range(1,p.shape[1]):
  seg=p[:,j]-p[:,j-1]; proj=np.einsum('ij,ij->i',seg,d[:,j-1]); alive=W[:,j-1]>0
  steps.append({'surface_index':j,'prior_alive':int(alive.sum()),'positive_progress':int(np.sum(alive&np.isfinite(proj)&(proj>1e-7))),'negative_or_zero':int(np.sum(alive&(~np.isfinite(proj)|(proj<=1e-7)))),'min_positive_progress_mm':float(np.nanmin(proj[alive])) if alive.any() else None})
 # Check internal entry and exit points in actual convex polytope for traces that reached both faces.
 body=[]
 for surface_j in (2,3):
  pts=p[:,surface_j]; reached=W[:,surface_j]>0; residual=pts@eq[:,:3].T+eq[:,3]
  body.append({'surface_index':surface_j,'reached':int(reached.sum()),'outside_hull':int(np.sum(reached&(np.max(residual,axis=1)>1e-6)))})
 pilot.append({'order':m,'wavelength_nm':w,'forward_checks':steps,'prism_body_endpoint_checks':body,'CCD_full_source_fraction_by_fiber':{str(f):float(W[scene['fiber_id']==f,-1].sum()) for f in range(1,6)},'return_prism_count':int(rec['return_prism_intersection'].sum()),'return_OAP_count':int(rec['entrance_OAP_return_intersection'].sum())})
# write centerlines, world coords and local coords
outdir=EX/'results'; outdir.mkdir(exist_ok=True)
npz=outdir/'reformatter_centerlines_v2.npz'; np.savez_compressed(npz,fiber_id=np.arange(1,6),local_centerline_uvz_mm=np.concatenate([local,np.broadcast_to((z-L)[None,:,None],(5,n,1))],axis=2),centerline_design_xyz_mm=world,input_port_centers_uv_mm=A,output_port_centers_uv_mm=B,core_diameter_mm=np.float64(.2),cladding_outer_diameter_mm=np.float64(.4),array_rotation_deg=np.float64(math.degrees(math.atan2(oa[1],oa[0])-math.atan2(ia[1],ia[0]))),routing_length_mm=np.float64(L))
with (outdir/'reformatter_centerlines_v2.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['fiber_id','z_from_input_mm','local_u_mm','local_v_mm','design_x_mm','design_y_mm','design_z_mm','outer_diameter_mm','input_pitch_mm','output_pitch_mm','array_rotation_deg'])
 for i in range(5):
  for k in range(n):w.writerow([i+1,z[k],local[i,k,0],local[i,k,1],*world[i,k],.4,.8,.45,math.degrees(math.atan2(oa[1],oa[0])-math.atan2(ia[1],ia[0]))])
result={'task_id':E.TASK_ID,'candidate_id':'intact_fiber_reformatter_pitch045_v2','array_rotation_deg':math.degrees(math.atan2(oa[1],oa[0])-math.atan2(ia[1],ia[0])),'input_centers_uv_mm':A.tolist(),'output_centers_uv_mm':B.tolist(),'output_center_spacing_mm':np.linalg.norm(np.diff(B,axis=0),axis=1).tolist(),'centerline_equal_local_review_npz':True,'native_port_center_error_mm':{'input':input_delta.tolist(),'output':port_delta.tolist()},'route_geometric_bounds':{'same_z_min_adjacent_centerline_mm':samez_exact,'max_transverse_shift_mm':maxshift,'max_slope_bound':slope,'minimum_3d_separation_lower_mm':min3d,'minimum_cladding_clearance_lower_mm':min3d-.4,'minimum_bend_radius_lower_mm':radius,'proposed_body_lwh_mm':[132,10,10]},'prism_body':{'convex_hull_vertices':int(len(verts)),'hull_facets':int(len(hull.simplices)),'actual_face_rectangles_are_hull_facets_residuals_mm':face_on_hull,'body_bbox_mm':(np.asarray(verts).max(0)-np.asarray(verts).min(0)).tolist(),'max_bbox_side_mm':float(np.max(np.asarray(verts).max(0)-np.asarray(verts).min(0))),'within_150mm':bool(np.max(np.asarray(verts).max(0)-np.asarray(verts).min(0))<=150)},'pilot_traces':pilot,'centerline_files':[npz.name,'reformatter_centerlines_v2.csv']}
(EX/'checkpoints'/'route_c_geometry_preflight_v2.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(result,indent=2,ensure_ascii=False))
