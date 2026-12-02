"""Actual POP train smoke export with physical apertures and catalog refraction."""
from pathlib import Path
import argparse,hashlib,json,shutil,sys,traceback,time
import numpy as np
from nominal_train_v2 import connect,sha,build,matrix,rays,index
from nominal_train import ANALYSIS
sys.path.insert(0,str(ANALYSIS/'zemax_pop_validation_20261019_v1'))
from zbf_reader import read_zbf

def main(out,alignment,waves,grid):
    out=out.resolve();out.mkdir(parents=True,exist_ok=False);app=None
    cfg=json.loads(alignment.read_text(encoding='utf-8'))['alignment']
    report={'cases':[],'alignment':cfg,'source_hashes':{p.name:sha(p) for p in Path(__file__).parent.glob('*.py')},
            'fullband_qualified':False,'scope':'Actual central x-polarized coherent-mode POP smoke; not source-ensemble qualification'}
    try:
        Z,c,app=connect();s=app.PrimarySystem
        beamdir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES'
        for w in waves:
            t=time.perf_counter();build(Z,s,cfg['mount_y_deg'],cfg['rf_decenter_mm'],True,grid)
            s.SystemData.Wavelengths.GetWavelength(1).Wavelength=w/1000.
            s.SystemData.Polarization.Unpolarized=False;s.SystemData.Polarization.Jx=1.;s.SystemData.Polarization.Jy=0.
            s.UpdateStatus()
            if str(s.GetCurrentStatus()):raise RuntimeError(str(s.GetCurrentStatus()))
            folder=out/f'{w:g}nm';folder.mkdir();s.SaveAs(str(folder/'nominal_train.zmx'))
            a=s.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
            try:
                p=Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(a.GetSettings())
                p.StartSurface.SetSurfaceNumber(1);p.EndSurface.SetSurfaceNumber(15)
                p.Wavelength.SetWavelengthNumber(1);p.Field.SetFieldNumber(1)
                p.SurfaceToBeam=-203.2;p.UsePolarization=True;p.SeparateXY=False
                p.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.GaussianWaist
                waist=w/1e6*203.2/(np.pi*8.)
                for i,v in enumerate((waist,waist,0.,0.,0.,0.,0.,0.)):p.SetParameterValue(i,v)
                sample=getattr(Z.Analysis.SampleSizes,f'S_{grid}x{grid}')
                p.XSampling=sample;p.YSampling=sample;p.XWidth=.6;p.YWidth=.6
                p.UseTotalPower=True;p.TotalPower=1.
                prefix='codex_train_'+hashlib.sha256(str(folder).encode()).hexdigest()[:20]
                if list(beamdir.glob(prefix+'*')):raise FileExistsError('Native beam prefix already used')
                p.OutputBeamFile=prefix+'.ZBF';p.SaveOutputBeam=True;p.SaveBeamAtAllSurfaces=True
                p.SaveTo(str(folder/'pop_settings.cfg'));p.Save()
                print(f'POP_TRAIN {w:g}nm N{grid}',flush=True);a.ApplyAndWaitForCompletion();r=a.GetResults()
                messages=[str(r.GetMessageAt(i).Text) for i in range(r.NumberOfMessages)]
                r.GetTextFile(str(folder/'pop_report.txt'))
                files=[]
                for source in sorted(beamdir.glob(prefix+'*.ZBF')):
                    dst=folder/source.name;shutil.copy2(source,dst);f=read_zbf(dst)
                    files.append({'path':str(dst),'sha256':sha(dst),'power_W':f['raw_power_sum'],
                          'dx_m':f['dx_m'],'dy_m':f['dy_m'],'index':f['index'],
                          'pilot_zx_m':f['pilot_zx_m'],'pilot_rayleigh_x_m':f['pilot_rayleigh_x_m'],
                          'pilot_zy_m':f['pilot_zy_m'],'pilot_rayleigh_y_m':f['pilot_rayleigh_y_m'],
                          'shape':list(f['Ex'].shape)})
                chief=rays(Z,s)[0];R,o=matrix(s,15)
                record={'wavelength_nm':w,'messages':messages,'files':files,'chief':chief.tolist(),
                        'RF_R':R.tolist(),'RF_origin_mm':o.tolist(),'medium_index_formula':float(index(w)),
                        'elapsed_seconds':time.perf_counter()-t}
                # POPD is informational only until settings and orientation controls are verified.
                try:
                    record['POPD_beam_center_local_mm']=[float(s.MFE.GetOperandValue(Z.Editors.MFE.MeritOperandType.POPD,15,1,1,d,0,0,0,0)) for d in (11,12,13)]
                except Exception as ex:record['POPD_error']=str(ex)
                report['cases'].append(record);print(json.dumps(record),flush=True)
                (out/'pop_train_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            finally:a.Close()
        report['export_finished']=True
    except Exception:report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        (out/'pop_train_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return 0 if report.get('export_finished') else 1

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--alignment',type=Path,required=True)
    p.add_argument('--waves-nm',type=float,nargs='+',default=[400.]);p.add_argument('--grid',type=int,default=512)
    a=p.parse_args();sys.exit(main(a.output,a.alignment,a.waves_nm,a.grid))
