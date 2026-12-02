"""Actual native POP pairs at every spectral response node and holdout.

Final all-forward model v5 only. Same normalized central Gaussian, physical
D1 stop, 1024 grid and 3.2mm window as previous spectrum workflow. Anchors may
reuse only byte-verified EXACT same final-model native cases, never old Gram.
"""
import argparse,ast,importlib.util,json,shutil,struct,sys,time,traceback,os
import numpy as np
from scipy.interpolate import RectBivariateSpline
from common import *
OLD=ROOT/'work/02_analysis_code/commercial_optical_train_fullband_20261020_v1'
READER=ROOT/'work/02_analysis_code/zemax_pop_validation_20261019_v1/zbf_reader.py'
sys.path.insert(0,str(READER.parent))
from zbf_reader import read_zbf
from connect_probe import connect
ns={'np':np,'Path':Path,'struct':struct,'RectBivariateSpline':RectBivariateSpline,'read_zbf':read_zbf}
node=next(n for n in ast.parse((OLD/'zbf_stop.py').read_text(encoding='utf-8-sig')).body if isinstance(n,ast.FunctionDef) and n.name=='resample_stop')
exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(OLD/'zbf_stop.py'),'exec'),ns)

def frame(s,i):
    row=s.LDE.GetGlobalMatrix(i,*([0.]*12));assert row[0]
    a=np.array(row[1:],float);return a[:9].reshape(3,3),a[9:]
def trace(Z,s,surface):
    tool=s.Tools.OpenBatchRayTrace()
    try:
        data=tool.CreateNormUnpol(1,Z.Tools.RayTrace.RaysType.Real,surface)
        mode=__import__('System').Enum.Parse(Z.Tools.RayTrace.OPDMode,'None')
        data.AddRay(1,0.,0.,0.,0.,mode);tool.RunAndWaitForCompletion();data.StartReadingResults()
        r=np.array(data.ReadNextResult(0,0,0,*([0.]*11)),float)
        assert r[0]==1 and np.all(r[2:4]==0) and np.isfinite(r).all()
        return r
    finally:tool.Close()

def export(Z,s,app,folder,stage,wave,pol,source=None):
    prefix='oc21_'+__import__('hashlib').sha256((str(folder)+stage).encode()).hexdigest()[:16]
    beamdir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES';native=beamdir/(prefix+'.ZBF');assert not native.exists()
    a=s.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
    try:
        p=Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(a.GetSettings())
        p.StartSurface.SetSurfaceNumber(1 if source is None else 6);p.EndSurface.SetSurfaceNumber(5 if source is None else 15)
        p.Wavelength.SetWavelengthNumber(1);p.Field.SetFieldNumber(1);p.UsePolarization=True;p.SeparateXY=False
        p.SurfaceToBeam=-183.2 if source is None else 0.
        p.XSampling=Z.Analysis.SampleSizes.S_1024x1024;p.YSampling=p.XSampling
        p.XWidth=.6 if source is None else 3.2;p.YWidth=p.XWidth
        if source is None:
            p.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.GaussianWaist
            waist=wave/1e6*203.2/(np.pi*8.)
            for i,v in enumerate((waist,waist,0.,0.,0.,0.,0.,0.)):p.SetParameterValue(i,v)
            power=1.
        else:
            p.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.File;p.BeamTypeFilename=source.name
            power=read_zbf(source)['raw_power_sum']
        p.UseTotalPower=True;p.TotalPower=power;p.OutputBeamFile=prefix+'.ZBF';p.SaveOutputBeam=True;p.SaveBeamAtAllSurfaces=False
        p.SaveTo(str(folder/(stage+'_settings.cfg')));a.ApplyAndWaitForCompletion();r=a.GetResults()
        messages=[str(r.GetMessageAt(i).Text) for i in range(r.NumberOfMessages)]
        if messages:raise RuntimeError(str(messages))
        target=folder/(stage+'.zbf');shutil.copy2(native,target);f=read_zbf(target)
        assert 0<f['raw_power_sum']<=power*(1+1e-9)
        return {'path':str(target),'sha256':sha(target),'power_W':f['raw_power_sum'],'input_W':power,'index':f['index'],'messages':messages}
    finally:a.Close()

def main(args):
    out=OUT/args.run_id;out.mkdir(exist_ok=False);app=None;start=time.monotonic()
    plan=json.loads((HERE/'initial_plan.json').read_text(encoding='utf-8'));cfg=json.loads((HERE/'config.json').read_text(encoding='utf-8'))
    knots=np.unique(np.r_[np.arange(*plan['support_nm'],plan['response_step_nm']),plan['support_nm'][1],plan['anchors_nm'],cfg['native_holdout_nm']])
    waves=[400.,200.,600.]+[float(w) for w in knots if w not in (200.,400.,600.)]
    if args.limit:waves=waves[:args.limit]
    ledger={'time':now(),'pid':os.getpid(),'cases':[],'waves_nm':waves,'exports_pass':False,'configuration':cfg,
            'model_sha256':sha(MODEL),'local_source_hashes':{n:sha(HERE/n) for n in ('common.py','native_series.py','config.json','initial_plan.json')},
            'reader_sha256':sha(READER),'stop_source_sha256':sha(OLD/'zbf_stop.py'),'sampling_qualified_original':False}
    try:
        assert sha(MODEL)==MODEL_SHA;Z,c,app=connect();assert app.IsValidLicenseForAPI;s=app.PrimarySystem
        beamdir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES'
        for wave in waves:
            for pol in ('x','y'):
                if time.monotonic()-start>args.budget:raise TimeoutError('Native block budget reached; exact completed cases preserved')
                folder=out/f'{wave:.6f}nm_{pol}';folder.mkdir()
                s.LoadFile(str(MODEL),False);s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave/1000.
                s.SystemData.Polarization.Unpolarized=False;s.SystemData.Polarization.Jx=float(pol=='x');s.SystemData.Polarization.Jy=float(pol=='y')
                s.UpdateStatus();assert not str(s.GetCurrentStatus());s.SaveAs(str(folder/'corrected.zmx'))
                chief=trace(Z,s,15);mirror=trace(Z,s,3);planes={}
                for i in (1,3,5,8,10,13,15):
                    R,o=frame(s,i);planes[str(i)]={'R':R.tolist(),'origin_mm':o.tolist()}
                planes['3']['normal']=(np.array(planes['3']['R'])@mirror[10:13]).tolist()
                cached=ROOT/'work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/fields_06'/f'w{wave:g}_{pol}_n1024'/'complete.json'
                if wave in (200.,400.,600.) and cached.exists():
                    old=json.loads(cached.read_text(encoding='utf-8'))
                    assert old['geometry_pass'] and old['grid']==1024
                    for key in ('upstream','downstream'):assert sha(old[key]['path'])==old[key]['sha256']
                    up=old['upstream'];down=old['downstream'];loss=old['stop'];reused=str(cached)
                else:
                    up=export(Z,s,app,folder,'oap',wave,pol)
                    stopped=folder/'stop_input.zbf';loss=ns['resample_stop'](up['path'],stopped,1024,3.2)
                    nativein=beamdir/('oc21_'+__import__('hashlib').sha256(str(folder).encode()).hexdigest()[:16]+'_input.ZBF')
                    assert not nativein.exists();shutil.copy2(stopped,nativein)
                    a=s.LDE.GetSurfaceAt(6).ApertureData;setting=a.CreateApertureTypeSettings(Z.Editors.LDE.SurfaceApertureTypes.CircularAperture)
                    setting._S_CircularAperture.MinimumRadius=0.;setting._S_CircularAperture.MaximumRadius=100.
                    a.ChangeApertureTypeSettings(setting);s.LDE.GetSurfaceAt(6).SemiDiameter=100.;s.UpdateStatus()
                    s.SaveAs(str(folder/'computational_reentry.zmx'));down=export(Z,s,app,folder,'rf',wave,pol,nativein);reused=None
                row={'wavelength_nm':wave,'polarization':pol,'upstream':up,'stop':loss,'downstream':{'final':down,'beam_center_local_mm':chief[4:7].tolist()},
                     'chief':chief.tolist(),'planes':planes,'medium_index':down['index'],'reused_exact_final_model_native_case':reused,
                     'source_to_reference_mm':183.2,'physical_stop_diameter_mm':1.,'model_sha256':sha(MODEL)}
                save(folder/'case.json',row);ledger['cases'].append(row);state(out/'series.json',ledger)
                print(json.dumps({'w':wave,'pol':pol,'done':len(ledger['cases']),'total':2*len(waves),'elapsed':time.monotonic()-start,'reused':reused is not None}),flush=True)
        ledger['exports_pass']=True
    except Exception:ledger['error']=traceback.format_exc();print(ledger['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        ledger['seconds']=time.monotonic()-start;state(out/'series.json',ledger)
    return 0 if ledger['exports_pass'] else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);p.add_argument('--limit',type=int);p.add_argument('--budget',type=float,default=3000.)
    raise SystemExit(main(p.parse_args()))
