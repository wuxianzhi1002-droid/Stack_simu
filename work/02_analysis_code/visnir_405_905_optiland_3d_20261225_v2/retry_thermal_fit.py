"""Retry failed 5a temperatures from their original terminal parameters."""
from runtime_lock import OUT, bootstrap, write_json
bootstrap()
import json
import numpy as np
import pandas as pd
from layer2_contract_adapter import SpectralResponse, load_contract
from run_layer2_gate import calibration, refine, score

def run():
    route="5a"
    cal,weights=calibration(route)
    with (OUT/"pmma_thermal_cases_5a.json").open(encoding="utf-8") as stream:
        cases=json.load(stream)
    table=pd.read_csv(OUT/"pmma_thermal_sweep_5a.csv")
    failed=table.loc[~table.accepted]
    response=SpectralResponse(route,cal,load_contract(),real=True)
    results=[]
    for r in failed.itertuples():
        p=np.array(cases[r.case]["parameters"])
        start=np.array(json.loads(r.fit))
        air=r.dT_K if r.mode in ("air_only","both") else 0.
        etalon=r.dT_K if r.mode in ("etalon_only","both") else 0.
        obs=response.evaluate(p,response.operator(delta_air=air,delta_etalon=etalon))
        retry,_=refine(response,obs,weights,(start,),max_nfev=125)
        results.append(dict(case=r.case,mode=r.mode,dT_K=r.dT_K,initial_status=r.status,
                            retry=retry,metrics=score(p,retry["fit"],response.centers)))
        print(r.case,r.dT_K,retry["status"],retry["nfev"],flush=True)
    write_json(OUT/"pmma_thermal_trf_retries_5a.json",results)

if __name__=="__main__":
    run()
