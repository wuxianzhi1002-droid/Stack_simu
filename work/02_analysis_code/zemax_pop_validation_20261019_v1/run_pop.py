"""Six POP exports on an isolated free-space control, not an EQ-99X model."""
from pathlib import Path
import argparse,datetime,hashlib,json,shutil,sys,time,traceback
import numpy as np
from connect_probe import connect
from zbf_reader import read_zbf

def main(output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False)
    app=None
    report=dict(scope='API/ZBF interface control only; not actual extended-source/OAP simulation',cases=[],python=sys.version,executable=sys.executable,
        source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob('*.py')},
        gaussian_waist_mm_xy=[0.4,0.5],propagation_mm=10.0,grid=512,window_mm_xy=[4.0,4.0],time=datetime.datetime.now().astimezone().isoformat())
    def save():
        (output/'run_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    try:
        print('CONNECTING_OWN_STANDALONE_INSTANCE',flush=True)
        Z,connection,app=connect()
        report['api_license_valid']=bool(app.IsValidLicenseForAPI);report['license_status']=str(app.LicenseStatus)
        if not report['api_license_valid']:raise RuntimeError('API license invalid')
        system=app.PrimarySystem;system.New(False)
        # New isolated all-air model, no user design opened or modified.
        system.SystemData.Aperture.ApertureValue=4.0
        system.LDE.GetSurfaceAt(0).Thickness=0.0
        system.LDE.GetSurfaceAt(1).Thickness=10.0
        system.LDE.GetSurfaceAt(1).SemiDiameter=2.0
        system.LDE.GetSurfaceAt(2).SemiDiameter=2.0
        system.SystemData.Polarization.Unpolarized=False
        report['surface_count']=int(system.LDE.NumberOfSurfaces)
        pop_folder=Path(str(app.SamplesDir)).parent/'POP'
        report['engine_pop_folder']=str(pop_folder)
        for wavelength_nm in (200.,400.,600.):
            system.SystemData.Wavelengths.GetWavelength(1).Wavelength=wavelength_nm/1000
            for polarization in ('x','y'):
                case_id=f'w{int(wavelength_nm)}_{polarization}'
                folder=output/case_id;folder.mkdir()
                pol=system.SystemData.Polarization
                pol.Jx=1.0 if polarization=='x' else 0.0;pol.Jy=1.0 if polarization=='y' else 0.0
                pol.XPhase=0.;pol.YPhase=0.
                system.SaveAs(str(folder/'control.zmx'))
                analysis=system.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
                settings=Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(analysis.GetSettings())
                settings.Wavelength.SetWavelengthNumber(1);settings.Field.SetFieldNumber(1)
                settings.StartSurface.SetSurfaceNumber(1);settings.EndSurface.SetSurfaceNumber(2)
                settings.SurfaceToBeam=0.;settings.UsePolarization=True;settings.SeparateXY=False
                settings.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.GaussianWaist
                settings.XSampling=Z.Analysis.SampleSizes.S_512x512;settings.YSampling=Z.Analysis.SampleSizes.S_512x512
                settings.XWidth=4.;settings.YWidth=4.
                settings.UseTotalPower=True;settings.TotalPower=1.0;settings.UsePeakIrradiance=False
                parameters=[]
                for index in range(8):
                    try:name=str(settings.GetParameterName(index))
                    except Exception:continue
                    if not name:continue
                    if 'waist' in name.lower():settings.SetParameterValue(index,0.4 if 'x' in name.lower() else 0.5)
                    elif any(k in name.lower() for k in ('decenter','tilt')):settings.SetParameterValue(index,0.)
                    parameters.append(dict(index=index,name=name,value=float(settings.GetParameterValue(index))))
                prefix='codex_'+output.name+'_'+case_id
                if list(pop_folder.glob(prefix+'*.ZBF')) or list(pop_folder.glob(prefix+'*.zbf')):raise RuntimeError('Refuse overwriting beam exports')
                settings.SaveOutputBeam=True;settings.OutputBeamFile=prefix;settings.SaveBeamAtAllSurfaces=True
                settings.DataType=Z.Analysis.PhysicalOptics.POPDataTypes.Irradiance
                print('RUN_POP '+case_id+' '+json.dumps(parameters),flush=True)
                started=time.monotonic();analysis.ApplyAndWaitForCompletion()
                results=analysis.GetResults();results.GetTextFile(str(folder/'pop_report.txt'))
                files=sorted(set(pop_folder.glob(prefix+'*.ZBF'))|set(pop_folder.glob(prefix+'*.zbf')))
                if not files:raise RuntimeError('POP returned but no ZBF output found')
                copied=[]
                for source in files:
                    target=folder/source.name;shutil.copy2(source,target)
                    field=read_zbf(target)
                    np.savez_compressed(folder/(source.stem+'.npz'),**{k:v for k,v in field.items() if isinstance(v,(np.ndarray,float,int,bool))})
                    copied.append(dict(source=str(source),local=str(target),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                        shape=list(field['Ex'].shape),raw_power_sum=field['raw_power_sum'],wavelength_vacuum_m=field['wavelength_vacuum_m']))
                case=dict(id=case_id,wavelength_nm=wavelength_nm,polarization=polarization,beam_parameters=parameters,files=copied,seconds=time.monotonic()-started)
                report['cases'].append(case);save();analysis.Close()
        report['exports_completed']=True
    except Exception:
        report['exports_completed']=False;report['traceback']=traceback.format_exc();print(report['traceback'],flush=True)
    finally:
        if app is not None:
            try:app.CloseApplication();report['own_application_closed']=True
            except Exception:report['close_traceback']=traceback.format_exc()
        save()
    print(json.dumps(dict(exports_completed=report['exports_completed'],cases=len(report['cases']),output=str(output))),flush=True)
    return 0 if report['exports_completed'] else 1

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();sys.exit(main(a.output))
