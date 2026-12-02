"""Inspect the API's reversal of a copy; never label a tool return as optical pass."""
from pathlib import Path
import argparse,hashlib,json,sys,traceback
from import_vendor import connect,sha


def main(source,output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False)
    report={'source':str(source.resolve()),'source_sha256':sha(source),'script_sha256':sha(__file__),'collimation_qualified':False}
    app=None
    try:
        Z,c,app=connect();s=app.PrimarySystem
        if not s.LoadFile(str(source.resolve()),False):raise RuntimeError('LoadFile failed')
        # Set destination before saving anything; vendor remains read-only.
        s.SaveAs(str(output/'copy_before_reverse.zmx'))
        message=s.LDE.RunTool_ReverseElements(1,3)
        report['reverse_message']=str(message)
        if message is not None:
            for k in ('Text','ErrorCode','Code'):
                try:report[k]=str(getattr(message,k))
                except Exception:pass
        s.UpdateStatus();report['status']=str(s.GetCurrentStatus())
        report['rows']=[]
        for i in range(s.LDE.NumberOfSurfaces):
            r=s.LDE.GetSurfaceAt(i)
            report['rows'].append({'i':i,'type':str(r.Type),'radius':str(r.Radius),'thickness':str(r.Thickness),'conic':float(r.Conic),'semidiameter':float(r.SemiDiameter),'material':str(r.Material)})
        s.SaveAs(str(output/'reversed_unqualified.zmx'))
        report['executed']=True
    except Exception:report['executed']=False;report['error']=traceback.format_exc()
    finally:
        if app is not None:app.CloseApplication();report['own_application_closed']=True
        report['vendor_unchanged']=sha(source)==report['source_sha256']
        (output/'reverse_probe.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(report,ensure_ascii=True),flush=True)
    return 0 if report.get('executed') else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();sys.exit(main(a.source,a.output))
