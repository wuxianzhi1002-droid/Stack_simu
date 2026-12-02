from pathlib import Path
import json,hashlib,time
import numpy as np
B=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');O=B/'review'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','client_date':'2026-11-16','scope':'Independent resumed saved-output audit only, no native retracing and no route pass','inputs':{}}
p=B/'route_A/executor/results/routeA_full_summary_v6_d50_q+1_v6.json';rows=json.loads(p.read_text(encoding='utf-8'));out['inputs'][str(p)]=sha(p);bad=[]
for r in rows:
 rp=B/'route_A/executor/raw'/r['raw_file']
 if not rp.is_file() or sha(rp)!=r['sha256']:bad.append(str(rp))
q=[]
for m in (44,65,87,131):
 r=next(x for x in rows if x['order']==m and '_wl08.' in x['raw_file']);p=B/'route_A/executor/raw'/r['raw_file'];z=np.load(p);w=z['weight_by_surface'];d=z['direction_design'];f=z['forward_distance_by_segment_mm'];q.append({'file':p.name,'weight_shape':list(w.shape),'negative_weight_entries':int((w<0).sum()),'growing_weight_entries':int((np.diff(w,axis=1)>1e-12).sum()),'nonforward_retained_segments':int(((f<=0)&(w[:,:-1]>0)&(w[:,1:]>0)).sum()),'active_direction_norm_max_error':float(np.max(np.abs(np.linalg.norm(d,axis=-1)[w>0]-1)))})
out['A50']={'conditions':len(rows),'orders':sorted({x['order'] for x in rows}),'histories':sum(x['rays'] for x in rows),'all_raw_hashes_match':not bad,'bad_raw':bad,'zero_fiber_CCD_conditions':sum(v==0 for r in rows for v in r['inside_CCD'].values()),'sampled_raw_checks':q,'scope_warning':'Positive geometrical CCD weight does not establish continuous bandwidth, separation, physical efficiency or A4. Only q+1 density50 complete; q0/q2 density25 are distinct configuration.'}
p=B/'route_B/results/global_path_audit_summary_v2.json';d=json.loads(p.read_text(encoding='utf-8'));out['inputs'][str(p)]=sha(p);bad=[]
for r in d['raw_condition_hashes']:
 rp=B/'route_B/raw'/r['file']
 if not rp.is_file() or sha(rp)!=r['sha256']:bad.append(str(rp))
checks=[]
for ch in ('UV','MID','RED'):
 mp=next((B/'route_B/results/collision_overlays_v2').glob('routeB_wide_'+ch+'_*_overlay_v2.npz'));a=np.load(mp);st=a['first_loss_stage'];before=a['weight_by_surface_before'];after=a['weight_by_surface_after'];expected=before.copy()
 for k in range(before.shape[1]):expected[st<=k,k:]=0
 checks.append({'mask':mp.name,'mask_sha256':sha(mp),'raw_sha_ok':sha(B/'route_B/raw'/str(a['raw_file']))==str(a['raw_sha256']),'overlay_matrix_mismatch_count':int(np.count_nonzero(np.abs(expected-after)>1e-15)),'CCD_before_sum':float(before[:,-1].sum()),'CCD_after_sum':float(after[:,-1].sum())})
out['Bv2']={'status':d['status'],'raw_files':d['raw_files'],'histories':d['ray_condition_histories'],'all_input_hashes_match':not bad,'bad_raw':bad,'native_surface_controls':d['native_surface_controls'],'reported_overlay_checks':d['overlay_checks'],'independent_overlay_checks':checks,'CCD_after_overlay_weight_by_channel_fiber':{ch:r['CCD_after_overlay_weight_by_fiber'] for ch,r in d['by_channel'].items()},'reporting_issue':'unique_ray_condition_hits_by_obstruction contains only last file masks, not all files; function writes unique_masks accumulation outside per-file loop. First loss reason within a segment is assigned by object enumeration, not smallest physical distance. Current zero-CCD is candidate-layout result, not route-family impossibility.'}
(O/'resume_saved_output_audit_20261116_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'A50_conditions':out['A50']['conditions'],'A50_all_raw_hashes_match':out['A50']['all_raw_hashes_match'],'B_raw_count':d['raw_files'],'B_all_raw_hashes_match':not bad,'B_three_overlay_matrix_mismatches':[x['overlay_matrix_mismatch_count'] for x in checks],'B_all_channels_CCD_after_overlay_zero':all(all(x==0 for x in v['CCD_after_overlay_weight_by_fiber']) for v in d['by_channel'].values())},ensure_ascii=False,indent=2))
