"""One owned native Zemax batch, exact per-case receipts, bounded resumable work."""
from pathlib import Path
import argparse,datetime,json,os,time,traceback
from common import HERE,ROOT,OUT,SOURCE,sha,save,state
from model import connect,build,geometry
from native_fields import case,READER,OLD

def main(args):
    folder=OUT/args.run_id;folder.mkdir(exist_ok=False);app=None;start=time.monotonic()
    manifest={'run_id':args.run_id,'pid':os.getpid(),'started':datetime.datetime.now().astimezone().isoformat(),
              'code_sha256':{p.name:sha(p) for p in HERE.glob('*.py')},'original_model_sha256':sha(SOURCE),
              'zbf_reader_sha256':sha(READER),'stop_source_sha256':sha(OLD/'zbf_stop.py'),
              'waves_nm':args.waves,'polarizations':args.pols,'grids':args.grids,'budget_seconds':args.budget,
              'actual_command':__import__('sys').argv,'unknown_parameters_not_used':True,
              'field_scope':'Native coherent central sub-source controls; NOT finite EQ99X source ensemble or fullband qualification'}
    save(folder/'manifest.json',manifest);rows=[];stop_reason='completed'
    try:
        Z,c,app=connect();assert app.IsValidLicenseForAPI;s=app.PrimarySystem
        for grid in args.grids:
            for wave in args.waves:
                for pol in args.pols:
                    if time.monotonic()-start>=args.budget:stop_reason='budget';break
                    label=f'w{wave:g}_{pol}_n{grid}';work=folder/label;work.mkdir()
                    state(stage='native_POP_running',completed=False,run_id=args.run_id,case=label,completed_cases=len(rows),pid=os.getpid())
                    changes=build(Z,s,wave,pol);s.SaveAs(str(work/'corrected_physical_model.zmx'))
                    geo,a=geometry(Z,s);save(work/'geometry.json',geo)
                    if not geo['passed']:raise RuntimeError('Corrected native geometric gate failed')
                    result=case(Z,s,app,work,wave,pol,grid)
                    result.update(wavelength_nm=wave,polarization=pol,grid=grid,changes=changes,
                                  model_sha256=sha(work/'corrected_physical_model.zmx'),geometry_pass=True,
                                  elapsed_batch_seconds=time.monotonic()-start)
                    save(work/'complete.json',result);rows.append({'case':label,'complete':str(work/'complete.json')})
                    print(json.dumps({'complete':label,'OAP_W':result['upstream']['power_W'],'RF_W':result['downstream']['power_W'],'seconds':time.monotonic()-start}),flush=True)
                if stop_reason=='budget':break
            if stop_reason=='budget':break
    except Exception:
        stop_reason='failed';save(folder/'failure.json',{'error':traceback.format_exc()});print(traceback.format_exc(),flush=True)
    finally:
        if app is not None:app.CloseApplication()
        wanted=len(args.waves)*len(args.pols)*len(args.grids)
        summary={'stage':stop_reason,'elapsed_seconds':time.monotonic()-start,'rows':rows,'completed_cases':len(rows),
                 'requested_cases':wanted,'all_native_cases_complete':len(rows)==wanted,
                 'scientific_qualification':'Pending complete array/phase/power/sampling readback; not implied by process exit'}
        save(folder/'run_summary.json',summary)
        state(stage='native_cases_complete' if len(rows)==wanted else stop_reason,completed=False,
              run_id=args.run_id,summary=str(folder/'run_summary.json'),completed_cases=len(rows),requested_cases=wanted,
              next_step='Read back every native complex field, exact powers, sampling pairs and native corrected layout')
    return 0 if stop_reason!='failed' else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);p.add_argument('--waves',type=float,nargs='+',default=[200,400,600])
    p.add_argument('--pols',nargs='+',default=['x','y']);p.add_argument('--grids',type=int,nargs='+',default=[1024,2048]);p.add_argument('--budget',type=float,default=2400)
    raise SystemExit(main(p.parse_args()))
