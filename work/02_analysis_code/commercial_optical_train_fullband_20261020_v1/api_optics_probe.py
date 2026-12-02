"""Inspect actual material/POP surface controls in an owned standalone instance."""
from pathlib import Path
import argparse,json,sys,traceback
import numpy as np
from api_geometry_probe import ROOT,ANALYSIS,connect,sha,build


def main(output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False);app=None;report={'source_sha256':sha(__file__)}
    try:
        Z,connection,app=connect();s=app.PrimarySystem;build(Z,s,203.2)
        s.LDE.GetSurfaceAt(3).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par3).DoubleValue=-45.
        s.LDE.InsertNewSurfaceAt(4);row=s.LDE.GetSurfaceAt(4);row.Thickness=3.;row.Material='F_SILICA'
        s.UpdateStatus();report['material']=str(row.Material);report['status']=str(s.GetCurrentStatus())
        report['row_optics_members']=[v for v in dir(row) if 'Optic' in v or 'Phys' in v or 'Index' in v]
        report['available_catalogs']=[str(v) for v in s.SystemData.MaterialCatalogs.GetAvailableCatalogs()]
        report['used_catalogs']=[str(v) for v in s.SystemData.MaterialCatalogs.GetCatalogsInUse()]
        for name in report['row_optics_members']:
            try:
                obj=getattr(row,name)
                report[name]={'type':str(obj.GetType()),'properties':[v for v in dir(obj) if not v.startswith('__')]}
            except Exception as ex:report[name]=str(ex)
        analysis=s.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
        try:
            settings=Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(analysis.GetSettings())
            report['settings_members']=[v for v in dir(settings) if not v.startswith('__')]
            report['gaussian_parameter_names']=[str(settings.GetParameterName(i)) for i in range(settings.NumberOfParameters)]
        finally:analysis.Close()
        report['field_members']=[v for v in dir(s.SystemData.Fields) if not v.startswith('__')]
        report['finished']=True
    except Exception:report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        (output/'probe.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report),flush=True)
    return 0 if report.get('finished') else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);sys.exit(main(p.parse_args().output))
