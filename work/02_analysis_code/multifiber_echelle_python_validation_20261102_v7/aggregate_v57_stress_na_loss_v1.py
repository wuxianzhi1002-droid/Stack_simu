from pathlib import Path
import json,hashlib,collections
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'; IN=RES/'v57_core_na_union_gap_audit_v2/gap_details.json'; OUT=RES/'v57_stress_na_loss_summary_v1';OUT.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
d=json.loads(IN.read_text(encoding='utf-8')); report={'input_sha256':sha(IN),'comparison':d['comparison'],'scenarios':{},'limits':'Only 35 gap contexts per NA, sampled branch candidates, finite source/direction grids and clear apertures. Not the primary NA, no physical bodies/efficiencies/diffraction.'}
for screen in ('interior16','rho1_exact'):
 report['scenarios'][screen]={}
 for na in (.02,.1,.22):
  rows=[r for r in d[screen]['records'] if abs(float(r['na'])-na)<1e-10];fr=[float(r['union_fraction']) for r in rows];loss=collections.Counter()
  for r in rows:loss.update(r['first_loss_counts'])
  report['scenarios'][screen][str(na)]={'context_count':len(rows),'roles':dict(collections.Counter(r['role'] for r in rows)),'union_fraction_mean':sum(fr)/len(fr),'union_fraction_min':min(fr),'union_fraction_max':max(fr),'first_loss_ray_state_counts':dict(loss),'contexts':[{'fiber':int(r['fiber']),'wavelength_nm':float(r['wavelength_nm']),'role':r['role'],'source_mode':r['source_mode'],'candidate_orders':r['candidate_orders'],'union_fraction':r['union_fraction']} for r in rows]}
op=OUT/'summary.json';op.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'output':str(op),'sha256':sha(op),'input_sha256':sha(IN),'scenario_summaries':{s:{na:{k:v for k,v in m.items() if k not in ('contexts','roles')} for na,m in n.items()} for s,n in report['scenarios'].items()}},ensure_ascii=False),flush=True)
