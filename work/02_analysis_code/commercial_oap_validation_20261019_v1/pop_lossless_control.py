"""Polarized POP nominal-conic control with explicit R=1 coating.

Not a commercial coating model, EQ-99X mode, clear-edge or RF qualification.
The installed catalog defines COAT I.0 as zero transmission, full reflection.
"""
from pathlib import Path
import argparse,json,shutil,sys,traceback
import numpy as np
from import_vendor import connect,sha,PREVIOUS
from collimator_freeform_v3 import build
sys.path.insert(0,str(PREVIOUS))
from zbf_reader import read_zbf


def main(output,grid,width,waves,pols):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False);app=None
    catalog=Path('D:/Users/wuxianzhi/Documents/Zemax/Coatings/COATING.DAT')
    report={'cases':[],'full_path_qualified':False,'commercial_coating_qualified':False,
            'clear_aperture_qualified':False,'actual_EQ99X_qualified':False,
            'sampling_convergence_qualified':False,
            'source_hashes':{p.name:sha(p) for p in (Path(__file__),Path(__file__).parent/'collimator_freeform_v3.py',Path(__file__).parent/'import_vendor.py',PREVIOUS/'connect_probe.py',PREVIOUS/'zbf_reader.py')},
            'coating_catalog':str(catalog),'coating_catalog_sha256':sha(catalog),
            'correction':'Earlier uncoated MIRROR reports saying ideal are incorrect for polarized propagation: Zemax defaults to thick Al, n=0.7-7i. This new control explicitly sets I.0.',
            'assumptions':['I.0 is an artificial lossless control, not manufacturer DUV Jones data','Gaussian coherent point-mode angular apodization is not a measured EQ99X mode','100mm computational mirror, physical clear edge absent']}
    try:
        catalog_text=catalog.read_text(encoding='ascii',errors='replace')
        if 'COAT I.0\n' not in catalog_text:raise RuntimeError('Required installed coating definition absent')
        Z,c,app=connect();s=app.PrimarySystem;efl=203.2;radius=8.
        for wave_nm in waves:
            for pol in pols:
                folder=output/f'{wave_nm:g}nm_{pol}';folder.mkdir()
                build(Z,s,efl)
                s.LDE.GetSurfaceAt(2).Coating='I.0'
                s.LDE.InsertNewSurfaceAt(1)
                s.LDE.GetSurfaceAt(1).SemiDiameter=100.
                s.LDE.GetSurfaceAt(1).IsStop=True
                s.SystemData.Polarization.Unpolarized=False
                s.SystemData.Polarization.Jx=float(pol=='x');s.SystemData.Polarization.Jy=float(pol=='y')
                s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave_nm/1000.
                s.UpdateStatus();s.SaveAs(str(folder/'lossless_oap.zmx'))
                if str(s.LDE.GetSurfaceAt(3).Coating)!='I.0':raise RuntimeError('Explicit coating did not persist')
                a=s.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
                try:
                    settings=Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(a.GetSettings())
                    settings.StartSurface.SetSurfaceNumber(1);settings.EndSurface.SetSurfaceNumber(5)
                    settings.Wavelength.SetWavelengthNumber(1);settings.Field.SetFieldNumber(1)
                    settings.SurfaceToBeam=-efl;settings.UsePolarization=True;settings.SeparateXY=False
                    settings.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.GaussianWaist
                    waist=wave_nm/1e6*efl/(np.pi*radius)
                    for i,value in enumerate((waist,waist,0.,0.,0.,0.,0.,0.)):settings.SetParameterValue(i,value)
                    sample=getattr(Z.Analysis.SampleSizes,f'S_{grid}x{grid}')
                    settings.XSampling=sample;settings.YSampling=sample
                    settings.XWidth=width;settings.YWidth=width
                    settings.UseTotalPower=True;settings.TotalPower=1.
                    prefix=f'codex_lossless_{output.name}_{wave_nm:g}_{pol}'
                    beam_dir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES'
                    if list(beam_dir.glob(prefix+'*')):raise FileExistsError('Beam prefix exists')
                    settings.OutputBeamFile=prefix+'.ZBF';settings.SaveOutputBeam=True;settings.SaveBeamAtAllSurfaces=True
                    settings.DataType=Z.Analysis.PhysicalOptics.POPDataTypes.Irradiance
                    settings.SaveTo(str(folder/'pop_settings.cfg'))
                    print(f'RUN_LOSSLESS {wave_nm:g}nm {pol} {grid}',flush=True)
                    a.ApplyAndWaitForCompletion();r=a.GetResults()
                    messages=[str(r.GetMessageAt(i).Text) for i in range(r.NumberOfMessages)]
                    r.GetTextFile(str(folder/'pop_intensity.txt'))
                    files=[]
                    for source in sorted(beam_dir.glob(prefix+'*.ZBF')):
                        target=folder/source.name;shutil.copy2(source,target);f=read_zbf(target)
                        finite=bool(np.isfinite(f['Ex']).all() and np.isfinite(f['Ey']).all())
                        files.append({'path':str(target),'sha256':sha(target),'power_W':f['raw_power_sum'],
                                      'grid':list(f['Ex'].shape),'dx_m':f['dx_m'],'dy_m':f['dy_m'],'finite':finite})
                    final=[f for f in files if Path(f['path']).stem==prefix]
                    if len(final)!=1:raise RuntimeError('Ambiguous final ZBF')
                    row={'wavelength_nm':wave_nm,'polarization':pol,'grid':grid,'initial_width_mm':width,
                         'waist_mm':waist,'configuration':'f203.2/radius8/I.0/no physical clear edge',
                         'messages':messages,'files':files,'final_power_W':final[0]['power_W'],
                         'power_control_pass':abs(final[0]['power_W']-1.)<1e-9 and all(f['finite'] for f in files) and not messages}
                    report['cases'].append(row);print(json.dumps({k:v for k,v in row.items() if k not in ('files','messages')}),flush=True)
                    (output/'lossless_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
                finally:a.Close()
        report['all_power_controls_pass']=len(report['cases'])==len(waves)*len(pols) and all(r['power_control_pass'] for r in report['cases'])
    except Exception:report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication();report['own_application_closed']=True
        (output/'lossless_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return 0 if report.get('all_power_controls_pass') else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    p.add_argument('--grid',type=int,choices=(512,1024),default=512)
    p.add_argument('--width-mm',type=float,default=.6)
    p.add_argument('--waves-nm',type=float,nargs='+',default=[200.,400.,600.])
    p.add_argument('--polarizations',nargs='+',choices=('x','y'),default=['x','y'])
    args=p.parse_args();sys.exit(main(args.output,args.grid,args.width_mm,args.waves_nm,args.polarizations))
