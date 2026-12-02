"""v3: Chinese parameter labels and measured configured BEAMFILES location."""
from pathlib import Path
import argparse, datetime, hashlib, json, shutil, sys, time, traceback
import numpy as np
from connect_probe import connect
from zbf_reader import read_zbf


def messages(obj):
    if obj is None:
        return []
    found = []
    try:
        count = int(obj.NumberOfMessages)
        for i in range(count):
            msg = obj.GetMessageAt(i)
            row = {'string': str(msg)}
            for name in ('Text', 'Message', 'ErrorCode', 'Code'):
                try:
                    row[name] = str(getattr(msg, name))
                except Exception:
                    pass
            found.append(row)
    except Exception:
        found.append({'reflection': str(obj), 'properties': [str(p.Name) for p in obj.GetType().GetProperties()]})
    return found


def main(output):
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    app = None
    report = dict(scope='Gaussian interface control, not actual extended-source/OAP illumination',
                  cases=[], python=sys.version, executable=sys.executable,
                  time=datetime.datetime.now().astimezone().isoformat(),
                  source_hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob('*.py')},
                  version_changes=['Preserve v1/v2 failures; object at infinity retained as a regular control geometry, not an established original root cause',
                                   'Use discovered POP/BEAMFILES export folder; refuse prefix collisions',
                                   'Use GaussianWaist parameter indices with English/Chinese label checks'])
    def save():
        (output/'run_report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    try:
        print('CONNECTING_OWN_STANDALONE_INSTANCE', flush=True)
        Z, connection, app = connect()
        report['api_license_valid'] = bool(app.IsValidLicenseForAPI)
        report['license_status'] = str(app.LicenseStatus)
        report['version'] = str(app.OpticStudioVersion)
        if not report['api_license_valid']:
            raise RuntimeError('API license invalid')
        system = app.PrimarySystem
        system.New(False)
        system.SystemData.Aperture.ApertureValue = 4.0
        system.LDE.GetSurfaceAt(0).Thickness = float('inf')
        system.LDE.GetSurfaceAt(1).Thickness = 10.0
        for i in (1, 2):
            system.LDE.GetSurfaceAt(i).SemiDiameter = 2.0
        system.SystemData.Polarization.Unpolarized = False
        pop_folder = Path(str(app.SamplesDir)).parent/'POP'/'BEAMFILES'
        if not pop_folder.is_dir():
            raise RuntimeError('Measured BEAMFILES export folder is absent; verify local preferences')
        report['engine_pop_folder'] = str(pop_folder)
        report['control'] = dict(waist_mm_xy=[0.4, 0.5], propagation_mm=10.0, grid=512, window_mm_xy=[4., 4.])
        save()
        for wavelength_nm in (200., 400., 600.):
            system.SystemData.Wavelengths.GetWavelength(1).Wavelength = wavelength_nm/1000
            for polarization in ('x', 'y'):
                case_id = f'w{int(wavelength_nm)}_{polarization}'
                folder = output/case_id
                folder.mkdir()
                case = dict(id=case_id, wavelength_nm=wavelength_nm, polarization=polarization, files=[])
                report['cases'].append(case)
                pol = system.SystemData.Polarization
                pol.Jx = 1.0 if polarization == 'x' else 0.0
                pol.Jy = 1.0 if polarization == 'y' else 0.0
                pol.XPhase = 0.; pol.YPhase = 0.
                system.UpdateStatus()
                case['system_status'] = str(system.GetCurrentStatus())
                system.SaveAs(str(folder/'control.zmx'))
                analysis = system.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
                try:
                    settings = Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(analysis.GetSettings())
                    settings.Wavelength.SetWavelengthNumber(1)
                    settings.Field.SetFieldNumber(1)
                    settings.StartSurface.SetSurfaceNumber(1)
                    settings.EndSurface.SetSurfaceNumber(2)
                    settings.SurfaceToBeam = 0.
                    settings.UsePolarization = True
                    settings.SeparateXY = False
                    settings.BeamType = Z.Analysis.PhysicalOptics.POPBeamTypes.GaussianWaist
                    settings.XSampling = Z.Analysis.SampleSizes.S_512x512
                    settings.YSampling = Z.Analysis.SampleSizes.S_512x512
                    settings.XWidth = 4.; settings.YWidth = 4.
                    settings.UseTotalPower = True
                    settings.TotalPower = 1.0
                    case['beam_parameters'] = []
                    for index in range(int(settings.NumberOfParameters)):
                        name = str(settings.GetParameterName(index))
                        if index in (0, 1):
                            if not ('waist' in name.lower() or '束腰' in name):
                                raise RuntimeError('GaussianWaist parameter schema changed: '+name)
                            settings.SetParameterValue(index, (0.4, 0.5)[index])
                        elif index in (2, 3, 4, 5, 6, 7):
                            settings.SetParameterValue(index, 0.)
                        case['beam_parameters'].append(dict(index=index, name=name, value=float(settings.GetParameterValue(index))))
                    prefix = 'codex_'+output.name+'_'+case_id
                    if list(pop_folder.glob(prefix+'*')):
                        raise RuntimeError('Refuse overwriting existing beam exports')
                    settings.OutputBeamFile = prefix+'.ZBF'
                    settings.SaveOutputBeam = True
                    settings.SaveBeamAtAllSurfaces = True
                    settings.DataType = Z.Analysis.PhysicalOptics.POPDataTypes.Irradiance
                    case['settings'] = {name: str(getattr(settings, name)) for name in
                        ('XWidth','YWidth','XSampling','YSampling','UseTotalPower','TotalPower','UsePeakIrradiance','SaveOutputBeam','OutputBeamFile','SaveBeamAtAllSurfaces')}
                    case['verify_messages'] = messages(settings.Verify())
                    case['settings_file_saved'] = bool(settings.SaveTo(str(folder/'pop_settings.cfg')))
                    save()
                    print('RUN_POP '+case_id+' '+json.dumps(case['beam_parameters']), flush=True)
                    started = time.monotonic()
                    analysis.ApplyAndWaitForCompletion()
                    results = analysis.GetResults()
                    case['seconds'] = time.monotonic()-started
                    case['result_messages'] = messages(results)
                    case['data_grids'] = int(results.NumberOfDataGrids)
                    case['text_export_return'] = bool(results.GetTextFile(str(folder/'pop_report.txt')))
                    files = sorted(p for p in pop_folder.glob(prefix+'*') if p.suffix.lower() == '.zbf')
                    case['matching_output_files'] = [str(p) for p in files]
                    save()
                    if not files:
                        raise RuntimeError('POP returned without any ZBF; inspect persisted messages')
                    for source in files:
                        target = folder/source.name
                        shutil.copy2(source, target)
                        item = dict(source=str(source), local=str(target), sha256=hashlib.sha256(target.read_bytes()).hexdigest())
                        case['files'].append(item)
                        save()
                        field = read_zbf(target)
                        np.savez_compressed(folder/(source.stem+'.npz'), **{k:v for k,v in field.items() if isinstance(v,(np.ndarray,float,int,bool))})
                        item.update(shape=list(field['Ex'].shape), raw_power_sum=field['raw_power_sum'], wavelength_vacuum_m=field['wavelength_vacuum_m'])
                        save()
                    case['completed'] = True
                finally:
                    analysis.Close()
                save()
        report['exports_completed'] = True
    except Exception:
        report['exports_completed'] = False
        report['traceback'] = traceback.format_exc()
        print(report['traceback'], flush=True)
    finally:
        if app is not None:
            try:
                app.CloseApplication()
                report['own_application_closed'] = True
            except Exception:
                report['close_traceback'] = traceback.format_exc()
        save()
    print(json.dumps(dict(exports_completed=report['exports_completed'], cases=len(report['cases']), output=str(output))), flush=True)
    return 0 if report['exports_completed'] else 1


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    sys.exit(main(a.output))
