from pathlib import Path
import json, math, hashlib
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
V1=RES/'v57_primary_na_handoff_angular_refine_v1/groups.jsonl'
V3=RES/'v57_primary_na_handoff_true_nested_v3/groups.jsonl'
OUT=RES/'v57_nested_v1_wavelength_mode_match_audit_v1'; OUT.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest().upper()
children={}
with V3.open(encoding='utf-8') as f:
 for line in f:
  if line.strip():
   r=json.loads(line); children[(int(r['fiber']),round(float(r['wavelength_nm']),9))]=r
pairs=[]
def margin(xy):
 if not xy:return None
 return (36.864-max(abs(float(xy[0])),abs(float(xy[1]))))/.009
for line in V1.open(encoding='utf-8'):
 if not line.strip():continue
 p=json.loads(line); key=(int(p['fiber']),round(float(p['wavelength_nm']),9))
 c=children.get(key)
 if c is None:continue
 common=sorted({int(n['node']) for n in p['nodes']} & {int(k.split(':')[0]) for k in c['assigned_order_union']})
 assigned_p={int(m):bool(v) for m,v in p['candidate_order_assignments'].items() if v}
 assigned_c={int(m):bool(v) for m,v in c['candidate_order_assignments'].items() if v}
 per=[]
 for nodeid in common:
  pn=next(n for n in p['nodes'] if int(n['node'])==nodeid)
  porders={int(o['order']):o for o in pn['orders']}
  common_orders=sorted(set(assigned_p)&set(assigned_c)&set(porders))
  # Work-order union on the saved v1 64-ray interior and 32-ray rho=1 parent grids.
  pmetrics={}
  for label,field,nray in [('interior','interior_results',64),('rho1','boundary_results',32)]:
   accepted=0; bestmargins=[]; nointer=0
   for i in range(nray):
    rays=[porders[m][field][i] for m in common_orders if i<len(porders[m].get(field,[]))]
    accepted+=any(x.get('state')=='in_array' for x in rays)
    ms=[margin(x.get('detector_xy_mm')) for x in rays]
    ms=[x for x in ms if x is not None]
    if ms:bestmargins.append(max(ms))
    else:nointer+=1
   pmetrics[label]={'accepted':accepted,'total':nray,'fraction':accepted/nray,'min_best_assigned_margin_px':min(bestmargins) if bestmargins else None,'no_candidate_detector_intersection':nointer}
  cmetrics={label:c['assigned_order_union'].get(f'{nodeid}:{label}') for label in ('v3_interior','v3_boundary')}
  per.append({'node':nodeid,'v1_source_mode':p['source_mode'],'v3_source_mode':c['source_mode'],'orders_same':assigned_p==assigned_c,'common_assigned_orders':common_orders,'v1_parent':pmetrics,'v3_child':cmetrics,'delta_child_minus_parent_min_margin_px':{'interior':(cmetrics['v3_interior']['min_best_assigned_margin_px']-pmetrics['interior']['min_best_assigned_margin_px']) if cmetrics['v3_interior'] and pmetrics['interior']['min_best_assigned_margin_px'] is not None else None,'rho1':(cmetrics['v3_boundary']['min_best_assigned_margin_px']-pmetrics['rho1']['min_best_assigned_margin_px']) if cmetrics['v3_boundary'] and pmetrics['rho1']['min_best_assigned_margin_px'] is not None else None}})
 pairs.append({'fiber':key[0],'wavelength_nm':key[1],'v1_group_key':p['key'],'v3_group_key':c['key'],'source_mode_mismatch':p['source_mode']!=c['source_mode'],'v1_full37_nodes':p['n_nodes'],'v3_nodes':c['n_nodes'],'common_node_count':len(common),'common_nodes':common,'v1_interior_directions_embedded_in_v3':64,'v1_rho1_directions_embedded_in_v3':32,'common_assigned_orders':sorted(set(assigned_p)&set(assigned_c)),'per_common_node':per,'interpretation':'same fiber/wavelength/order schedule and the same five source-node coordinates; source_mode differs (v1 full37 versus v3 sentinel5). Grid-level acceptance/min-margin comparison only; v3 per-ray child states were not persisted, so no v1-to-v3 per-ray flip count.'})
payload={'identity':'v1-v3 wavelength-key/common-source-node nested grid comparison','v1_groups_sha256':sha(V1),'v3_groups_sha256':sha(V3),'exact_full_key_intersection':0,'matched_fiber_wavelength_pairs':len(pairs),'pairs':pairs,'scope':'finite geometry only, source-mode mismatch is explicit; not a full37-vs-full37 comparison and not continuous NA/lambda proof'}
out=OUT/'summary.json';out.write_text(json.dumps(payload,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps({'matched_pairs':len(pairs),'keys':[[p['fiber'],p['wavelength_nm']] for p in pairs],'output_sha256':sha(out)},ensure_ascii=False))
