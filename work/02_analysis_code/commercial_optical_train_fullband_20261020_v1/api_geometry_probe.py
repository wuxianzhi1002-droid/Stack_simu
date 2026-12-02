"""Own-instance API/geometry probe before a nominal commercial train build.

No old source changes, no long POP/fullband run, no remote submission.
"""
from pathlib import Path
import argparse,json,sys,traceback
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
ANALYSIS=ROOT/'work/02_analysis_code'
sys.path.insert(0,str(ANALYSIS/'commercial_oap_validation_20261019_v1'))
from import_vendor import connect,sha
from collimator_freeform_v3 import build,trace


def main(output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False);app=None
    report={'source_sha256':sha(__file__),'geometries':[],'fullband_started':False}
    try:
        Z,c,app=connect();s=app.PrimarySystem
        for angle in (135.,-45.):
            build(Z,s,203.2)
            s.LDE.GetSurfaceAt(3).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par3).DoubleValue=angle
            s.UpdateStatus();data=trace(Z,s,203.2,(0.,0.))
            rays=data['raw_rays'];matrix=data['global_matrix_image'];M=matrix[:9].reshape(3,3)
            row={'angle':angle,'image_R':M.tolist(),'image_origin_mm':matrix[9:].tolist(),
                 'chief_local_direction':rays[len(rays)//2,7:10].tolist(),
                 'chief_global_direction':(M@rays[len(rays)//2,7:10]).tolist(),
                 'forward':data['forward_propagation_pass'],'valid':data['valid_count']}
            report['geometries'].append(row)
            s.SaveAs(str(output/f'orientation_{angle:g}.zmx'))
        aperture=s.LDE.GetSurfaceAt(2).ApertureData
        settings=aperture.CreateApertureTypeSettings(Z.Editors.LDE.SurfaceApertureTypes.EllipticalAperture)
        report['aperture_attributes']=[v for v in dir(settings) if 'Ellip' in v or 'Aperture' in v]
        ell=settings._S_EllipticalAperture
        report['ellipse_properties']=[str(p.Name) for p in ell.GetType().GetProperties()]
        report['ellipse_python_attributes']=[v for v in dir(ell) if not v.startswith('__')]
        catalog=s.SystemData.MaterialCatalogs
        report['material_catalog_members']=[v for v in dir(catalog) if not v.startswith('__')]
        row=s.LDE.GetSurfaceAt(1)
        row.Material='F_SILICA';s.UpdateStatus()
        report['F_SILICA_status']=str(s.GetCurrentStatus());report['F_SILICA_name']=str(row.Material)
        report['mfe_members']=[v for v in dir(s.MFE) if 'Operand' in v]
        report['finished']=True
    except Exception:report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        (output/'probe.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps(report),flush=True)
    return 0 if report.get('finished') else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);sys.exit(main(p.parse_args().output))
