import numpy as np,pathlib,json,math
from scipy.spatial import ConvexHull
root=pathlib.Path('work/01_simulation_models/optiland_three_routes_20261114_v1/route_C/executor');m=json.loads((root/'models/route_c_camera_fold_v2.json').read_text());C=np.array(m['camera_fold']['center_design_mm']);n=np.array(m['camera_fold']['normal_design']);ref=np.array([1.,0.,0.]) if abs(n[0])<.8 else np.array([0.,1.,0.]);u=np.cross(ref,n);u/=np.linalg.norm(u);v=np.cross(n,u);pts=[];records=[]
for f in [root/'raw/route_c_routec_camera_fold_pilot_v1_m131_200.000000000nm_v2.npz',root/'raw/route_c_routec_camera_fold_smoke_v2_m065_400.000000000nm_v2.npz',root/'raw/route_c_routec_camera_fold_pilot_v1_m044_600.000000000nm_v2.npz']:
 a=np.load(f);sel=(a['weight_by_surface'][:,4]>0)&np.all(np.isfinite(a['position_design_mm'][:,5]),axis=1);q=(a['position_design_mm'][sel,5]-C)@np.column_stack([u,v]);pts.append(q);records.append({'file':f.name,'population':int(sel.sum()),'bbox_min':q.min(0).tolist(),'bbox_max':q.max(0).tolist()})
p=np.concatenate(pts);h=ConvexHull(p);poly=p[h.vertices]
angles=[]
for a,b in zip(poly,np.roll(poly,-1,axis=0)):
 d=b-a
 if np.linalg.norm(d)>0:angles.append(math.atan2(d[1],d[0]))
best=None
for theta in angles:
 R=np.array([[math.cos(theta),math.sin(theta)],[-math.sin(theta),math.cos(theta)]])
 z=p@R.T;lo=z.min(0);hi=z.max(0);span=hi-lo;score=max(span)
 if best is None or score<best['max_span']:best={'theta_rad':theta,'theta_deg':math.degrees(theta),'min':lo.tolist(),'max':hi.tolist(),'span':span.tolist(),'max_span':score}
res={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01_C','sampled_conditions':records,'combined_point_count':len(p),'current_fold_local_bounds_min':p.min(0).tolist(),'current_fold_local_bounds_max':p.max(0).tolist(),'optimized_in_plane_rotation':best,'square_aperture_needed_with_centering_mm':best['max_span'],'within_150mm':bool(best['max_span']<=150)}
(root/'checkpoints/camera_fold_aperture_search_v2.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps(res,indent=2))
