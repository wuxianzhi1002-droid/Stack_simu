from pathlib import Path
import json,hashlib
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';SCHED=RES/'v57_fullband_lsf_candidate_schedule_20261103.json';SRC=RES/'v57_fullband_core_na_candidate_grid_v1/order_samples.jsonl';OUT=RES/'v57_fullband_candidate_union_audit_v2'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
s=json.loads(SCHED.read_text(encoding='utf-8'));segments=s['branch_segment_minima'];lamgrid=[200.+2.*i for i in range(201)];expected={}
for f in range(1,6):
 for lam in lamgrid:
  ms=sorted({int(x['order']) for x in segments if int(x['fiber'])==f and float(x['segment_nm'][0])-1e-8<=lam<=float(x['segment_nm'][1])+1e-8})
  if ms:expected[(f,lam)]=ms
tasks=[(f,lam,m) for (f,lam),ms in expected.items() for m in ms]
rows={};bad_lines=0;line_count=0
with SRC.open('r',encoding='utf-8') as fh:
 for line in fh:
  line_count+=1
  try:r=json.loads(line)
  except json.JSONDecodeError:bad_lines+=1;continue
  key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
  if key not in rows:rows[key]=r
  elif rows[key]!=r:raise RuntimeError('duplicate conflicting row '+str(key))
complete=[];incomplete=[]
for (f,lam),orders in expected.items():
 have=[m for m in orders if (f,lam,m) in rows and len(rows[(f,lam,m)].get('nodes',[]))==37]
 if len(have)!=len(orders):incomplete.append({'fiber':f,'wavelength_nm':lam,'expected_orders':orders,'complete_orders':have});continue
 nodeinfo={};branch=[]
 for m in orders:
  rr=rows[(f,lam,m)];branch.append({'order':m,'area_weighted_acceptance':sum(float(n['area_weight'])*int(n['accepted_direction_mask_hex'],16).bit_count()/int(n['n_directions']) for n in rr['nodes'])/sum(float(n['area_weight']) for n in rr['nodes']),'minimum_centerline_detector_edge_margin_px_across_core_and_16_directions':min((float(n['min_edge_margin_px']) for n in rr['nodes'] if n.get('min_edge_margin_px') is not None),default=None)})
  for n in rr['nodes']:
   k=int(n['node']);d=nodeinfo.setdefault(k,{'area_weight':float(n['area_weight']),'union_mask':0});d['union_mask']|=int(n['accepted_direction_mask_hex'],16)
 nd=max(int(rows[(f,lam,m)]['nodes'][0]['n_directions']) for m in orders);den=sum(x['area_weight']*nd for x in nodeinfo.values());got=sum(x['area_weight']*x['union_mask'].bit_count() for x in nodeinfo.values());frac=got/den if den else None
 margins=[float(n['min_edge_margin_px']) for m in orders for n in rows[(f,lam,m)]['nodes'] if n.get('min_edge_margin_px') is not None]
 complete.append({'fiber':f,'wavelength_nm':lam,'candidate_orders':orders,'per_order_area_weighted_acceptance':branch,'candidate_order_union_fraction':frac,'all_37nodes_16sampled_directions_in_any_candidate_order':bool(frac is not None and frac>=1.-1e-12),'minimum_margin_scope_note':'min_edge_margin_px is stored per order/core node over its ray bundle; a negative value can belong to an unusable alternative branch and is not a candidate-union margin. Per-order values are reported above; per-direction joint margin cannot be reconstructed from this JSONL.'})
status='COMPLETE_SNAPSHOT' if not incomplete and len(rows)==len(tasks) else 'PARTIAL_SNAPSHOT';OUT.mkdir(parents=True,exist_ok=True)
result={'identity':'independent v2 aggregation of the v57 2nm candidate-branch geometry JSONL','scope':'37 v60 core nodes x 16 interior equal-solid-angle NA directions; candidate schedule branches only; geometric detector acceptance only','inputs_sha256':{'schedule':sha(SCHED),'order_samples_jsonl_snapshot':sha(SRC)},'line_count':line_count,'invalid_or_partial_json_lines':bad_lines,'unique_complete_order_rows':len(rows),'expected_order_rows':len(tasks),'fiber_lambda_pairs_complete':len(complete),'fiber_lambda_pairs_expected':len(expected),'incomplete_pairs':incomplete,'candidate_order_union':complete,'status':status,'limitations':['not P4 condition A','not P4 condition B','only 16 interior NA directions, not continuous rho=1 boundary','clear-aperture/detector screening only; actual bodies absent','best-case candidate-order geometry union is not detected-power PASS']}
path=OUT/'aggregate.json';path.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8');summary={'status':status,'unique_complete_order_rows':len(rows),'expected_order_rows':len(tasks),'fiber_lambda_pairs_complete':len(complete),'fiber_lambda_pairs_expected':len(expected),'sampled_union_gaps':sum(not x['all_37nodes_16sampled_directions_in_any_candidate_order'] for x in complete),'minimum_union_fraction':min((x['candidate_order_union_fraction'] for x in complete if x['candidate_order_union_fraction'] is not None),default=None),'minimum_per_order_branch_acceptance':min((b['area_weighted_acceptance'] for x in complete for b in x['per_order_area_weighted_acceptance']),default=None),'input_jsonl_sha256':sha(SRC),'aggregate_sha256':sha(path)};(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps(summary))