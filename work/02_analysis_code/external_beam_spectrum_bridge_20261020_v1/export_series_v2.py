"""One standalone Zemax instance exports exact wavelength OAP control fields.

Actual POP calculation, no fabricated wavelength interpolation. Only final
ZBF is copied. Uses locally preserved nominal-OAP builder and R=1 control.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,sys,traceback
import numpy as np
from local_runtime import HERE,ANALYSIS,sha,wavelengths
sys.path.insert(0,str(ANALYSIS/'commercial_oap_validation_20261019_v1'))
from import_vendor import connect,PREVIOUS
from collimator_freeform_v3 import build
sys.path.insert(0,str(PREVIOUS))
from zbf_reader import read_zbf


def main(output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False);app=None
    config=json.loads((HERE/'config.json').read_text());nodes,hold=wavelengths(config)
    report={'cases':[],'config':config,'config_sha256':sha(HERE/'config.json'),
            'source_hashes':{str(p):sha(p) for p in (Path(__file__),HERE/'local_runtime.py',ANALYSIS/'commercial_oap_validation_20261019_v1/collimator_freeform_v3.py',ANALYSIS/'commercial_oap_validation_20261019_v1/import_vendor.py',PREVIOUS/'connect_probe.py',PREVIOUS/'zbf_reader.py')},
            'coating_catalog_sha256':sha(Path('D:/Users/wuxianzhi/Documents/Zemax/Coatings/COATING.DAT')),
            'scope':'single coherent point-mode, nominal OAP, I.0, no real clear edge/window/EQ99X ensemble',
            'native_phase_convention':'native exp(+iwt), near-waist plane-reference only; inherited measured free-space sign control',
            'complete_optical_path_qualified':False}
    try:
        Z,connection,app=connect();s=app.PrimarySystem;report['opticstudio_version']=str(app.OpticStudioVersion)
        beam_dir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES'
        for index,wave in enumerate(sorted(set(nodes.tolist()+hold.tolist()))):
            build(Z,s,203.2);s.LDE.GetSurfaceAt(2).Coating='I.0';s.LDE.InsertNewSurfaceAt(1)
            s.LDE.GetSurfaceAt(1).SemiDiameter=100.;s.LDE.GetSurfaceAt(1).IsStop=True
            s.SystemData.Polarization.Unpolarized=False;s.SystemData.Polarization.Jx=1.;s.SystemData.Polarization.Jy=0.
            s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave/1000.;s.UpdateStatus()
            s.SaveAs(str(output/f'model_{index:03d}.zmx'))
            a=s.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
            try:
                settings=Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(a.GetSettings())
                settings.StartSurface.SetSurfaceNumber(1);settings.EndSurface.SetSurfaceNumber(5)
                settings.Wavelength.SetWavelengthNumber(1);settings.Field.SetFieldNumber(1)
                settings.SurfaceToBeam=-203.2;settings.UsePolarization=True;settings.SeparateXY=False
                settings.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.GaussianWaist
                waist=wave/1e6*203.2/(np.pi*8.)
                for i,v in enumerate((waist,waist,0.,0.,0.,0.,0.,0.)):settings.SetParameterValue(i,v)
                settings.XSampling=Z.Analysis.SampleSizes.S_512x512;settings.YSampling=Z.Analysis.SampleSizes.S_512x512
                settings.XWidth=.6;settings.YWidth=.6;settings.UseTotalPower=True;settings.TotalPower=1.
                prefix=f'codex_bridge_{hashlib.sha256(str(output).encode()).hexdigest()[:16]}_{index:03d}'
                if list(beam_dir.glob(prefix+'*')):raise FileExistsError('Native prefix exists; use new output name')
                settings.OutputBeamFile=prefix+'.ZBF';settings.SaveOutputBeam=True;settings.SaveBeamAtAllSurfaces=False
                settings.SaveTo(str(output/f'settings_{index:03d}.cfg'))
                print(f'EXPORT_NATIVE {index+1}/15 {wave:.8f}nm',flush=True);a.ApplyAndWaitForCompletion()
                r=a.GetResults();messages=[str(r.GetMessageAt(i).Text) for i in range(r.NumberOfMessages)]
                if messages:raise RuntimeError('POP messages: '+str(messages))
                target=output/f'beam_{index:03d}.zbf';shutil.copy2(beam_dir/(prefix+'.ZBF'),target);f=read_zbf(target)
                row={'wavelength_nm':wave,'path':str(target),'sha256':sha(target),'power_W':f['raw_power_sum'],
                     'is_node':wave in nodes,'is_holdout':wave in hold,'index':f['index'],
                     'pilot_zx_m':f['pilot_zx_m'],'pilot_rayleigh_x_m':f['pilot_rayleigh_x_m'],
                     'dx_m':f['dx_m'],'dy_m':f['dy_m'],'messages':messages}
                report['cases'].append(row)
                if abs(row['power_W']-1.)>1e-9:raise ValueError('POP 1W control failed')
                (output/'series_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            finally:a.Close()
        report['exports_pass']=len(report['cases'])==len(set(nodes.tolist()+hold.tolist()))
    except Exception:report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication();report['own_application_closed']=True
        (output/'series_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return 0 if report.get('exports_pass') else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);sys.exit(main(p.parse_args().output))


