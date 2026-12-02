"""Native 3D side/isometric exports. Original geometry retained; optional pupil-coverage view explicit."""
from pathlib import Path
import datetime,json,sys,traceback
import numpy as np
from export_native import ROOT,OUT,SOURCE,sha,connect

def optical_signature(s):
    rows=[]
    for i in range(s.LDE.NumberOfSurfaces):
        r=s.LDE.GetSurfaceAt(i)
        a=s.LDE.GetGlobalMatrix(i,*([0.]*12))
        rows.append({'i':i,'type':str(r.TypeName),'radius':float(r.Radius),'conic':float(r.Conic),
                     'thickness':float(r.Thickness),'material':str(r.Material),'stop':bool(r.IsStop),
                     'semi_diameter':float(r.SemiDiameter),'matrix':[float(x) for x in a[1:]]})
    return rows

def norm_trace(Z,s):
    points=[(0.,0.)]+[(r*np.cos(t),r*np.sin(t)) for r in (.4,.8,.95) for t in np.arange(16)*2*np.pi/16]
    tool=s.Tools.OpenBatchRayTrace()
    try:
        d=tool.CreateNormUnpol(len(points),Z.Tools.RayTrace.RaysType.Real,5)
        mode=__import__('System').Enum.Parse(Z.Tools.RayTrace.OPDMode,'None')
        for px,py in points:d.AddRay(1,0.,0.,float(px),float(py),mode)
        tool.RunAndWaitForCompletion();d.StartReadingResults()
        rays=np.array([[float(v) for v in d.ReadNextResult(0,0,0,*([0.]*11))] for _ in points])
    finally:tool.Close()
    valid=(rays[:,0]==1)&(rays[:,2]==0)&(rays[:,3]==0)
    return rays,{'total':len(points),'valid':int(valid.sum()),'direction_std_local':rays[valid,7:10].std(axis=0).tolist() if valid.any() else None}

def main():
    folder=OUT/'native_export_02';folder.mkdir(exist_ok=False);app=None
    report={'source':str(SOURCE),'source_sha256':sha(SOURCE),'code_sha256':sha(__file__),'exports':[],
            'renderer':'Native OpticStudio Tools.Layouts.Open3DViewerExport; no mesh reconstruction or ray fitting',
            'scope':'On-axis effective EQ99X sub-source; finite incoherent source ensemble is not represented by one sequential layout'}
    try:
        Z,c,app=connect();assert app.IsValidLicenseForAPI
        s=app.PrimarySystem;s.LoadFile(str(SOURCE),False);signature=optical_signature(s)
        original_pupil=float(s.SystemData.Aperture.ApertureValue);report['original_entrance_pupil_mm']=original_pupil
        # Suppress only reference/dummy outlines. Do not touch aperture/curvature/positions/materials.
        for i in (0,1,2,4,5,7,9,11,12,14,16):
            s.LDE.GetSurfaceAt(i).DrawData.DoNotDrawThisSurface=True
            s.LDE.GetSurfaceAt(i).DrawData.DoNotDrawEdgesFromThisSurface=True
        s.UpdateStatus();assert optical_signature(s)==signature
        original=folder/'actual_model_display_only.zmx';s.SaveAs(str(original))
        import System
        for coverage,pupil in [('actual_pupil',original_pupil),('oap_coverage',22.86)]:
            s.SystemData.Aperture.ApertureValue=pupil;s.UpdateStatus()
            assert optical_signature(s)==signature
            model=folder/(coverage+'.zmx');s.SaveAs(str(model))
            rays,trace=norm_trace(Z,s);np.savez_compressed(folder/(coverage+'_native_rays.npz'),rays=rays)
            report[coverage]={'model':str(model),'model_sha256':sha(model),'pupil_mm':pupil,'trace':trace,
                             'display_only_pupil_expansion':coverage!='actual_pupil'}
            for camera in ('YZ','Isometric'):
                tool=s.Tools.Layouts.Open3DViewerExport()
                try:
                    path=folder/(coverage+'_'+camera+'.png');tool.SaveImageAsFile=True;tool.OutputFileName=str(path)
                    tool.OutputPixelWidth=1800;tool.OutputPixelHeight=1200;tool.StartSurface=0;tool.EndSurface=5
                    tool.NumberOfRays=21;tool.Wavelength=1;tool.Field=1;tool.DeleteVignetted=False
                    tool.FletchRays=True;tool.HideXBars=True;tool.DrawParaxialPupils=False
                    tool.SurfaceLineThickness=Z.Tools.Layouts.LineThicknessOptions.Thick
                    tool.RaysLineThickness=Z.Tools.Layouts.LineThicknessOptions.Standard
                    tool.SetCameraViewpoint(System.Enum.Parse(Z.Tools.Layouts.CameraViewpointOptions,camera))
                    ok=tool.RunAndWaitForCompletion()
                    row={'name':path.name,'return':bool(ok),'succeeded':bool(tool.Succeeded),'error':str(tool.ErrorMessage),
                         'path':str(path),'camera':camera,'pupil_mm':pupil,'exists':path.exists()}
                    if path.exists():row['sha256']=sha(path)
                    report['exports'].append(row);print(json.dumps(row,ensure_ascii=True),flush=True)
                finally:tool.Close()
        s.SystemData.Aperture.ApertureValue=original_pupil;s.UpdateStatus()
        assert optical_signature(s)==signature and sha(SOURCE)==report['source_sha256']
        report['optical_surfaces_unchanged']=True;report['original_unchanged']=True
        report['passed']=all(r['succeeded'] and r['exists'] for r in report['exports'])
    except Exception:
        report['passed']=False;report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        (folder/'native_layout_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    return 0 if report.get('passed') else 1
if __name__=='__main__':raise SystemExit(main())
