"""P1 v21: compare ZOS-API start-surface LMN sign conventions without saving model changes."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,subprocess,traceback
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
TRACE=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v16/trace_shared_image.py"
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v17/b1_shared_image_nominal_two_oap_v10.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v21"
spec=importlib.util.spec_from_file_location("b1_h_v21",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
ts=importlib.util.spec_from_file_location("b1_t_v21",TRACE);t=importlib.util.module_from_spec(ts);ts.loader.exec_module(t)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def direct(Z,s,start,end,rays,flip):
    tool=s.Tools.OpenBatchRayTrace()
    try:
        data=tool.CreateDirectUnpol(len(rays),Z.Tools.RayTrace.RaysType.Real,start,end)
        for a in rays:
            lm=np.asarray(a[7:10],float)*( -1. if flip else 1.)
            data.AddRay(1,*[float(x) for x in a[4:7]],*[float(x) for x in lm])
        tool.RunAndWaitForCompletion();data.StartReadingResults();out=[]
        for _ in rays:
            v=data.ReadNextResult(0,0,0,*([0.]*10));out.append([bool(v[0]),int(v[1]),int(v[2]),int(v[3]),*[float(x) for x in v[4:]]])
        return out
    finally:tool.Close()
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v21 output exists; increment")
    procs=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    existing=[p for p in procs if any(k in p.lower() for k in ("opticstudio","zemax","zosapi"))]
    r={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v21","model_path":str(MODEL),"model_sha256":sha(MODEL),"helper_sha256":sha(HELPER),"trace_logic_sha256":sha(TRACE),"preexisting_processes":existing,"cases":[],"errors":[]};app=None
    try:
        if existing:raise RuntimeError("Pre-existing OpticStudio process; refuse")
        Z,con,app=h.connect();s=app.PrimarySystem;s.LoadFile(str(MODEL),False)
        r.update({"opticstudio_version":str(app.OpticStudioVersion),"license_valid":bool(app.IsValidLicenseForAPI)})
        pupils=h.make_pupils();field=[{"name":"C","kind":"roi_center","x_mm":0.,"y_mm":0.}]
        with (OUT/"direction_sign_test.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.writer(f);w.writerow(["wave_nm","convention","pupil","success","ray_number","error_code","vignette","xyz_lmn_intensity"])
            for wave in (200.,400.,600.):
                s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave/1000.;s.UpdateStatus()
                _,pre=h.trace_to(Z,s,5,field,pupils);raw=np.asarray(pre,float)
                c={"wave_nm":wave,"upstream_valid":int(np.sum((raw[:,0]==1)&(raw[:,2]==0))),"conventions":[]}
                for flip,name in ((False,"reported_LMN"),(True,"negated_LMN")):
                    got=direct(Z,s,5,6,raw,flip);vcount=sum(q[0] and q[2]==0 for q in got)
                    for pu,q in zip(pupils,got):w.writerow([wave,name,pu["id"],int(q[0]),q[1],q[2],q[3],json.dumps(q[4:])])
                    c["conventions"].append({"name":name,"valid":int(vcount),"total":len(got),"error_counts":{str(e):sum(q[2]==e for q in got) for e in sorted(set(q[2] for q in got))}})
                r["cases"].append(c);print(json.dumps(c),flush=True)
                (OUT/"direction_sign_report.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    except Exception:r["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();r["owned_instance_closed"]=True
            except Exception:r["owned_instance_close_error"]=traceback.format_exc()
        (OUT/"direction_sign_report.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if not r["errors"] else 1
if __name__=="__main__":raise SystemExit(main())
