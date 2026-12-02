"""Compare actual saved stop-input errors with RF-output errors; no optical forward."""
from pathlib import Path
import argparse,json
from common import OUT,save
from native_fields import read_zbf
from verify_fields import compare
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);args=p.parse_args()
    run=OUT/args.run_id;results=[]
    for wave in (200,400,600):
        for pol in ('x','y'):
            a=run/f'w{wave}_{pol}_n1024';b=run/f'w{wave}_{pol}_n2048'
            if not (a/'complete.json').exists() or not (b/'complete.json').exists():continue
            result={'wavelength_nm':wave,'pol':pol}
            for stage,file in [('stop_input','physical_stop_input.zbf'),('RF_output','at_rf.zbf')]:
                result[stage]=compare(read_zbf(a/file),read_zbf(b/file))
            results.append(result)
    save(OUT/(args.run_id+'_stop_sampling_diagnosis.json'),{'cases':results,
         'scope':'Retained arrays only; matching errors suggest inherited discretization, not proof of full propagation correctness',
         'no_changed_gate_no_new_optical_forward':True})
    print(json.dumps(results,indent=2),flush=True)
