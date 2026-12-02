"""Native 3D view of the physically gated corrected model; never redraw ray paths."""
import json,traceback
from common import OUT,SOURCE,sha,save
from model_v2 import connect,build,geometry
if __name__=='__main__':
    folder=OUT/'native_layout_01';folder.mkdir(exist_ok=False);app=None;report={'exports':[],'source_sha256':sha(SOURCE)}
    try:
        import System
        Z,c,app=connect();s=app.PrimarySystem
        report['changes']=build(Z,s);geo,a=geometry(Z,s);assert geo['passed']
        report['geometry']=geo
        # Display flags only; the scientific corrected model is saved first.
        s.SaveAs(str(folder/'corrected_scientific_model.zmx'))
        for i in (0,1,2,4,5,7,9,11,12,14,16):
            s.LDE.GetSurfaceAt(i).DrawData.DoNotDrawThisSurface=True
            s.LDE.GetSurfaceAt(i).DrawData.DoNotDrawEdgesFromThisSurface=True
        s.UpdateStatus();s.SaveAs(str(folder/'corrected_display_model.zmx'))
        for name,pupil in [('actual_pupil',1.),('coverage_view_only',22.86)]:
            s.SystemData.Aperture.ApertureValue=pupil;s.UpdateStatus()
            s.SaveAs(str(folder/(name+'.zmx')))
            for camera in ('YZ','Isometric'):
                t=s.Tools.Layouts.Open3DViewerExport()
                try:
                    path=folder/f'{name}_{camera}.png';t.SaveImageAsFile=True;t.OutputFileName=str(path)
                    t.OutputPixelWidth=1600;t.OutputPixelHeight=1100;t.StartSurface=0;t.EndSurface=5
                    t.NumberOfRays=17;t.Field=1;t.Wavelength=1;t.DeleteVignetted=False;t.FletchRays=True
                    t.HideXBars=True;t.DrawParaxialPupils=False
                    t.SetCameraViewpoint(System.Enum.Parse(Z.Tools.Layouts.CameraViewpointOptions,camera))
                    t.RunAndWaitForCompletion();assert t.Succeeded and path.exists(),str(t.ErrorMessage)
                    report['exports'].append({'path':str(path),'sha256':sha(path),'pupil_mm':pupil,'observation_only':pupil!=1.})
                finally:t.Close()
        report['passed']=True
    except Exception:
        report['passed']=False;report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        assert sha(SOURCE)==report['source_sha256'];save(folder/'layout_report.json',report)
    raise SystemExit(0 if report['passed'] else 1)
