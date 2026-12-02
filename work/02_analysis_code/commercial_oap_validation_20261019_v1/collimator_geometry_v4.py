"""Reciprocal source-to-collimator system derived from official conic parameters.

Only nominal geometry is certified here. Catalog coating is NOT supplied in ZMX.
Generated system is explicitly a derived model, never the untouched vendor file.
"""
from pathlib import Path
import argparse,json,sys,traceback
import numpy as np
from import_vendor import connect,sha


def build_system(Z,s,efl,clear_radius):
    s.New(False)
    for _ in range(3):s.LDE.InsertNewSurfaceAt(2)
    s.SystemData.Aperture.ApertureValue=25.4
    s.LDE.GetSurfaceAt(0).Thickness=efl
    s.LDE.GetSurfaceAt(1).Thickness=-efl
    s.LDE.GetSurfaceAt(1).SemiDiameter=100.
    for i in (2,4):
        row=s.LDE.GetSurfaceAt(i)
        row.ChangeType(row.GetSurfaceTypeSettings(Z.Editors.LDE.SurfaceType.CoordinateBreak))
    cb=s.LDE.GetSurfaceAt(2)
    cb.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=efl/2
    # Test whether the exactly grazing parent reference picks the wrong root.
    # This 1e-9 degree coordinate perturbation is explicit, not a hidden fit.
    cb.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par3).DoubleValue=89.999999999
    mirror=s.LDE.GetSurfaceAt(3)
    mirror.Radius=efl;mirror.Conic=-1.;mirror.Material='MIRROR';mirror.Thickness=efl/2+50.
    mirror.SemiDiameter=12.7
    setting=mirror.ApertureData.CreateApertureTypeSettings(Z.Editors.LDE.SurfaceApertureTypes.CircularAperture)
    setting._S_CircularAperture.MaximumRadius=clear_radius
    setting._S_CircularAperture.ApertureYDecenter=efl
    mirror.ApertureData.ChangeApertureTypeSettings(setting)
    s.LDE.GetSurfaceAt(4).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=efl
    s.LDE.GetSurfaceAt(5).SemiDiameter=100.
    s.SystemData.Wavelengths.GetWavelength(1).Wavelength=0.6
    s.UpdateStatus()


def trace_point(Z,s,efl,sx,sy,clear_radius):
    pupil=[]
    for u in np.linspace(-.9,.9,9):
        for v in np.linspace(-.9,.9,9):
            if u*u+v*v<=.9**2+1e-15:pupil.append([u*clear_radius,v*clear_radius])
    pupil=np.asarray(pupil);xp=pupil[:,0];yp=efl+pupil[:,1]
    sag=(xp*xp+yp*yp)/(2*efl)
    mirror_global=np.stack([xp,efl/2-sag,yp],axis=1)
    source=np.array([sx,sy,0.]);directions=mirror_global-source
    directions/=np.linalg.norm(directions,axis=1)[:,None]
    tool=s.Tools.OpenBatchRayTrace()
    try:
        d=tool.CreateDirectUnpol(len(pupil),Z.Tools.RayTrace.RaysType.Real,0,5)
        for direction in directions:d.AddRay(1,*[float(v) for v in source],*[float(v) for v in direction])
        tool.RunAndWaitForCompletion();d.StartReadingResults();rows=[]
        for _ in pupil:
            values=d.ReadNextResult(0,0,0,*([0.]*10))
            rows.append([float(v) for v in values])
    finally:tool.Close()
    rays=np.asarray(rows);valid=(rays[:,0]==1)&(rays[:,2]==0)&(rays[:,3]==0)
    lm=rays[valid,7:10]
    angles=np.arctan2(lm[:,:2],lm[:,2,None])
    return dict(pupil_mm=pupil,initial_source_mm=source,initial_directions=directions,raw_rays=rays,valid=valid,
                valid_count=int(valid.sum()),ray_count=len(pupil),mean_angle_rad_xy=np.mean(angles,axis=0).tolist() if len(lm) else [],
                direction_rms_rad_xy=np.std(angles,axis=0).tolist() if len(lm) else [])


def main(models,output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False)
    manifest=json.loads((models/'model_manifest.json').read_text(encoding='utf-8'))
    report=dict(source_hashes={Path(__file__).name:sha(__file__)},products=[],full_path_qualified=False,
                assumptions=['Derived reciprocal nominal conic, ideal MIRROR only','90 percent catalog clear diameter','No existing project ZMX used','CB angle explicitly 89.999999999 deg; diagnostic root guard, not exact vendor geometry'])
    app=None
    def save():(output/'geometry_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    try:
        Z,c,app=connect();s=app.PrimarySystem
        for prod in manifest['products']:
            if 'DUV' not in prod['name']:continue
            src=Path(next(a['local'] for a in prod['downloads'] if a['label']=='Zemax:zmx'))
            text=src.read_text(encoding='utf-16')
            import re
            curvature=float(re.findall(r'^  CURV ([^ ]+)',text,re.M)[3])
            efl=abs(1/curvature)
            if 'CONI -1' not in text or not (abs(efl-203.2)<1e-6 or abs(efl-101.6)<1e-6):raise ValueError('Unexpected vendor conic')
            folder=output/prod['name'];folder.mkdir();build_system(Z,s,efl,12.7*.9)
            s.SaveAs(str(folder/'derived_collimator_not_coating_qualified.zmx'))
            row=dict(name=prod['name'],vendor_sha256=sha(src),efl_mm=efl,status=str(s.GetCurrentStatus()),cases=[])
            report['products'].append(row);save()
            for name,sx,sy in [('center',0.,0.),('halfFWHM_x',.05,0.),('halfFWHM_y',0.,.09)]:
                item=trace_point(Z,s,efl,sx,sy,12.7*.9)
                np.savez_compressed(folder/(name+'.npz'),**{k:v for k,v in item.items() if isinstance(v,np.ndarray)})
                summary=dict(name=name,source_mm_xy=[sx,sy],**{k:v for k,v in item.items() if not isinstance(v,np.ndarray)})
                row['cases'].append(summary);save();print(prod['name'],name,json.dumps(summary),flush=True)
            center=row['cases'][0]
            row['center_collimation_pass']=bool(center['valid_count']==center['ray_count'] and max(center['direction_rms_rad_xy'])<1e-10 and max(abs(a) for a in center['mean_angle_rad_xy'])<1e-10)
            save()
        report['executed']=True
    except Exception:report['executed']=False;report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication();report['own_application_closed']=True
        save()
    return 0 if report.get('executed') and all(p.get('center_collimation_pass',False) for p in report['products']) else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--models',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();sys.exit(main(a.models,a.output))
