from pathlib import Path
import json,hashlib
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ip=T/'executor/c1b_post/results/C1b_post_case_index_v1.json';mp=T/'executor/c1b_post/results/C1b_post_manifest_v2.json';idx=read(ip);manifest=read(mp);rows=idx['cases'];bad=[]
for r in manifest['files']:
 p=T/r['path']
 if not p.exists() or p.stat().st_size!=r['bytes'] or sha(p)!=r['sha256']:bad.append(r['path'])
a=read(T/'review/C1b_camera_stream_audit_v1.json');g=read(T/'review/C1b_full17_envelope_levels_v1.json');native=read(T/'review/C1b_native_closure_v1.json')
tests=dict(manifest=not bad,cases=len(rows)==1445,camera_scalar=a['passed'],native=native['passed'],finite_gap=g['finite_17_gap_passed'],lambda_gap_convergence=g['global_gap_change_converged_0p2px'],all_active_detected=all(r['camera_finite_sample_passed'] for r in rows),unique_target=len({r['target_case_id'] for r in rows})==1445)
accounts=[]
for arm in ['blue','red']:
 rr=[r for r in rows if r['arm']==arm];accounts.append(dict(arm=arm,cases=len(rr),min_working_F=min(r['pupil']['working_F_min'] for r in rr),max_lens_radius_mm=max(r['pupil']['max_lens_radius_mm'] for r in rr),CCD_bounds_mm=[[min(r['CCD_min_uv_mm'][i] for r in rr) for i in range(2)],[max(r['CCD_max_uv_mm'][i] for r in rr) for i in range(2)]],full_source_CCD_fraction_range=[min(z['CCD_weight']/z['source_weight'] for r in rr for z in r['accounts']),max(z['CCD_weight']/z['source_weight'] for r in rr for z in r['accounts'])],conditional_CCD_fraction_range=[min(z['CCD_weight']/z['native_weight'] for r in rr for z in r['accounts']),max(z['CCD_weight']/z['native_weight'] for r in rr for z in r['accounts'])]))
out=dict(task_id=idx['task_id'],passed=all(tests.values()),tests=tests,manifest_checked=len(manifest['files']),bad_files=bad,source_index_sha256=sha(ip),manifest_sha256=sha(mp),scalar_audit_sha256=sha(T/'review/C1b_camera_stream_audit_v1.json'),envelope_audit_sha256=sha(T/'review/C1b_full17_envelope_levels_v1.json'),arms=accounts,scope='C1b finite native/source32/angle48 fixed-camera and17lambda geometry gate. Not source/angle/reference-linewidth convergence, PSF, efficiency or real instrument qualification.')
(T/'review/C1b_final_closure_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False));assert out['passed']
