"""Preserved deterministic local layout search, no native or PSF run."""
from layout_geometry import *
from scipy.optimize import differential_evolution
from datetime import datetime,timezone
import hashlib
OUT=ROOT/'work/04_results_and_datasets'/C.name
def serial(x):
 if isinstance(x,np.ndarray):return x.tolist()
 if isinstance(x,dict):return {k:serial(v) for k,v in x.items() if k!='equations'}
 if isinstance(x,(list,tuple)):return [serial(v) for v in x]
 return x
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if (OUT/'layout_candidate.json').exists():raise FileExistsError('preserve search')
 bounds=[(20,120),(80,260),(100,450),(160,650),(80,500),(80,500)]
 r=differential_evolution(objective,bounds,popsize=8,maxiter=100,seed=20261101,polish=False,workers=1,tol=1e-7)
 q=layout(r.x);report={'task_id':'TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','report_id':'REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','phase':'P1 physical layout search only','x':r.x.tolist(),'objective':float(r.fun),'optimizer_success':bool(r.success),'nfev':r.nfev,'finished_utc':datetime.now(timezone.utc).isoformat(),'min_forward_mm':float(q['forward'].min()),'nonforward_penalty':q['bad'],'body_collision_count':q['collisions'],'collision_summary':q['collision_summary'],'layout':serial(q),'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in C.iterdir() if p.is_file()},'limits':['Representative working-order chief geometric prefilter only.','Native vector-law/body audit and full source/pupil diagnostics still required.','All source and final optical targets unchanged.']}
 (OUT/'layout_candidate.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k not in ['layout','source_sha256']}))
if __name__=='__main__':main()
