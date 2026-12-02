"""Create and close only our own standalone OpticStudio API instance."""
from pathlib import Path
import argparse,datetime,hashlib,json,sys,traceback

INSTALL=Path('D:/Program Files/Ansys Zemax OpticStudio 2024 R1.00')

def connect():
    from pythonnet import load
    load('netfx')
    import clr
    clr.AddReference(str(INSTALL/'ZOSAPI_NetHelper.dll'))
    import ZOSAPI_NetHelper
    if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)):raise RuntimeError('Zemax initializer failed')
    clr.AddReference(str(INSTALL/'ZOSAPI_Interfaces.dll'))
    clr.AddReference(str(INSTALL/'ZOSAPI.dll'))
    import ZOSAPI
    connection=ZOSAPI.ZOSAPI_Connection()
    app=connection.CreateNewApplication()
    if app is None:raise RuntimeError('No standalone application returned')
    return ZOSAPI,connection,app

def main(output):
    output.mkdir(parents=True,exist_ok=False)
    report=dict(python=sys.version,executable=sys.executable,installation=str(INSTALL),source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),time=datetime.datetime.now().astimezone().isoformat())
    app=None
    try:
        Z,connection,app=connect()
        report['api_license_valid']=bool(app.IsValidLicenseForAPI)
        report['license_status']=str(app.LicenseStatus)
        if not report['api_license_valid']:raise RuntimeError('License is not valid for API')
        system=app.PrimarySystem
        system.New(False)
        report['system_type']=str(system.Mode)
        report['samples_dir']=str(app.SamplesDir)
        analysis=system.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
        settings=Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(analysis.GetSettings())
        import clr
        report['pop_properties']=[str(p.Name) for p in clr.GetClrType(Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation).GetProperties()]
        report['settings_type']=str(settings.GetType().FullName)
        report['polarization_properties']=[str(p.Name) for p in system.SystemData.Polarization.GetType().GetProperties()]
        report['system_properties']=[str(p.Name) for p in system.GetType().GetProperties()]
        report['pop_beam_types']=[str(v) for v in __import__('System').Enum.GetNames(clr.GetClrType(Z.Analysis.PhysicalOptics.POPBeamTypes))]
        analysis.Close()
        report['passed']=True
    except Exception:
        report['passed']=False;report['traceback']=traceback.format_exc()
    finally:
        if app is not None:
            try:app.CloseApplication();report['own_application_closed']=True
            except Exception:report['close_error']=traceback.format_exc()
        (output/'connection_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
        print(json.dumps(report,ensure_ascii=True),flush=True)
    return 0 if report['passed'] else 1

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();sys.exit(main(args.output))
