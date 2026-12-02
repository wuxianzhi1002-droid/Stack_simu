"""Audit immutable unified ray trace and fix fiber center ordering post-trace."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'unified_geometry_audit_01';O.mkdir(parents=True,exist_ok=False)
d=json.loads((R/'unified_geometry_01/geometry.json').read_text(encoding='utf8'));records=d['results'];w400=next(r for r in records if r['wavelength_nm']==400 and r['arm']=='reflected');idx=np.array([0,5,10,15,20]);fixed=np.array(w400['image_xyz_mm'])[idx,:2];rows=[];allgood=True
for r in records:
 spots=np.array(r['image_xyz_mm'])[:,:2];chief=spots[idx];err=(chief-fixed)*1000.;intensity=np.array(r['image_intensity']);mirror=np.array(r['mirror_xyz_mm']);valid=np.isfinite(spots).all(axis=1)&(intensity>0);allgood &= bool(valid.all());dvx=(chief[2]-chief[1])/.5;dvy=(chief[4]-chief[3])/.5;jac=np.column_stack((dvx,dvy))
 # For each object point, assess small nominal direction ray spread at fixed image plane.
 spans=[]
 for i in range(5):
  block=spots[i*5:(i+1)*5];spans.append(float(np.max(np.linalg.norm(block-block[0],axis=1))*1000))
 rows.append({'wavelength_nm':r['wavelength_nm'],'arm':r['arm'],'chief_fiber_offset_um':err.tolist(),'jacobian':jac.tolist(),'small_angle_image_max_displacement_um':spans,'all_25_rays_transmitted':bool(valid.all()),'mirror_incidence_local_radius_max_mm':float(np.max(np.linalg.norm(mirror[:,:2],axis=1)))})
zero=[r for r in rows if 200<=r['wavelength_nm']<=600];maxerr=max(np.max(np.linalg.norm(np.array(r['chief_fiber_offset_um']),axis=1)) for r in zero);ref=next(r for r in rows if r['wavelength_nm']==400 and r['arm']=='reflected')
report={'scope':'Fixed ray geometry only: 93 saved wavelengths, 5 nominal object positions and 5 direction probes, both arms. Actual field, full GH5, ghosts, finite clear apertures upstream, complete collision check, diffraction and fibers not evaluated.','initial_geometry_fiber_order_warning':'unified_geometry_01 guessed wrong sign for all four off-axis fiber centers. Ignore that guessed list; fixed fiber centers below are taken from actual 400nm trace. No source result was overwritten.','fixed_fiber_centers_400nm_mm':fixed.tolist(),'rf_to_image_jacobian_400nm':ref['jacobian'],'max_chief_to_fixed_core_center_error_um_200_600':float(maxerr),'all_probes_transmitted_mirror':allgood,'max_small_angle_spread_um':max(max(r['small_angle_image_max_displacement_um']) for r in zero),'rows':rows}
(O/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2));
for w in [200,400,600]:
 r=next(x for x in rows if x['wavelength_nm']==w and x['arm']=='reflected');print(w,json.dumps(r))
