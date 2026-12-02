"""Exact nominal off-axis-conic re-expression at its tangent vertex.

The parent R/conic/offset are not fitted. This avoids a grazing parent-vertex
reference plane in the failed sequential reversals; compare known physical rays.
"""
from pathlib import Path
import argparse,json,sys,traceback
import numpy as np
from import_vendor import connect,sha


def build(Z,s,efl):
    s.New(False)
    for _ in range(2):s.LDE.InsertNewSurfaceAt(2)
    s.SystemData.Aperture.ApertureValue=1.
    s.LDE.GetSurfaceAt(0).Thickness=efl
    first=s.LDE.GetSurfaceAt(1)
    first.ChangeType(first.GetSurfaceTypeSettings(Z.Editors.LDE.SurfaceType.CoordinateBreak))
    first.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par3).DoubleValue=-45.
    mirror=s.LDE.GetSurfaceAt(2)
    mirror.ChangeType(mirror.GetSurfaceTypeSettings(Z.Editors.LDE.SurfaceType.OffAxisConicFreeform))
    mirror.Radius=-efl;mirror.Conic=-1.;mirror.Material='MIRROR'
    mirror.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par13).DoubleValue=-efl
    mirror.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par14).IntegerValue=0
    mirror.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par15).DoubleValue=1.
    # Place the observation plane downstream of the reflected direction,
    # verified with global segment dot products (v2 upstream failure retained).
    mirror.Thickness=50./np.sqrt(2);mirror.SemiDiameter=100.
    last=s.LDE.GetSurfaceAt(3)
    last.ChangeType(last.GetSurfaceTypeSettings(Z.Editors.LDE.SurfaceType.CoordinateBreak))
    last.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=50./np.sqrt(2)
    last.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par3).DoubleValue=135.
    s.LDE.GetSurfaceAt(4).SemiDiameter=100.
    s.SystemData.Wavelengths.GetWavelength(1).Wavelength=.6
    s.UpdateStatus()


def trace(Z,s,efl,source_mm_xy):
    points=np.array([[u*11.43,v*11.43] for u in np.linspace(-.9,.9,9) for v in np.linspace(-.9,.9,9) if u*u+v*v<=.81+1e-15])
    xp=points[:,0];yp=efl+points[:,1];sag=(xp*xp+yp*yp)/(2*efl)
    target=np.stack([xp,efl/2-sag,yp],axis=1)
    source=np.array([*source_mm_xy,0.]);directions=target-source
    directions/=np.linalg.norm(directions,axis=1)[:,None]
    traced={}
    matrices={}
    for surface in (2,4):
        tool=s.Tools.OpenBatchRayTrace()
        try:
            d=tool.CreateDirectUnpol(len(directions),Z.Tools.RayTrace.RaysType.Real,0,surface)
            for ray in directions:d.AddRay(1,*[float(v) for v in source],*[float(v) for v in ray])
            tool.RunAndWaitForCompletion();d.StartReadingResults()
            traced[surface]=np.array([[float(v) for v in d.ReadNextResult(0,0,0,*([0.]*10))] for _ in directions])
        finally:tool.Close()
        matrix=s.LDE.GetGlobalMatrix(surface,*([0.]*12))
        if not matrix[0]:raise RuntimeError('Global matrix unavailable')
        matrices[surface]=np.array([float(v) for v in matrix[1:]])
    rays=traced[4]
    valid=(rays[:,0]==1)&(rays[:,2]==0)&(rays[:,3]==0)
    # Image normal is -travel direction here. Use an explicit right-handed
    # travel frame (local +x, -y, -z), not wrapped angles about local +z.
    angles=np.arctan2(rays[valid,7:9]*np.array([1.,-1.]),-rays[valid,9,None])
    m2,m4=matrices[2],matrices[4]
    p2=traced[2][:,4:7]@m2[:9].reshape(3,3).T+m2[9:]
    p4=rays[:,4:7]@m4[:9].reshape(3,3).T+m4[9:]
    d2=traced[2][:,7:10]@m2[:9].reshape(3,3).T
    signed_lengths=np.sum((p4-p2)*d2,axis=1)
    return dict(raw_rays=rays,mirror_raw_rays=traced[2],global_matrix_mirror=m2,global_matrix_image=m4,
                signed_forward_lengths_mm=signed_lengths,pupil_mm=points,source_mm=source,initial_directions=directions,
                forward_propagation_pass=bool(np.all(signed_lengths>0.)),output_travel_frame='local +x,-y,-z',
                valid_count=int(valid.sum()),ray_count=len(rays),mean_angle_rad_xy=np.mean(angles,axis=0).tolist() if len(angles) else [],
                rms_angle_rad_xy=np.std(angles,axis=0).tolist() if len(angles) else [])


def main(output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False);app=None
    report={'cases':[],'script_sha256':sha(__file__),'full_path_qualified':False,'aperture_boundary_qualified':False,
            'scope':'Exact catalog parent conic geometry re-expression; interior 90-percent clear-aperture rays only; ideal coating'}
    try:
        Z,c,app=connect();s=app.PrimarySystem
        for efl in (203.2,101.6):
            folder=output/str(efl);folder.mkdir();build(Z,s,efl);s.SaveAs(str(folder/'derived_conic_control.zmx'))
            for sx,sy in ((0.,0.),(.05,0.),(0.,.09)):
                data=trace(Z,s,efl,(sx,sy));np.savez_compressed(folder/f'source_{sx}_{sy}.npz',**{k:v for k,v in data.items() if isinstance(v,np.ndarray)})
                row={'efl_mm':efl,'source_mm_xy':[sx,sy],**{k:v for k,v in data.items() if not isinstance(v,np.ndarray)}}
                report['cases'].append(row);print(json.dumps(row),flush=True)
                (output/'freeform_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        report['center_collimation_pass']=all(r['valid_count']==r['ray_count'] and r['forward_propagation_pass'] and max(r['rms_angle_rad_xy'])<1e-10 and max(abs(v) for v in r['mean_angle_rad_xy'])<1e-10 for r in report['cases'] if r['source_mm_xy']==[0.,0.])
    except Exception:report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        (output/'freeform_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return 0 if report.get('center_collimation_pass',False) else 1

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);sys.exit(main(p.parse_args().output))
