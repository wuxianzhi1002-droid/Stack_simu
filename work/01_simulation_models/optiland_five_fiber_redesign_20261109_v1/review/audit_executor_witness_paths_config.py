from pathlib import Path
import json,sys,importlib.util
import numpy as np
R=Path(__file__).resolve().parent;E=R.parent/'stage2a';sys.path.insert(0,str(R));import audit_physical_prism_preflight_v1 as shared
spec=importlib.util.spec_from_file_location('executor_snapshot',R/'executor_first_native_producer_snapshot.py');ex=importlib.util.module_from_spec(spec);spec.loader.exec_module(ex);cfg=json.loads((E/'effective_config_v2.json').read_text());rows=[]
for kind,apex in [('single60',None),('double25',25.),('double40',40.)]:
 faces,cam,D,Q,out,newref=ex.variant(kind,apex);actual=cfg['actual_native_geometry'][kind];maxface=max(max(np.max(abs(h-np.array(x['normal_design']))),np.max(abs(c-np.array(x['center_design_mm'])))) for (h,c,en),x in zip(faces,actual['faces']));assert maxface<1e-12;assert abs(np.linalg.det(Q)-1)<1e-12;assert np.max(abs(Q.T@Q-np.eye(3)))<1e-12
 w=json.loads((R/f'executor_{kind}_raw_audit_v1.json').read_text())['witness'];wrows=[]
 for ray in w['rays']:
  z=np.load(E/'raw'/ray['raw_file']);i=ray['ray_id'];p=z['stage_position_design_mm'][i];d=z['stage_direction_design_lmn'][i];ns=len(p);events=[]
  planes=[]
  for si,(h,c,en) in enumerate(faces,2):
   u,v,_,_=shared.up.face_frame(h,ex.F['main'],ex.F['H']);planes.append((si,h,c,u,v,25.,20.))
  planes.append((ns-1,np.array(D['normal_design']),np.array(D['center_design_mm']),np.array(D['main_axis_design']),np.array(D['cross_axis_design']),27.648,27.648))
  for seg in range(ns-1):
   length=np.dot(p[seg+1]-p[seg],d[seg])
   for si,h,c,u,v,hx,hy in planes:
    if si in [seg,seg+1]:continue
    den=np.dot(d[seg],h)
    if abs(den)<1e-12:continue
    tt=np.dot(c-p[seg],h)/den;point=p[seg]+tt*d[seg]-c
    if 1e-6<tt<length-1e-6 and abs(point@u)<=hx and abs(point@v)<=hy:events.append({'segment':seg,'face':si})
  assert not events,(kind,ray,events);wrows.append({'fiber_id':ray['fiber_id'],'order':ray['order'],'ray_id':i,'unexpected_finite_prism_or_CCD_intersections':events})
 rows.append({'candidate':kind,'effective_config_matches_native_builder_max_abs':float(maxface),'proper_camera_rigid_transform':True,'witnesses':wrows})
x={'task_id':'TASK_OPTILAND_FIVE_FIBER_REDESIGN_20261109_02A','status':'PASS_WITNESS_FINITE_PLANE_ORDER_AND_EFFECTIVE_CONFIG','scope':'Only six constructive collision witnesses; no sidewalls/mounts/nonsequential full model or full-band separation test','rows':rows};(R/'executor_witness_path_and_config_audit.json').write_text(json.dumps(x,indent=2),encoding='utf8');print(json.dumps(x,indent=2))
