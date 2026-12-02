"""Read chief-ray coordinates at each saved surface to diagnose a derived copy."""
from pathlib import Path
import argparse,json
from import_vendor import connect,sha

def main(source,output):
    if output.exists():raise FileExistsError(output)
    Z,c,app=connect();report={'source':str(source),'sha256':sha(source),'surfaces':[]}
    try:
        s=app.PrimarySystem;s.LoadFile(str(source.resolve()),False)
        for i in range(1,s.LDE.NumberOfSurfaces):
            tool=s.Tools.OpenBatchRayTrace()
            try:
                d=tool.CreateDirectUnpol(1,Z.Tools.RayTrace.RaysType.Real,0,i)
                d.AddRay(1,0.,0.,0.,0.,0.,1.)
                tool.RunAndWaitForCompletion();d.StartReadingResults()
                result=d.ReadNextResult(0,0,0,*([0.]*10))
                row={'surface':i,'ray':[float(v) for v in result]}
                try:row['global_matrix']=[float(v) for v in s.LDE.GetGlobalMatrix(i,*([0.]*12))]
                except Exception as e:row['matrix_error']=str(e)
                report['surfaces'].append(row)
            finally:tool.Close()
    finally:app.CloseApplication()
    output.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.source,a.output)
