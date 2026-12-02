"""One coherent Gaussian angular-apodization control through derived catalog OAP.

This is not EQ-99X coherence/radiance, real coating, clear-edge or full-path
qualification. It is a staged POP interface test, with all failures retained.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,sys,traceback
import numpy as np
from import_vendor import connect,sha,PREVIOUS
from collimator_freeform_v3 import build
sys.path.insert(0,str(PREVIOUS))
from zbf_reader import read_zbf


def main(output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False);app=None
    report={'full_path_qualified':False,'clear_aperture_qualified':False,'actual_EQ99X_qualified':False,
            'source_hashes':{Path(__file__).name:sha(__file__),'collimator_freeform_v3.py':sha(Path(__file__).parent/'collimator_freeform_v3.py'),'connect_probe.py':sha(PREVIOUS/'connect_probe.py'),'zbf_reader.py':sha(PREVIOUS/'zbf_reader.py')},
            'assumptions':['Ideal MIRROR; no real coating Jones data','Gaussian point-mode angular apodization is a control, not a measured source mode','100mm mirror computational extent; physical clear edge not yet applied']}
    try:
        Z,c,app=connect();s=app.PrimarySystem;efl=203.2;wave_nm=600.;radius_at_mirror_mm=8.
        build(Z,s,efl)
        s.LDE.InsertNewSurfaceAt(1)
        s.LDE.GetSurfaceAt(1).SemiDiameter=100.
        s.LDE.GetSurfaceAt(1).IsStop=True
        s.SystemData.Polarization.Unpolarized=False
        s.SystemData.Polarization.Jx=1.;s.SystemData.Polarization.Jy=0.
        s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave_nm/1000.
        s.UpdateStatus();s.SaveAs(str(output/'derived_oap_pop_control.zmx'))
        report['system_status']=str(s.GetCurrentStatus())
        a=s.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
        try:
            settings=Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(a.GetSettings())
            settings.StartSurface.SetSurfaceNumber(1);settings.EndSurface.SetSurfaceNumber(5)
            settings.Wavelength.SetWavelengthNumber(1);settings.Field.SetFieldNumber(1)
            settings.SurfaceToBeam=-efl;settings.UsePolarization=False;settings.SeparateXY=False
            settings.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.GaussianWaist
            waist=wave_nm/1e6*efl/(np.pi*radius_at_mirror_mm)
            for i,value in enumerate((waist,waist,0.,0.,0.,0.,0.,0.)):settings.SetParameterValue(i,value)
            settings.XSampling=Z.Analysis.SampleSizes.S_512x512;settings.YSampling=Z.Analysis.SampleSizes.S_512x512
            # Physical sample spacing at a far-field propagation is governed
            # by lambda*z/input_width. 8*w0 gave >3mm output pixels in v2.
            settings.XWidth=.6;settings.YWidth=.6
            settings.UseTotalPower=True;settings.TotalPower=1.
            prefix='codex_oap_'+output.name
            beam_dir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES'
            if list(beam_dir.glob(prefix+'*')):raise FileExistsError('Beam prefix exists')
            settings.OutputBeamFile=prefix+'.ZBF';settings.SaveOutputBeam=True;settings.SaveBeamAtAllSurfaces=True
            settings.DataType=Z.Analysis.PhysicalOptics.POPDataTypes.Irradiance
            report['configuration']={'efl_mm':efl,'wavelength_nm':wave_nm,'waist_mm':waist,'initial_width_mm':.6,'grid':512,'surface_to_beam_mm':-efl,'radius_at_mirror_mm':radius_at_mirror_mm}
            settings.SaveTo(str(output/'pop_settings.cfg'))
            (output/'pop_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print('RUN_POP_OFFICIAL_CONIC_CONTROL',flush=True);a.ApplyAndWaitForCompletion()
            r=a.GetResults();report['analysis_messages']=[str(r.GetMessageAt(i).Text) for i in range(r.NumberOfMessages)]
            report['text_export']=bool(r.GetTextFile(str(output/'pop_intensity.txt')))
            report['files']=[]
            for source in sorted(beam_dir.glob(prefix+'*.ZBF')):
                target=output/source.name;shutil.copy2(source,target)
                f=read_zbf(target)
                np.savez_compressed(target.with_suffix('.npz'),**{k:v for k,v in f.items() if isinstance(v,(np.ndarray,float,int,bool))})
                item={'path':str(target),'sha256':sha(target),'power_W':f['raw_power_sum'],'grid':list(f['Ex'].shape),'dx_m':f['dx_m'],'dy_m':f['dy_m'],'pilot':{k:v for k,v in f.items() if k.startswith('pilot_')}}
                report['files'].append(item)
            report['export_control_completed']=bool(report['files'])
            print(json.dumps({'files':len(report['files']),'messages':report['analysis_messages']}),flush=True)
        finally:a.Close()
    except Exception:report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication();report['own_application_closed']=True
        (output/'pop_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return 0 if report.get('export_control_completed') else 1

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);sys.exit(main(p.parse_args().output))
