from pathlib import Path
import json,importlib.util,numpy as np,gc
T=Path(__file__).resolve().parents[1]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
Q=load('q',T/'review/refined_source_quadrature_v1.py');S=load('s',T/'review/refined_source_equations_v1.py');rows=[]
for nc,na in [(32,48),(64,48),(128,48),(32,96),(32,192),(128,192)]:
 rays,d=Q.sample(591.891889820279,nc,na);d['positions']=d['source_position'][:,None,:];d['directions']=d['source_direction'][:,None,:];r=S.check_source(d,Q.P,nc,na);rows.append(dict(ncore=nc,nangle=na,**r));print(nc,na,r['passed'],flush=True)
 if (nc,na)==(32,48):
  d['positions']=d['positions'].copy();d['positions'][0,0,0]+=.01;negative=not S.check_source(d,Q.P,nc,na)['passed']
 del rays,d;gc.collect()
out=dict(passed=all(r['passed'] for r in rows) and negative,negative_position_control_rejected=negative,levels=rows,scope='Independent source equation controls against configurable producer, no native trace.');(T/'review/refined_source_equations_controls_v1.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');assert out['passed']
