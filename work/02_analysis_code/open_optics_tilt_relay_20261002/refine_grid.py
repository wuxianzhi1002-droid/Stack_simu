"""Expanded wavelength grid gate, including the newly discovered worst point."""
import argparse,json,time
from pathlib import Path
import numpy as np
from spatial import Cavity
from run_tests import CONFIGS,save
from threadpoolctl import threadpool_limits
threadpool_limits(2)

def main(out):
    old=json.loads((out/'spatial.json').read_text())['rows']
    names=[n for n in CONFIGS if not n.startswith('pupil')];rows=[];start=time.perf_counter()
    for w in [200.,251.55311764705883,400.,600.]:
        for n in [512,1024]:
            known=[r for r in old if r['w_nm']==w and r['N']==n and r['side_m']==.0016 and r['case'] in names]
            if len(known)==len(names):rows.extend(known);continue
            c=Cavity(w,n=n,beta_deg=(.0008,.0006));paths=c.paths()
            rows.extend([{'w_nm':w,'N':n,'side_m':.0016,'case':name,'R':c.intensity(paths,**CONFIGS[name])} for name in names])
            save(out/'grid512_checkpoint.json',{'rows':rows});print('GRID',w,n,time.perf_counter()-start,flush=True)
    checks=[]
    for name in names:
        diff=[]
        for w in [200.,251.55311764705883,400.,600.]:
            rr=[r['R'] for r in rows if r['w_nm']==w and r['case']==name]
            diff.append(abs(rr[1]-rr[0]))
        checks.append({'case':name,'max_abs_R_512_to_1024':max(diff),'passed':max(diff)<2e-5})
    save(out/'spatial_gate512.json',{'rows':rows,'checks':checks,'criterion_max_abs_R':2e-5,
        'note':'Four N512->1024 wavelength checks, including a former failure; not a uniform spectral bound.'})
    print('GRIDFINAL',checks,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args();main(Path(args.out))
