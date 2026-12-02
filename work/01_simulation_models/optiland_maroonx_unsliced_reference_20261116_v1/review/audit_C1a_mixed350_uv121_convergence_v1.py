from pathlib import Path
import importlib.util,json
T=Path(__file__).resolve().parents[1];sp=importlib.util.spec_from_file_location('E',T/'review/frozen_spectral_envelope_kernel_v3.py');E=importlib.util.module_from_spec(sp);sp.loader.exec_module(E)
base=json.loads((T/'executor/c1a/results/C1a_case_index_v3.json').read_text(encoding='utf-8'))['cases'];uv=json.loads((T/'executor/c1a_uv121/results/C1a_uv121_case_index_v1.json').read_text(encoding='utf-8'))['cases'];cache=E.load_cache_rows(base+uv,include_pilot=True)
for r in cache:
 if r['arm']!='blue' or r['order']!=121:r['node']=None
pose=json.loads((T/'executor/b4c/results/B4c_final_pose_v3.json').read_text(encoding='utf-8'))['red_pose'];p=tuple(pose[k] for k in ('delta_mm','dz_dx','dz_dy'));out=[]
for n in [3,5,9,17]:
 m=E.evaluate(cache,p,nodes=n,with_witness=True);pair=E.evaluate([r for r in cache if r['arm']=='blue' and r['order'] in (121,122)],p,nodes=n,with_witness=True);out.append(dict(local_m121_nodes=n,all_orders_mixed=m,adjacent121_122_pair=pair));print(n,'allmin',m['minimum_lower_gap_px'],'121/122',pair['arms'][0]['gaps_lower_px_capped10']['adjacent_order'],flush=True)
counts={}
for r in cache:counts.setdefault((r['arm'],r['order']),set()).add(r['lambda_nm'])
res=dict(task_id='TASK_OPTILAND_MAROONX_UNSLICED_20261116_01',unique_native_cases=len(cache),native_nodes_per_arm_order=[dict(arm=a,order=o,nodes=len(v)) for (a,o),v in sorted(counts.items())],levels=out,scope='All83 orders;255 skeleton+109 pilot+14 newm121=350 unique native case-arm. Only m121 is varied3/5/9/17, all other native nodes held fixed. Shared true polygon gap; no per-case camera or wavePSF/complete17all-orders qualification.')
(T/'review/C1a_mixed350_uv121_convergence_v1.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
