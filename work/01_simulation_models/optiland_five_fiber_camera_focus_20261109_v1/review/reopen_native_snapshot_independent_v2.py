from pathlib import Path
import sys,json,hashlib,numpy as np
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));import check_full_core_camera_local as c
from optiland.optic import Optic
path=R.parent/'executor/models/optiland_f450mm_off50_dist350_tiltm1_ccd_model_order044_v1.json';data=json.loads(path.read_text());result={'snapshot_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
try:
 model=Optic.from_dict(data);result['unadapted_load']='success'
except Exception as ex:
 result['unadapted_load']=type(ex).__name__+': '+str(ex)
 # The original custom material only implements to_dict. Add its inverse in this process, preserving originals.
 c.s.up.CaF2Sellmeier.from_dict=classmethod(lambda cls,d:cls(d['A'],d['B_um2']))
 for surf in data['surface_group']['surfaces']:
  im=surf.get('interaction_model',{})
  if im.get('type')=='ProjectReflectiveGratingInteraction':
   for key in ['model_id','direction_law','period_unit','wavelength_unit']:im.pop(key,None)
 model=Optic.from_dict(data);result['adapted_load']='success: in-process CaF2 from_dict and custom grating descriptive-metadata adapter; native optics unchanged; original snapshot read-only'
P,Dp,mat,mapping,iv=c.s.up.load_inputs();F=c.s.up.build_frames(mapping,Dp);cfg=json.loads((R.parent/'executor/actual_config_oap_tilt_m1_v2.json').read_text());D=cfg['detector'];ref=json.loads((R.parent/'executor/checkpoints/oap_tilt_m1_exact_collision_witness_replay_v1.json').read_text())['witnesses'][0];r=c.s.cm.make_rays(F,D,P,ref['lambda_nm'],np.array([ref['pupil_xy_mm']]),np.array([ref['source_field_duv_mm']]));states=[]
for surf in model.surfaces:
 surf.trace(r);p,d=c.s.cm.positions_dirs(r);states.append(((F['H']@p.T).T[0].tolist(),bool(r.i[0]>0)))
u,v,ix,iy,inside=c.s.cm.pixel_indices(np.array([states[-1][0]]),D,F);err=float(np.max(abs(np.array([u[0],v[0]])-ref['ccd_uv_mm'])));result.update(surface_count=len(model.surfaces),fresh_native_probe_count=1,native_surface_states=states,pixel=[int(ix[0]),int(iy[0])],expected_pixel=ref['pixel'],position_max_abs_difference_mm=err,probe_alive=all(q[1] for q in states));assert result['pixel']==ref['pixel'] and err<1e-9 and result['probe_alive'];(R/'snapshot_reopen_independent_v2.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
