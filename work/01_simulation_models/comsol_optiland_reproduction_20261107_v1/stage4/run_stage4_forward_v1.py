from pathlib import Path
import json,time,subprocess,sys,csv,numpy as np
P=Path(__file__).resolve().parent;S=P.parent/'stage2';root=P.parents[3];old=root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';plan=json.loads((S/'stage2_case_plan_v1.json').read_text());lines=list(csv.DictReader((old/'truth_lines_phys_v2step002g64.csv').open(encoding='utf-8-sig')));sig=.006/(2*np.sqrt(2*np.log(2)));nd=np.polynomial.legendre.leggauss(128)[0];affected=sorted({r['order'] for line in lines for r in plan if np.any((float(line['center_nm'])+nd*7*sig>=r['lo_nm'])&(float(line['center_nm'])+nd*7*sig<r['hi_nm']))})
def save(**kw):(P/'stage4_state_v1.json').write_text(json.dumps({'task_id':'TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01','stage':4,'updated':time.time(),**kw},indent=2))
def call(m,n,cont):
 tag=f'order_{m:03d}_g{n}_'+('science' if cont else 'lines');out=P/(tag+'_v1.npz');meta=P/(tag+'_v1.json')
 if out.exists() and meta.exists():return
 with (P/(tag+'_v1.log')).open('ab') as f:r=subprocess.run([sys.executable,'forward_stage4_v1.py',str(m),str(n),'yes' if cont else 'no'],cwd=P,stdout=f,stderr=subprocess.STDOUT)
 if r.returncode:save(status='failed',order=m,step=tag,exit_code=r.returncode);raise RuntimeError(tag)
for m in range(44,132):save(status='running',step='science',order=m);call(m,64,True)
for m in affected:
 for n in (64,128):save(status='running',step='line_convergence',order=m,gauss=n);call(m,n,False)
save(status='science_and_line_convergence_rendered',affected_orders=affected)
