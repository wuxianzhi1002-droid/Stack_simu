"""Test native backwards tracing of an untouched vendor focusing model."""
from pathlib import Path
import argparse,json
import numpy as np
from import_vendor import connect,sha

def main(imported,output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False)
    app=None;report={'products':[],'full_path_qualified':False,'source_sha256':sha(__file__)}
    try:
        Z,c,app=connect();s=app.PrimarySystem
        for folder in sorted(imported.iterdir()):
            if not folder.is_dir():continue
            src=folder/'vendor_unchanged.zmx';s.LoadFile(str(src),False)
            with np.load(folder/'focus_600nm.npz',allow_pickle=False) as n:directions=-n['rays'][:,7:10]
            tool=s.Tools.OpenBatchRayTrace()
            try:
                d=tool.CreateDirectUnpol(len(directions),Z.Tools.RayTrace.RaysType.Real,4,1)
                for ray in directions:d.AddRay(1,0.,0.,0.,*[float(v) for v in ray])
                tool.RunAndWaitForCompletion();d.StartReadingResults()
                rays=[]
                for _ in directions:rays.append([float(v) for v in d.ReadNextResult(0,0,0,*([0.]*10))])
            finally:tool.Close()
            rays=np.asarray(rays);np.savez_compressed(output/(folder.name+'.npz'),raw_rays=rays,initial_directions=directions)
            row={'name':folder.name,'raw_first':rays[:2].tolist(),'errors':np.unique(rays[:,2]).tolist(),'vignettes':np.unique(rays[:,3]).tolist()}
            report['products'].append(row);print(json.dumps(row),flush=True)
    except Exception:
        import traceback;report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        (output/'native_reverse_trace.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--imported',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.imported,a.output)
