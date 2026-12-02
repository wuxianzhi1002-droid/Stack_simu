"""Full17 selected-order fixed-plane envelope levels; no trace or camera adjustment.
Native index includes all saved rays; zero-weight geometric boundary controls are retained.
Additional11 validated prior wavelengths stay present at every level.
"""
from pathlib import Path
import json,hashlib,importlib.util,time
T=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=T/'review/frozen_spectral_envelope_kernel_v3.py';sp=importlib.util.spec_from_file_location('env',p);E=importlib.util.module_from_spec(sp);sp.loader.exec_module(E)
ip=T/'executor/c1b_full17/results/C1b_case_index_v1.json';idx=read(ip);assert idx['state']=='NATIVE_COMPLETE' and len(idx['cases'])==1445;assert read(T/'review/C1b_native_closure_v1.json')['passed'];pose=read(T/'executor/b4c/results/B4c_final_pose_v3.json')['red_pose'];rp=tuple(pose[k] for k in ['delta_mm','dz_dx','dz_dy'])
print('LOADING1456 native conditions (1445 grid+11 independent prior nodes)',flush=True);cache=E.load_cache_rows(idx['cases'],include_pilot=True);assert len(cache)==1456
out=dict(task_id=idx['task_id'],source_index_sha256=sha(ip),kernel_sha256=sha(p),native_conditions=1456,regular17_targets=1445,extra_prior_nodes=11,levels=[],scope='Finite native source32/angle48, all science+controls before CCD clipping. Shared audited convex-polygon distance kernel, not second independent distance implementation. Piecewise hull bounds do not prove continuously exact nonlinear paths; source/angle and local wavelength convergence separately required.')
report=T/'review/C1b_full17_envelope_levels_v1.json'
for n in [3,5,9,17]:
 start=time.time();m=E.evaluate(cache,rp,nodes=n,with_witness=True);out['levels'].append(m);report.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(nodes=n,elapsed_s=time.time()-start,minimum_lower_px=m['minimum_lower_gap_px'],arms=[dict(arm=a['arm'],gaps=a['gaps_lower_px_capped10'],uncertified=len(a['uncertified_pairs'])) for a in m['arms']])),flush=True)
out['finite_17_gap_passed']=out['levels'][-1]['minimum_lower_gap_px']>=2
out['change9_to17_px']={a['arm']:{k:abs(a['gaps_lower_px_capped10'][k]-b['gaps_lower_px_capped10'][k]) for k in a['gaps_lower_px_capped10']} for a,b in zip(out['levels'][-2]['arms'],out['levels'][-1]['arms'])}
out['global_gap_change_converged_0p2px']=all(v<=.2 for a in out['change9_to17_px'].values() for v in a.values())
report.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('GAP_SCAN_DONE',out['finite_17_gap_passed'],out['global_gap_change_converged_0p2px'],flush=True)
