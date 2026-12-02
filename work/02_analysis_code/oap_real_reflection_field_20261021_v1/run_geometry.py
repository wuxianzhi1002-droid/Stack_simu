"""One corrected native model, all-real-segment gate before any POP run."""
import datetime,os,sys,traceback
import numpy as np
from common import HERE,OUT,SOURCE,sha,save,state
from model import connect,build,geometry
if __name__=='__main__':
    OUT.mkdir(exist_ok=True);folder=OUT/'geometry_01';folder.mkdir(exist_ok=False);app=None
    state(stage='geometry_running',completed=False,run_folder=str(folder))
    report={'source_sha256':sha(SOURCE),'code_sha256':{p.name:sha(p) for p in HERE.glob('*.py')}}
    try:
        Z,c,app=connect();assert app.IsValidLicenseForAPI;s=app.PrimarySystem
        report['changes']=build(Z,s);s.SaveAs(str(folder/'real_reflection.zmx'))
        result,a=geometry(Z,s);report['geometry']=result
        np.savez_compressed(folder/'native_rays.npz',**{f's{i}_{k}':v for i,row in a.items() for k,v in row.items()})
        report['passed']=result['passed'];print(result,flush=True)
    except Exception:
        report['passed']=False;report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        report['source_unchanged']=sha(SOURCE)==report['source_sha256'];save(folder/'geometry_report.json',report)
        state(stage='geometry_passed' if report['passed'] else 'geometry_failed',completed=False,
              geometry_report=str(folder/'geometry_report.json'),next_step='Native 200/400/600nm x/y POP and independent field/sampling readback after geometry passes')
    raise SystemExit(0 if report['passed'] else 1)
