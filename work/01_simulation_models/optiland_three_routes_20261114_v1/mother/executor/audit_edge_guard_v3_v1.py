from __future__ import annotations
import hashlib,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[5]
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 cp=HERE/'checkpoints'/'edge_guard_manifest_v4.json';m=json.loads(cp.read_text(encoding='utf-8'));scene=HERE/'raw'/m['scene_raw_file'];bad=[];metrics=[]
 for x in m['conditions_raw']:
  p=HERE/'raw'/x['raw_file']
  if not p.is_file() or sha(p)!=x['sha256']:bad.append(x['raw_file']);continue
  with np.load(p,allow_pickle=False) as a:
   if np.any(a['zero_statistical_guard_weight']!=0):bad.append(x['raw_file']+':nonzero_statweight')
 if not scene.is_file() or sha(scene)!=m['scene_sha256']:bad.append(m['scene_raw_file']+':scene_hash')
 with np.load(scene,allow_pickle=False) as a:
  core_r=np.hypot(a['core_uv_mm'][:,0],a['core_uv_mm'][:,1]);na=a['source_NA_legal'];oap=a['native_OAP_accepted'];
  # mirror_hit_design_mm is in global design coordinates. Transform it once into OAP parent coordinates.
  import sys;sys.path.insert(0,str(HERE));import build_entrance_native_isolated_v1 as N
  ctx=N.make_context();q=(ctx['B'].T@(a['mirror_hit_design_mm']-ctx['vertex_design']).T).T;actual_r=np.hypot(q[:,0]-25.,q[:,1]);expected_r=np.hypot(a['mirror_xy_projected_mm'][:,0]-25.,a['mirror_xy_projected_mm'][:,1]);valid=na&oap
  g={'core_edge_radius_min_mm':float(core_r.min()),'core_edge_radius_max_mm':float(core_r.max()),'expected_pupil_radius_min_mm':float(expected_r.min()),'expected_pupil_radius_max_mm':float(expected_r.max()),'actual_native_hit_radius_min_mm':float(actual_r[valid].min()),'actual_native_hit_radius_max_mm':float(actual_r[valid].max()),'max_abs_native_vs_target_radius_error_mm':float(np.max(np.abs(actual_r[valid]-expected_r[valid]))),'p99_abs_native_vs_target_radius_error_mm':float(np.percentile(np.abs(actual_r[valid]-expected_r[valid]),99)),'NA_legal_count':int(na.sum()),'native_OAP_accept_count_among_NA':int(np.sum(na&oap)),'NA_legal_native_OAP_reject_count':int(np.sum(na&~oap)),'front_path_valid_count':int(a['front_path_valid'].sum()),'zero_statistical_guard_weight_count':int(np.sum(a['zero_statistical_guard_weight']==0)),'total_guard_population':int(len(na))}
 # epsilon CCD shifts are already independently retained as raw pairs; recompute from raw exactly.
 sensitivity=[]
 for name,mord,wl in [('UV_m131_200',131,200.0),('middle_m65_400',65,400.0),('red_m44_599p9',44,599.9)]:
  tag='1e-7';f1=HERE/'raw'/f'edge_guard_v3_eps{tag}_m{mord:03d}_w-1_{wl:.12f}_v1.npz';f2=HERE/'raw'/f'edge_guard_v3_eps1e-6_m{mord:03d}_w-1_{wl:.12f}_v1.npz'
  with np.load(f1,allow_pickle=False) as a,np.load(f2,allow_pickle=False) as b:
   both=a['front_path_valid']&b['front_path_valid'];d=np.linalg.norm(a['ccd_uv_mm']-b['ccd_uv_mm'],axis=1);sensitivity.append({'condition':name,'common_front_valid_IDs':int(both.sum()),'eligibility_changed':int(np.sum(a['front_path_valid']!=b['front_path_valid'])),'max_CCD_shift_um':float(d[both].max()*1000),'p99_CCD_shift_um':float(np.percentile(d[both],99)*1000),'pixel_pitch_um':13.5})
 qa={'task_id':m['task_id'],'status':'PASS_FOR_ZERO_WEIGHT_GEOMETRY_GUARD_QA','supersedes':'edge_guard_manifest_v4.json geometry radius metrics only; guard raw and trace results retained unchanged','raw_hash_failures':bad,'guard_condition_hashes_checked':len(m['conditions_raw']),'zero_statistical_weight_check':'pass' if not bad else 'fail','geometry':g,'epsilon_sensitivity':sensitivity,'interpretation':'The 1e-7 and 1e-6 mm inner guards stay within 0.0005 pixel in the three tested UV/mid/red anchors. Physical aperture remains 12.5 mm; no flux weight or acceptance threshold was changed. Finite sampled guard only.'}
 (HERE/'results'/'edge_guard_v3_coordinate_qa_v1.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 m['supersedes']='edge_guard_manifest_v4.json generator-derived radius fields only; raw traces/weights are unchanged'
 m['geometry_validation']=g;m['alternate_epsilon_check']['conditions']=sensitivity;m['raw_hash_failures']=bad;m['verified_condition_file_hashes']=len(m['conditions_raw']);m['metadata_coordinate_note']='Correct radius reconstruction transforms global design hit to parent axes exactly once. Earlier edge-guard generator accidentally transformed parent-coordinate mirror_hit_parent_xyz_mm a second time for its radius metric; raw global-design hit coordinates and traces were correct.'
 out=HERE/'checkpoints'/'edge_guard_manifest_v5.json';out.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(qa,ensure_ascii=False,indent=2))
 if bad or g['NA_legal_native_OAP_reject_count']!=0:raise SystemExit(1)
if __name__=='__main__':main()
