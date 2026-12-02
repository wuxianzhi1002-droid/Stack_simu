"""Export Zemax-native layouts from the actual saved POP input model, not a reconstructed mesh."""
from pathlib import Path
import argparse,datetime,hashlib,json,shutil,sys,traceback
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'work/02_analysis_code/zemax_pop_validation_20261019_v1'))
from connect_probe import connect
OUT=ROOT/'work/04_results_and_datasets/zemax_native_layout_20261021_v1'
SOURCE=ROOT/'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/native_initial_01/400.000000nm_x/nominal.zmx'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    folder=OUT/'native_export_01';folder.mkdir(exist_ok=False);app=None
    report={'time':datetime.datetime.now().astimezone().isoformat(),'source':str(SOURCE),'source_sha256':sha(SOURCE),
            'code_sha256':sha(__file__),'exports':[],'renderer':'OpticStudio 2024 R1 native ZOS-API Tools.Layouts; no external mesh or fitted surfaces'}
    try:
        Z,c,app=connect();assert app.IsValidLicenseForAPI
        s=app.PrimarySystem;s.LoadFile(str(SOURCE),False)
        report['status']=str(s.GetCurrentStatus());report['surface_count']=s.LDE.NumberOfSurfaces
        report['surfaces']=[{'index':i,'type':str(s.LDE.GetSurfaceAt(i).TypeName),'comment':str(s.LDE.GetSurfaceAt(i).Comment),
            'radius_mm':s.LDE.GetSurfaceAt(i).Radius,'thickness_mm':s.LDE.GetSurfaceAt(i).Thickness,'semi_diameter_mm':s.LDE.GetSurfaceAt(i).SemiDiameter}
            for i in range(s.LDE.NumberOfSurfaces)]
        report['draw_properties']=[str(p) for p in s.LDE.GetSurfaceAt(1).DrawData.GetType().GetProperties()]
        import clr,System
        report['enum_names']={name:list(System.Enum.GetNames(clr.GetClrType(getattr(Z.Tools.Layouts,name))))
             for name in ('CameraViewpointOptions','LineThicknessOptions','ColorRaysByOptions')}
        copy=folder/'actual_simulation_400nm.zmx';shutil.copy2(SOURCE,copy)
        for name,method,end in [('source_oap_3d','Open3DViewerExport',5),('source_oap_section','OpenCrossSectionExport',5),('full_train_3d','Open3DViewerExport',15)]:
            tool=getattr(s.Tools.Layouts,method)()
            try:
                path=folder/(name+'.png');tool.SaveImageAsFile=True;tool.OutputFileName=str(path)
                tool.OutputPixelWidth=1800;tool.OutputPixelHeight=1200;tool.StartSurface=0;tool.EndSurface=end
                tool.NumberOfRays=21;tool.Wavelength=1;tool.Field=1;tool.DeleteVignetted=False;tool.FletchRays=True
                if method=='Open3DViewerExport':
                    tool.HideXBars=True;tool.DrawParaxialPupils=False
                    names=report['enum_names']['CameraViewpointOptions']
                    chosen=next((x for x in names if 'isometric' in x.lower()),None)
                    if chosen:tool.SetCameraViewpoint(System.Enum.Parse(Z.Tools.Layouts.CameraViewpointOptions,chosen))
                ok=tool.RunAndWaitForCompletion()
                row={'name':name,'return':bool(ok),'succeeded':bool(tool.Succeeded),'error':str(tool.ErrorMessage),
                     'path':str(path),'exists':path.exists(),'start':0,'end':end,'rays':21}
                if path.exists():row['sha256']=sha(path)
                report['exports'].append(row);print(json.dumps(row,ensure_ascii=True),flush=True)
            finally:tool.Close()
        report['source_unchanged']=sha(SOURCE)==report['source_sha256'];assert report['source_unchanged']
        report['passed']=all(r['succeeded'] and r['exists'] for r in report['exports'])
    except Exception:
        report['passed']=False;report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        (folder/'native_layout_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    return 0 if report.get('passed') else 1
if __name__=='__main__':raise SystemExit(main())
