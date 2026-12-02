"""P1 v22 smoke: propagate native ray intersections in explicit physical-direction segments."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,subprocess,traceback
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v17/b1_shared_image_nominal_two_oap_v10.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v22"
spec=importlib.util.spec_from_file_location("b1_h_v22",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
MIRRORS=(3,6)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def trace_from(Z,s,start,end,starts):
    tool=s.Tools.OpenBatchRayTrace()
    try:
        data=tool.CreateDirectUnpol(len(starts),Z.Tools.RayTrace.RaysType.Real,start,end)
        for xyz,lmn in starts:data.AddRay(1,*map(float,xyz),*map(float,lmn))
        tool.RunAndWaitForCompletion()
        if not data.StartReadingResults():raise RuntimeError(f"StartReadingResults false {start}->{end}")
        vals=[]
        for _ in starts:
            v=data.ReadNextResult(0,0,0,*([0.]*10));vals.append([bool(v[0]),int(v[1]),int(v[2]),int(v[3]),*[float(x) for x in v[4:]]])
        return np.asarray(vals,float)
    finally:tool.Close()
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v22 output exists; preserve and increment")
    ps=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    existing=[x for x in ps if any(k in x.lower() for k in ("opticstudio","zemax","zosapi"))]
    r={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v22","purpose":"Native segmented propagation sign-convention smoke; no acceptance claim","model_path":str(MODEL),"model_sha256":sha(MODEL),"helper_sha256":sha(HELPER),"preexisting_processes":existing,"cases":[],"errors":[]};app=None
    try:
        if existing:raise RuntimeError("Pre-existing OpticStudio process; refuse to start")
        Z,con,app=h.connect();s=app.PrimarySystem;s.LoadFile(str(MODEL),False)
        r.update({"opticstudio_version":str(app.OpticStudioVersion),"license_valid":bool(app.IsValidLicenseForAPI)})
        fields=[{"name":"C","kind":"roi_center","x_mm":0.,"y_mm":0.}]
        pupils=h.make_pupils()
        for wave in (200.,400.,600.):
            s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave/1000.;s.UpdateStatus()
            rays,first=h.trace_to(Z,s,3,fields,pupils);a=np.asarray(first,float)
            # DirectUnpol endpoint at a mirror reports the reflected direction in the unfolded sign convention.
            next_starts=[]
            for v in a:next_starts.append((v[4:7],v[7:10]*-1.))
            b=trace_from(Z,s,3,6,next_starts)
            next2=[]
            for v in b:next2.append((v[4:7],v[7:10])) # after two reflections parity is even
            c=trace_from(Z,s,6,8,next2)
            case={"wavelength_nm":wave,"input_rays":len(pupils),"valid_at_M1":int(np.sum((a[:,0]==1)&(a[:,2]==0))),"valid_at_M2":int(np.sum((b[:,0]==1)&(b[:,2]==0))),"valid_at_image":int(np.sum((c[:,0]==1)&(c[:,2]==0))),"M2_errors":{str(e):int(np.sum(b[:,2]==e)) for e in sorted(set(b[:,2].astype(int)))},"image_errors":{str(e):int(np.sum(c[:,2]==e)) for e in sorted(set(c[:,2].astype(int)))}}
            r["cases"].append(case)
            with (OUT/"segmented_smoke.csv").open("a",newline="",encoding="utf-8") as f:
                w=csv.writer(f)
                if f.tell()==0:w.writerow(["wave_nm","pupil","M1_ok","M1_error","M1_raw_lmn","M2_ok","M2_error","M2_xyz","M2_raw_lmn","image_ok","image_error","image_xyz"])
                for i,p in enumerate(pupils):w.writerow([wave,p["id"],int(a[i,0]),int(a[i,2]),json.dumps(a[i,7:10].tolist()),int(b[i,0]),int(b[i,2]),json.dumps(b[i,4:7].tolist()),json.dumps(b[i,7:10].tolist()),int(c[i,0]),int(c[i,2]),json.dumps(c[i,4:7].tolist())])
            (OUT/"segmented_smoke_report.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
            print(json.dumps(case),flush=True)
    except Exception:r["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();r["owned_instance_closed"]=True
            except Exception:r["owned_instance_close_error"]=traceback.format_exc()
        (OUT/"segmented_smoke_report.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if not r["errors"] else 1
if __name__=="__main__":raise SystemExit(main())
