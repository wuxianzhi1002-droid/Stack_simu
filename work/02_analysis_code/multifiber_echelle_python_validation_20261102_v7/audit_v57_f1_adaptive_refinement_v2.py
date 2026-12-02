from pathlib import Path
import hashlib,json,math
ROOT=Path.cwd();RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';OUT=RES/'v57_f1_adaptive_refinement_v1';AUD=RES/'v57_f1_adaptive_refinement_audit_v2';AUD.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest().upper()
plan=RES/'v57_f1_1nm_adaptive_refinement_plan_v1/selection_manifest.json';man=OUT/'manifest.json';rows=OUT/'order_samples.jsonl';cp=OUT/'checkpoint.json';sm=OUT/'summary.json'
cpj=json.loads(cp.read_text(encoding='utf-8'));sj=json.loads(sm.read_text(encoding='utf-8'));mj=json.loads(man.read_text(encoding='utf-8'));pj=json.loads(plan.read_text(encoding='utf-8'))
expected={(int(t['fiber']),round(float(t['wavelength_nm']),6),int(t['order'])) for t in pj['tasks']}
seen=set(); per_lambda={}; count={'in_array':0,'outside_array':0,'aperture_clip':0,'nonpropagating_order':0,'exception':0,'other':0}; total_rays=0; min_frac=1.0; max_frac=0.0; fractions=[]
for ln_no,line in enumerate(rows.open('r',encoding='utf-8'),1):
 r=json.loads(line);key=(int(r['fiber']),round(float(r['wavelength_nm']),6),int(r['order']))
 if key in seen:raise ValueError(f'duplicate row {key}')
 seen.add(key)
 if len(r['nodes'])!=37 or r['total_rays']!=592:raise ValueError(f'node/ray count mismatch at {key}')
 if len({int(n['node']) for n in r['nodes']})!=37:raise ValueError(f'duplicate node id {key}')
 masks=[]
 for n in r['nodes']:
  mask=int(n['accepted_mask_hex'],16)
  if mask<0 or mask>0xFFFF:raise ValueError(f'invalid 16-direction mask {key}')
  if mask.bit_count()!=int(n['accepted_directions']):raise ValueError(f'mask count mismatch {key}')
  if sum(n['state_counts'].values())!=16:raise ValueError(f'direction state count mismatch {key}')
  for state,v in n['state_counts'].items():count[state if state in count else 'other']+=int(v);total_rays+=int(v)
  masks.append((float(n['area_weight']),mask))
 frac=float(r['area_weighted_fraction'])
 if not math.isfinite(frac) or not 0<=frac<=1+1e-12:raise ValueError(f'bad weighted fraction {key}')
 min_frac=min(min_frac,frac);max_frac=max(max_frac,frac);fractions.append({'fiber':key[0],'wavelength_nm':key[1],'order':key[2],'fraction':frac,'reasons':r['reasons']})
 per_lambda.setdefault(key[1],[]).append({'key':key,'mask_by_node':masks,'order':key[2],'fraction':frac,'reasons':r['reasons']})
if seen!=expected:raise ValueError(f'task mismatch: expected={len(expected)}, got={len(seen)}, missing={len(expected-seen)}, extra={len(seen-expected)}')
if cpj.get('stage')!='complete' or cpj.get('completed')!=len(expected) or cpj.get('total')!=len(expected):raise ValueError('checkpoint incomplete')
if sha(rows)!=cpj['rows_sha256'] or sha(rows)!=sj['rows_sha256']:raise ValueError('rows hash mismatch')
if sha(man)!=cpj['manifest_sha256'] or sha(man)!=sj['manifest_sha256']:raise ValueError('manifest hash mismatch')
if sha(sm)!=cpj['summary_sha256']:raise ValueError('summary hash mismatch')
if total_rays!=len(expected)*592:raise ValueError('total ray count mismatch')
union=[]
for lam,records in sorted(per_lambda.items()):
 nodes={}
 for rec in records:
  for idx,(w,mask) in enumerate(rec['mask_by_node']):
   if idx not in nodes:nodes[idx]=[w,0]
   nodes[idx][1]|=mask
 denom=sum(v[0]*16 for v in nodes.values())
 accepted=sum(w*mask.bit_count() for w,mask in nodes.values())
 union.append({'wavelength_nm':lam,'orders_tested':sorted(r['order'] for r in records),'order_task_count':len(records),'selected_order_union_area_weighted_fraction':accepted/denom if denom else None})
pilot_cov=[json.loads(x) for x in (RES/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/coverage_by_fiber_wavelength.jsonl').open(encoding='utf-8')]
plan_waves=sorted(per_lambda); integer_rows=[]
for row in pilot_cov:
 lam=float(row['wavelength_nm'])
 if lam not in per_lambda:continue
 records=per_lambda[lam]; tested={r['order'] for r in records}; assigned=set(map(int,row['assigned_orders'])); missing=sorted(assigned-tested)
 by_node={}
 for rec in records:
  if rec['order'] not in assigned:continue
  for idx,(w,mask) in enumerate(rec['mask_by_node']):
   if idx not in by_node:by_node[idx]=[w,0]
   by_node[idx][1]|=mask
 den=sum(x[0]*16 for x in by_node.values()); num=sum(w*mask.bit_count() for w,mask in by_node.values())
 integer_rows.append({'wavelength_nm':lam,'assigned_orders':sorted(assigned),'missing_assigned_orders':missing,'assigned_order_union_fraction':num/den if den else None,'pilot_1nm_assigned_fraction':row['area_weighted_assigned_union_fraction']})
matched=[x for x in integer_rows if not x['missing_assigned_orders'] and x['assigned_order_union_fraction'] is not None]
report={'status':'F1_ADAPTIVE_FINITE_GEOMETRY_AUDIT_NOT_ACCEPTANCE','manifest_sha256':sha(man),'plan_sha256':sha(plan),'rows_sha256':sha(rows),'checkpoint_sha256':sha(cp),'summary_sha256':sha(sm),'task_count':len(seen),'wavelength_group_count':len(per_lambda),'full_core_nodes_per_task':37,'directions_per_node':16,'ray_count':total_rays,'weighted_order_fraction_min':min_frac,'weighted_order_fraction_max':max_frac,'lowest_single_order_rows':sorted(fractions,key=lambda x:(x['fraction'],x['wavelength_nm'],x['order']))[:20],'state_counts':count,'selected_order_unions_by_wavelength':union,'integer_wavelength_comparison':{'matched_cells':len(matched),'cells_missing_assigned_orders':sum(bool(x['missing_assigned_orders']) for x in integer_rows),'pilot_assigned_union_min':min((x['pilot_1nm_assigned_fraction'] for x in matched),default=None),'refined_assigned_union_min':min((x['assigned_order_union_fraction'] for x in matched),default=None),'max_abs_change_vs_1nm_pilot':max((abs(x['assigned_order_union_fraction']-x['pilot_1nm_assigned_fraction']) for x in matched),default=None),'rows':integer_rows},'checks':{'task_keys_exact':True,'all_tasks_37_nodes':True,'all_16bit_masks_valid':True,'state_count_sums_valid':True,'no_duplicate_task_or_node':True,'checkpoint_complete':True,'rows_hash_bound':True,'manifest_hash_bound':True,'summary_hash_bound':True,'all_checks_pass':True},'limitations':['f1 only; selected 24 of 148 f1 handoff brackets, top 15 corrected schedule centerline margins, endpoints.','Grid is 0.0625nm only in selected brackets/local neighborhoods, not a complete 200-600nm scan.','The per-lambda union combines only planned nearby orders; it is not the taskbook assigned-order efficiency or physical reception proof.','Finite 37 core nodes ×16 NA directions only; no continuous interpolation/error bound, no mechanical bodies (BODIES empty), no diffraction efficiency.','Runner stores masks and state counts, not detector XY/margin per ray; this audit cannot give new refined edge-margin bounds.','No PSF, pixel-integrated extraction, W90, or FWHM result.']}
out=AUD/'result.json';out.write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps({'output':str(out.relative_to(ROOT)).replace('\\\\','/'),'sha256':sha(out),'task_count':len(seen),'wavelength_group_count':len(per_lambda),'ray_count':total_rays,'fraction_range':[min_frac,max_frac],'state_counts':count,'all_checks_pass':True},indent=2,ensure_ascii=False))
