"""Inspect installed native layout interfaces in an owned standalone Zemax instance."""
from pathlib import Path
import datetime,hashlib,json,sys,traceback
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'work/02_analysis_code/zemax_pop_validation_20261019_v1'))
from connect_probe import connect
OUT=ROOT/'work/04_results_and_datasets/zemax_native_layout_20261021_v1'
def signature(obj):
    import clr
    t=obj if hasattr(obj,'GetMethods') else obj.GetType()
    return {'type':str(t.FullName),'properties':[str(p) for p in t.GetProperties()],
            'methods':[str(m) for m in t.GetMethods() if not str(m.Name).startswith(('get_','set_'))]}
if __name__=='__main__':
    OUT.mkdir(exist_ok=False);report={'time':datetime.datetime.now().astimezone().isoformat()};app=None
    try:
        Z,c,app=connect();assert app.IsValidLicenseForAPI
        s=app.PrimarySystem
        report['application']=signature(app);report['tools']=signature(s.Tools)
        import System,clr
        a=System.Reflection.Assembly.LoadFrom('D:/Program Files/Ansys Zemax OpticStudio 2024 R1.00/ZOSAPI_Interfaces.dll')
        report['types']={str(t.FullName):signature(t) for t in a.GetTypes() if any(k in str(t.FullName) for k in ('Layout','3DViewer','CrossSection','ShadedModel','ImageExport'))}
        report['passed']=True
    except Exception:
        report['passed']=False;report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        (OUT/'installed_layout_api.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'passed':report.get('passed'),'output':str(OUT)},ensure_ascii=True),flush=True)
