from pathlib import Path
import json,numpy as np
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
b=json.loads((OUT.parent/'dispatch/candidate_entrance75_v1.json').read_text(encoding='utf8'))
data=json.loads((ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json').read_text())
u=lambda x:np.asarray(x,float)/np.linalg.norm(x)
si=u(data['collimated_incident_direction']);ai=u([-np.cos(np.deg2rad(46)),0,np.sin(np.deg2rad(46))]);ci=u(np.cross(si,ai));B=np.column_stack((ai,ci,si));C=-100*si;V=C-25*ai-(625/300)*si;S=V+75*si
rows=[]
for name,P,Q in [('source_to_mirror',S,C),('mirror_to_grating',C,np.zeros(3))]:
 for i,face in enumerate(b['unchanged_downstream']['spectral_system']['prism_pose']):
  n=u(face['normal_design']);fc=np.array(face['center_design_mm']);fu=u(np.array(data['camera_main'])-np.dot(data['camera_main'],n)*n);fv=u(np.cross(n,fu));d=Q-P;t=np.dot(fc-P,n)/np.dot(d,n);hit=P+t*d;uv=np.array([np.dot(hit-fc,fu),np.dot(hit-fc,fv)]);inside=0<t<1 and np.all(np.abs(uv)<=[25,20])
  rows.append({'segment':name,'prism_face':i+1,'segment_fraction':float(t),'hit_uv_mm':uv.tolist(),'intercepts_finite_face':bool(inside)})
x={'scope':'Independent central segment vs finite prism planes; not full volume/body mechanical analysis','central_segments':rows,'any_central_prism_collision':any(r['intercepts_finite_face'] for r in rows)}
(OUT/'independent_entrance_collision_preflight_v1.json').write_text(json.dumps(x,indent=2),encoding='utf8');print(json.dumps(x,indent=2))
