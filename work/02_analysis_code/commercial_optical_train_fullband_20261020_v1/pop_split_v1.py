"""Two-stage actual POP: smooth OAP -> flux-aware physical stop -> real plates.

Replaces the failed power-normalizing shrink in pop_train_v2, not its outputs.
All native file inputs/outputs preserved. Finite source and sampling qualification
are separate gates, not inferred from this central-ray optical-chain smoke.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,sys,time,traceback
import numpy as np
from nominal_train_v3 import build,connect,sha,rays,matrix,index,PARTS
from zbf_stop import resample_stop,read_zbf

def export(Z,s,app,folder,start,end,prefix,w,grid,width_mm,beamfile=None,pol='x'):
    a=s.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
    beamdir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES'
    if list(beamdir.glob(prefix+'*')):raise FileExistsError('Native output already exists')
    try:
        p=Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(a.GetSettings())
        p.StartSurface.SetSurfaceNumber(start);p.EndSurface.SetSurfaceNumber(end)
        p.Wavelength.SetWavelengthNumber(1);p.Field.SetFieldNumber(1);p.UsePolarization=True;p.SeparateXY=False
        p.SurfaceToBeam=-203.2 if beamfile is None else 0.
        if beamfile is None:
            p.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.GaussianWaist
            waist=w/1e6*203.2/(np.pi*8.)
            for i,v in enumerate((waist,waist,0.,0.,0.,0.,0.,0.)):p.SetParameterValue(i,v)
            p.UseTotalPower=True;p.TotalPower=1.
        else:
            p.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.File
            p.BeamTypeFilename=beamfile.name;p.ReadPowerFromFile=True;p.UseTotalPower=False
        sample=getattr(Z.Analysis.SampleSizes,f'S_{grid}x{grid}')
        p.XSampling=sample;p.YSampling=sample;p.XWidth=width_mm;p.YWidth=width_mm
        p.OutputBeamFile=prefix+'.ZBF';p.SaveOutputBeam=True;p.SaveBeamAtAllSurfaces=True
        p.SaveTo(str(folder/f'{prefix}_settings.cfg'));p.Save()
        a.ApplyAndWaitForCompletion();r=a.GetResults();messages=[str(r.GetMessageAt(i).Text) for i in range(r.NumberOfMessages)]
        r.GetTextFile(str(folder/f'{prefix}_report.txt'))
        files=[]
        for source in sorted(beamdir.glob(prefix+'*.ZBF')):
            dst=folder/source.name;shutil.copy2(source,dst);f=read_zbf(dst)
            files.append({'path':str(dst),'sha256':sha(dst),'power_W':f['raw_power_sum'],'dx_m':f['dx_m'],'dy_m':f['dy_m'],'index':f['index'],
                          'pilot_zx_m':f['pilot_zx_m'],'pilot_rayleigh_x_m':f['pilot_rayleigh_x_m'],
                          'pilot_zy_m':f['pilot_zy_m'],'pilot_rayleigh_y_m':f['pilot_rayleigh_y_m']})
        center=[float(s.MFE.GetOperandValue(Z.Editors.MFE.MeritOperandType.POPD,end,1,1,d,0,0,0,0)) for d in (11,12,13)]
        final=next(v for v in files if Path(v['path']).stem==prefix)
        return {'final':final,'files':files,'messages':messages,'beam_center_local_mm':center}
    finally:a.Close()

def main(out,alignment,waves,coarse_grid,grid,width_mm,pols):
    out=out.resolve();out.mkdir(parents=True,exist_ok=False);app=None
    cfg=json.loads(alignment.read_text(encoding='utf-8'))['alignment']
    report={'cases':[],'alignment':cfg,'parts':PARTS,'source_hashes':{p.name:sha(p) for p in Path(__file__).parent.glob('*.py')},
            'fullband_qualified':False,'source_ensemble_qualified':False,'sampling_qualified':False}
    try:
        Z,c,app=connect();s=app.PrimarySystem;beamdir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES'
        for w in waves:
            for pol in pols:
                t=time.perf_counter();folder=out/f'{w:g}nm_{pol}';folder.mkdir()
                build(Z,s,cfg['mount_y_deg'],cfg['rf_decenter_mm'],False)
                s.SystemData.Wavelengths.GetWavelength(1).Wavelength=w/1000.
                s.SystemData.Polarization.Unpolarized=False;s.SystemData.Polarization.Jx=float(pol=='x');s.SystemData.Polarization.Jy=float(pol=='y')
                s.UpdateStatus();s.SaveAs(str(folder/'nominal_train.zmx'))
                if str(s.GetCurrentStatus()):raise RuntimeError(str(s.GetCurrentStatus()))
                base='ct_'+hashlib.sha256(str(folder).encode()).hexdigest()[:16]
                print(f'SPLIT_POP {w:g}nm {pol} coarse{coarse_grid} fine{grid} W{width_mm}',flush=True)
                upstream=export(Z,s,app,folder,1,5,base+'_oap',w,coarse_grid,.6)
                stop=folder/'physical_stop_input.zbf'
                loss=resample_stop(upstream['final']['path'],stop,grid,width_mm)
                nativein=beamdir/(base+'_stop_input.ZBF');shutil.copy2(stop,nativein)
                downstream=export(Z,s,app,folder,6,15,base+'_rf',w,grid,width_mm,nativein)
                R,o=matrix(s,15);chief=rays(Z,s)[0]
                row={'wavelength_nm':w,'polarization':pol,'upstream':upstream,'stop':loss,'downstream':downstream,
                     'chief':chief.tolist(),'RF_R':R.tolist(),'RF_origin_mm':o.tolist(),
                     'medium_index':float(index(w)),'elapsed_seconds':time.perf_counter()-t}
                report['cases'].append(row)
                (out/'split_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
                print(json.dumps({'wave':w,'stop':loss,'RF_W':downstream['final']['power_W'],'messages':downstream['messages'],'seconds':row['elapsed_seconds']}),flush=True)
        report['exports_pass']=all(not c['upstream']['messages'] and not c['downstream']['messages'] and
             0<c['downstream']['final']['power_W']<=c['stop']['stop_power_W'] and
             abs(c['downstream']['final']['index']-c['medium_index'])<1e-12 for c in report['cases'])
    except Exception:report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        (out/'split_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return 0 if report.get('exports_pass') else 1

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--alignment',type=Path,required=True)
    p.add_argument('--waves-nm',type=float,nargs='+',default=[200.,400.,600.]);p.add_argument('--coarse-grid',type=int,default=512)
    p.add_argument('--grid',type=int,default=1024);p.add_argument('--width-mm',type=float,default=3.2)
    p.add_argument('--pols',nargs='+',default=['x','y']);a=p.parse_args()
    sys.exit(main(a.output,a.alignment,a.waves_nm,a.coarse_grid,a.grid,a.width_mm,a.pols))
