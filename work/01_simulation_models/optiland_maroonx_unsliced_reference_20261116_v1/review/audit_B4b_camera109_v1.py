from pathlib import Path
import json,numpy as np,importlib.util,hashlib
from scipy.spatial.distance import pdist
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
R=load('camera',T/'review/B4a_reference_camera_geometry_v1.py');B=load('bodies',T/'review/B3_global_body_controls_v1.py');G=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));cfg=json.loads((T/'dispatch/stage_B4B_f275_local_refinement_v1.json').read_text(encoding='utf-8'));idx=json.loads((T/'executor/b4b/results/B4b_target_case_index_v3.json').read_text(encoding='utf-8'));frames=json.loads((T/'executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json').read_text(encoding='utf-8'));items={}
for c in frames['base39']:
 items[(c['arm'],c['order'],round(c['lambda_nm'],9))]=dict(arm=c['arm'],order=c['order'],lambda_nm=c['lambda_nm'],case_id=c['case_id'],native=c['native_B3_raw'],native_sha=c['native_B3_sha256'],mapped=c['final_camera_mapped_raw'],mapped_sha=c['final_camera_mapped_sha256'])
for c in idx['completed']:
 items[(c['arm'],c['order'],round(c['lambda_nm'],9))]=dict(arm=c['arm'],order=c['order'],lambda_nm=c['lambda_nm'],case_id=c['case_id'],native=c['original_B3_native_raw'],native_sha=c['original_B3_native_sha256'],mapped=c['final_camera_mapped_raw'],mapped_sha=c['final_camera_mapped_sha256'])
functions=[('primary',lambda x,y:B.B.shell_hit(x,y,np.zeros(3),np.eye(3),B.f,[B.off,0],300,30)),('echelle',lambda x,y:B.B.slab_hit(x,y,B.G,B.GB,250,100,30)),('fold',lambda x,y:B.B.slab_hit(x,y,B.C,B.FB,180,10,30)),('relay',lambda x,y:B.B.shell_hit(x,y,B.RV,B.RB,B.f,[B.off,0],300,30))]+[(name+'_glass',lambda x,y,eq=g['eq']:B.poly_hit(x,y,eq)) for name,g in B.GL.items()]
rows=[];pupils={};witness=[]
for c in items.values():
 arm=next(x for x in G['arms'] if x['name']==c['arm']);cf=frames['fixed_per_arm_camera_frames'][c['arm']];fr=R.camera_frame(arm,cfg['camera_f_mm'],cf['roll_deg'],cf['translation_uv_mm']);native=ROOT/c['native'];mapped=ROOT/c['mapped'];tests={'native_hash':hashlib.sha256(native.read_bytes()).hexdigest()==c['native_sha'],'mapped_hash':hashlib.sha256(mapped.read_bytes()).hexdigest()==c['mapped_sha']}
 with np.load(native) as d,np.load(mapped) as a:
  good=d['valid'][:,-1].astype(bool);p=d['positions'][:,-1];dr=d['directions'][:,-1];e=R.map_rays(p,dr,good,fr,cfg['lens_clear_radii_mm'][c['arm']],cfg['detector_pixels'][c['arm']],.015);tests['source_identity']=all(np.array_equal(a[k],d[k]) for k in ['ray_id','source_row_id','source_weight','fiber_id','core_id','angle_id','is_geometry_control','accepted_branch']);res={}
  for actual,expected in [('camera_lens_hit_global_mm','lens_hit_global_mm'),('camera_ccd_global_mm','ccd_global_mm'),('camera_ccd_uv_mm','ccd_uv_mm'),('camera_post_direction','ideal_post_lens_direction')]:res[actual]=float(np.max(np.abs(a[actual][good]-e[expected][good])))
  tests['coordinates']=all(v<1e-8 for v in res.values());tests['masks']=np.array_equal(a['camera_lens_valid'],e['lens_valid']) and np.array_equal(a['camera_ccd_inside'],e['ccd_inside']);tests['no_revival']=not e['ccd_inside'][~good].any();tests['all_active_detected']=np.array_equal(e['ccd_inside'],good);body=[]
  for j,(x,y) in enumerate([(p,e['lens_hit_global_mm']),(e['lens_hit_global_mm'],e['ccd_global_mm'])]):
   for name,fn in functions:
    hits=fn(x[good],y[good]);
    if hits.any():body.append(dict(segment=j,body=name,count=int(hits.sum())))
  tests['body_clear']=not body;pupil=(e['lens_hit_global_mm']-fr['lens'])@np.column_stack([fr['x0'],fr['y0']]);fid=d['fiber_id'];ctrl=d['is_geometry_control'].astype(bool);core=d['core_id'];maxD=0.;pw=None
  for fi in range(1,6):
   for ct in [False,True]:
    for ci in np.unique(core[good&(fid==fi)&(ctrl==ct)]):
     pts=pupil[good&(fid==fi)&(ctrl==ct)&(core==ci)];diam=float(pdist(pts).max())
     if diam>maxD:maxD=diam;pw=dict(fiber=fi,is_control=ct,core_id=int(ci))
  fnum=cfg['camera_f_mm']/maxD;tests['F2']=fnum>=2
  if c['arm'] not in pupils or maxD>pupils[c['arm']]['diameter_mm']:pupils[c['arm']]=dict(diameter_mm=maxD,working_F=fnum,case_id=c['case_id'],source=pw)
  for rayid in ([904031036,905002014] if c['case_id']=='fsr_m42_hi' and c['arm']=='red' else [901009038,902025013] if c['case_id']=='fsr_m55_hi' and c['arm']=='red' else []):
   i=int(np.flatnonzero(d['ray_id']==rayid)[0]);witness.append(dict(case_id=c['case_id'],ray_id=rayid,ccd_uv_mm=e['ccd_uv_mm'][i].tolist(),ccd_world_mm=e['ccd_global_mm'][i].tolist(),lens_valid=bool(e['lens_valid'][i]),ccd_inside=bool(e['ccd_inside'][i]),source_weight=float(d['source_weight'][i]),is_control=bool(ctrl[i])))
  rows.append(dict(**c,tests={k:bool(v) for k,v in tests.items()},max_residuals=res,body_findings=body,max_pupil_diameter_mm=maxD,working_F_min=fnum,CCD_per_fiber_weight=[float(d['source_weight'][(fid==fi)&e['ccd_inside']].sum()) for fi in range(1,6)]))
out=dict(task_id=cfg['task_id'],cases=rows,unique_cases=len(rows),pupil_worst=pupils,point_witnesses=witness,passed=len(rows)==109 and all(all(r['tests'].values()) for r in rows),scope='Independent geometry/provenance/F2 audit of 39 base +85 targets, deduplicated to109 case-arm pairs. Gap gate fails separately; no PSF/full-band scientific qualification.')
(T/'review/B4b_camera109_independent_audit_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(cases=len(rows),passed=out['passed'],pupils=pupils,failed=[r for r in rows if not all(r['tests'].values())]),ensure_ascii=False))
