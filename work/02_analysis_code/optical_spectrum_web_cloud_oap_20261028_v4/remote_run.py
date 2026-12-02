"""A single cloud job; no generated truth or previous fitted start in inversion."""
import argparse,json,os,shutil,subprocess,sys,time,traceback
from pathlib import Path
import numpy as np
from settings import *
from engine import inputs,DATA,BASE,qualify,generate,field

def main(job):
    start=time.monotonic();out=job/'output';out.mkdir(exist_ok=False)
    request=json.loads((job/'request.json').read_text(encoding='utf-8'))
    def notify(stage,fraction,**kw):
        state(out/'progress.json',{'stage':stage,'progress':round(fraction*100,1),'time':now(),'seconds':time.monotonic()-start,**kw})
        print(json.dumps({'stage':stage,'fraction':fraction,**kw}),flush=True)
    def cancelled():return (job/'cancel.request').exists()
    try:
        if cancelled():raise InterruptedError('Cancelled before computation')
        notify('initializing',.01)
        release=Path(__file__).resolve().parent.parent
        if request['kind']=='qualify':
            result=qualify(DEFAULT,out,notify);result['release_sha256']=sha(release/'code.sha256')
            save(out/'qualification.json',result)
        else:
            q=json.loads((release/'qualification.json').read_text(encoding='utf-8'))
            assert q['pass'] and q['release_sha256']==sha(release/'code.sha256')
            if request['kind']=='simulate':
                p=validate(request['parameters']);result=generate(p,out,notify,cancelled)
            elif request['kind']=='invert_unknown':
                bounds=validate_bounds(request.get('inverse_bounds'))
                assert sha(job/'observations.npz')==request['observation_sha256']
                with np.load(job/'observations.npz',allow_pickle=False) as z:
                    obs=z['spectra'];axis=z['wavelength_nm']
                    assert obs.shape==(5,20001) and np.isfinite(obs).all() and axis.shape==(20001,)
                inverse=job/'inverse';inverse.mkdir();data=inverse/'data';data.mkdir();code=inverse/'code';code.mkdir()
                for p in (release/'inverse_code').glob('*.py'):shutil.copy2(p,code/p.name)
                shutil.copy2(release/'code/inverse_entry.py',code/'inverse_entry.py')
                shutil.copytree(release/'inverse_frozen',inverse/'frozen')
                for name in ('instrument.json','instrument.npz'):shutil.copy2(DATA/name,data/name)
                calibration=BASE/'data/reference_calibration.npz';assert sha(calibration)==inputs()['reference_calibration_sha256']
                shutil.copy2(calibration,data/'reference_calibration.npz');shutil.copy2(job/'observations.npz',data/'observations.npz')
                _,metadata,_=field(400.)
                with np.load(job/'observations.npz',allow_pickle=False) as obs_meta:
                    centers=obs_meta['roi_centers_um'].astype(float).tolist();diameter=float(obs_meta['roi_diameter_um'])
                opt=validate_inverse_options(request.get('inverse_options'))
                known={'roi_um':diameter,'centers_nm':[[x*1000,y*1000] for x,y in centers],
                       'planes':{k:{'R':metadata['planes'][k]['R']} for k in ('8','10','13','15')},
                       'reference_material':'Nominal Corning C79-80','source_quadrature_converged':False,
                       'inverse_model':'13-path TMM + local wedge + uniform disk ROI; not full-spatial inverse'}
                save(data/'known.json',known);save(data/'bounds.json',bounds)
                save(out/'truth_isolation.json',{'known_keys':list(known),'unknown_generated_parameters_supplied':False,
                     'previous_fitted_starts_loaded':False,'seed':opt['seed'],'inverse_options':opt,'inverse_bounds':bounds,
                     'calibration_scope':'Fixed independent reference arm; nominal, not measured calibration'})
                notify('inverse_running',.1)
                cmd=[sys.executable,'-u',str(code/'inverse_entry.py'),'--observations',str(data/'observations.npz'),
                    '--instrument',str(data/'known.json'),'--output',str(out/'inverse_result'),'--generations',str(opt['generations']),
                    '--population-size',str(opt['population']),'--local-nfev',str(opt['local_nfev']),'--seed',str(opt['seed'])]
                save(out/'inverse_command.json',{'argv':cmd})
                with (out/'inverse.stdout').open('xb') as so,(out/'inverse.stderr').open('xb') as se:
                    proc=subprocess.Popen(cmd,stdout=so,stderr=se)
                    while proc.poll() is None:
                        if cancelled():proc.terminate();proc.wait(timeout=10);raise InterruptedError('Cancelled own inverse subprocess')
                        progress=out/'inverse_result/progress.json'
                        if progress.exists():
                            try:
                                d=json.loads(progress.read_text());notify('inverse_running',.2,solver=d)
                            except (json.JSONDecodeError,OSError):pass
                        time.sleep(2)
                assert proc.returncode==0,('inverse exited',proc.returncode)
                result=json.loads((out/'inverse_result/summary.json').read_text())
                result.update(inverse_bounds=bounds,inverse_options=opt,kernel_version=VERSION,actual_apparatus_qualified=False)
                save(out/'report.json',result)
            else:raise ValueError('Unsupported cloud kind')
        notify('completed',1.,kind=request['kind'])
        files={str(p.relative_to(job)):sha(p) for p in out.rglob('*') if p.is_file()}
        save(job/'completed.json',{'time':now(),'files':files,'request_sha256':sha(job/'request.json'),
                                 'release_sha256':sha(release/'code.sha256')})
        return 0
    except InterruptedError:
        notify('cancelled',0.);return 130
    except Exception:
        error=traceback.format_exc();save(out/'failure.json',{'error':error});notify('failed',0.,error=error);return 1

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--job',type=Path,required=True);raise SystemExit(main(p.parse_args().job))
