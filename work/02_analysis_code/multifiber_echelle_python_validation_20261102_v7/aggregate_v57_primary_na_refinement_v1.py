from pathlib import Path
import json,hashlib,math
import numpy as np
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'; SCHED=RES/'v57_fullband_lsf_candidate_schedule_20261103.json'; V1=RES/'v57_primary_na_handoff_angular_refine_v1/groups.jsonl'; V2=RES/'v57_primary_na_handoff_midpoints_angular_refine_v2/groups.jsonl'; OUT=RES/'v57_primary_na_refinement_aggregate_v1';OUT.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def hash_jsonl(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b);n+=b.count(b'\n')
 return h.hexdigest().upper(),n
def collect(path):
 stats=[]; keymap={}; gap=[]; groups=0
 with path.open('r',encoding='utf-8') as f:
  for line in f:
   if not line.strip():continue
   r=json.loads(line);groups+=1
   fi=int(r['fiber']);lam=float(r['wavelength_nm']);mode=r['source_mode'];assigned={int(m) for m,v in r['candidate_order_assignments'].items() if v}
   # Per sample direction, best active scheduled branch edge margin. A miss has no accepted branch.
   for kind,field,nray in (('interior','interior_results',len(r['nodes'][0]['orders'][0]['interior_results'])),('rho1','boundary_results',len(r['nodes'][0]['orders'][0]['boundary_results']))):
    best=[];miss=0
    for node in r['nodes']:
     om={int(x['order']):x for x in node['orders']}
     for j in range(nray):
      margins=[];hit=False
      for m in assigned:
       ray=om[m][field][j]
       if ray['state']=='in_array':hit=True
       if 'edge_margin_px' in ray:margins.append(float(ray['edge_margin_px']))
      if hit:best.append(max([x for x in margins if x>=0],default=0.0))
      else:miss+=1
    rec={'key':r['key'],'fiber':fi,'wavelength_nm':lam,'mode':mode,'roles':r['roles'],'kind':kind,'candidate_union_fraction':r['candidate_order_union_interior']['fraction'] if kind=='interior' else r['candidate_order_union_rho1']['fraction'],'missing_source_direction_pairs':miss,'accepted_union_min_margin_px':float(min(best)) if best else None,'accepted_union_p01_margin_px':float(np.quantile(best,.01)) if best else None,'accepted_union_median_margin_px':float(np.median(best)) if best else None}
    stats.append(rec)
   # Compact per-order acceptance and margins for handoff comparisons.
   omap={}
   for nd in r['nodes']:
    for o in nd['orders']:
     m=int(o['order']); ir=o['interior_results'];br=o['boundary_results'];omap.setdefault(m,{'assigned':bool(o['assigned_schedule_order']),'interior_hit':0,'interior_n':0,'boundary_hit':0,'boundary_n':0,'margins':[]})
     z=omap[m];z['interior_hit']+=sum(x['state']=='in_array' for x in ir);z['interior_n']+=len(ir);z['boundary_hit']+=sum(x['state']=='in_array' for x in br);z['boundary_n']+=len(br);z['margins'] += [float(x['edge_margin_px']) for x in ir+br if 'edge_margin_px' in x]
   key=(fi,round(lam,9),mode)
   keymap[key]={str(m):{'assigned_schedule_order':v['assigned'],'interior_accept_fraction':v['interior_hit']/v['interior_n'],'rho1_accept_fraction':v['boundary_hit']/v['boundary_n'],'minimum_margin_px':min(v['margins']) if v['margins'] else None} for m,v in omap.items()}
   if r['candidate_order_union_interior']['fraction']<1 or r['candidate_order_union_rho1']['fraction']<1:gap.append({'key':r['key'],'roles':r['roles'],'interior_union':r['candidate_order_union_interior']['fraction'],'rho1_union':r['candidate_order_union_rho1']['fraction']})
 return stats,keymap,gap,groups

def bracket_compare(sched,k1,k2):
 S=json.loads(sched.read_text(encoding='utf-8'));out=[];missing=0
 for h in S['handoff_transition_probes']:
  f=int(h['fiber']);m=int(h['order']);a,b=map(float,h['bracket_nm']);mid=(a+b)/2
  rows=[k1.get((f,round(x,9),'sentinel5')) for x in (a,mid,b)]
  if any(x is None for x in rows):missing+=1;continue
  orders={m-1,m,m+1};deltas=[]
  for order in orders:
   vals=[]
   for row in rows:
    q=row.get(str(order));vals.append(None if q is None else q['interior_accept_fraction'])
   if all(x is not None for x in vals):
    deltas.append({'order':order,'assigned_schedule_left_mid_right':[rows[i].get(str(order),{}).get('assigned_schedule_order') for i in range(3)],'left_mid_right_accept_fraction':vals,'max_delta':max(vals)-min(vals)})
  md=max([x['max_delta'] for x in deltas],default=0.0)
  if md>0:out.append({'fiber':f,'order':m,'bracket_nm':[a,b],'midpoint_nm':mid,'order_acceptance':deltas,'largest_accept_fraction_delta':md})
 return {'brackets_total':len(S['handoff_transition_probes']),'brackets_missing_any_sample':missing,'brackets_with_sampled_acceptance_change':len(out),'change_examples':sorted(out,key=lambda x:-x['largest_accept_fraction_delta'])[:100]}

h1,n1=hash_jsonl(V1);h2,n2=hash_jsonl(V2);s1,k1,g1,c1=collect(V1);s2,k2,g2,c2=collect(V2)
def summarize(stats,gaps,groups):
 out={}
 for kind in ('interior','rho1'):
  a=[x for x in stats if x['kind']==kind]
  vals=[x['candidate_union_fraction'] for x in a];m=[x['accepted_union_min_margin_px'] for x in a if x['accepted_union_min_margin_px'] is not None]
  out[kind]={'group_kind_rows':len(a),'min_union_fraction':min(vals) if vals else None,'group_rows_with_any_gap':sum(v<1 for v in vals),'accepted_pair_min_margin_px':min(m) if m else None,'accepted_pair_p01_margin_px':float(np.quantile(m,.01)) if m else None,'accepted_pair_median_margin_px':float(np.median(m)) if m else None,'lowest_margin_examples':sorted([x for x in a if x['accepted_union_min_margin_px'] is not None],key=lambda z:z['accepted_union_min_margin_px'])[:30]}
 return {'groups':groups,'gaps':len(gaps),'gap_examples':gaps[:100],'coverage_and_margin':out}
report={'inputs':{'schedule_sha256':sha(SCHED),'v1_jsonl_sha256':h1,'v1_rows':n1,'v2_jsonl_sha256':h2,'v2_rows':n2},'v1':summarize(s1,g1,c1),'v2':summarize(s2,g2,c2),'handoff_wavelength_comparison':bracket_compare(SCHED,k1,k2),'limits':'Finite-source and finite angular/wavelength sample geometry only; no derivative-based continuous bound, no actual solids (BODIES={}), diffraction/efficiency, or final P4 extraction.'}
op=OUT/'summary.json';op.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'output':str(op),'sha256':sha(op),'v1_rows':n1,'v2_rows':n2,'v1_gaps':len(g1),'v2_gaps':len(g2),'handoff_comparison':report['handoff_wavelength_comparison']['brackets_with_sampled_acceptance_change']},ensure_ascii=False),flush=True)
