"""Fast exact central-mode POP exports; same physics as v1 split_v3.

Only final native beams saved. Array centers are actual chief intersections,
whose agreement with POPD was measured in v1; no expensive repeated MFE POP.
"""
import argparse,hashlib,json,shutil,sys,time,traceback
from pathlib import Path
import numpy as np
from common import HERE,ROOT,CONFIG,ALIGN,sha,save,update,all_waves
from nominal_train_v3 import connect,build,rays,matrix,index
from nominal_train import circular
from zbf_stop import resample_stop,read_zbf

def export(Z,s,app,folder,prefix,w,pol,source=None):
    stage='oap' if source is None else 'rf';outname=prefix+'_'+stage
    beamdir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES';native=beamdir/(outname+'.ZBF')
    if native.exists():raise FileExistsError('Unique native prefix reused')
    a=s.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
    try:
        p=Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(a.GetSettings())
        p.StartSurface.SetSurfaceNumber(1 if source is None else 6);p.EndSurface.SetSurfaceNumber(5 if source is None else 15)
        p.Wavelength.SetWavelengthNumber(1);p.Field.SetFieldNumber(1);p.UsePolarization=True;p.SeparateXY=False
        p.SurfaceToBeam=-203.2 if source is None else 0.
        p.XSampling=Z.Analysis.SampleSizes.S_1024x1024;p.YSampling=Z.Analysis.SampleSizes.S_1024x1024
        p.XWidth=.6 if source is None else 3.2;p.YWidth=p.XWidth
        if source is None:
            p.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.GaussianWaist
            waist=w/1e6*203.2/(np.pi*8.)
            for i,v in enumerate((waist,waist,0.,0.,0.,0.,0.,0.)):p.SetParameterValue(i,v)
            power=1.
        else:
            p.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.File;p.BeamTypeFilename=source.name;p.ReadPowerFromFile=False
            power=read_zbf(source)['raw_power_sum']
        p.UseTotalPower=True;p.TotalPower=power;p.OutputBeamFile=outname+'.ZBF';p.SaveOutputBeam=True;p.SaveBeamAtAllSurfaces=False
        p.SaveTo(str(folder/(stage+'_settings.cfg')))
        a.ApplyAndWaitForCompletion();r=a.GetResults();messages=[str(r.GetMessageAt(i).Text) for i in range(r.NumberOfMessages)]
        if messages:raise RuntimeError('POP messages '+str(messages))
        target=folder/(stage+'.zbf');shutil.copy2(native,target);f=read_zbf(target)
        if not 0<f['raw_power_sum']<=power*(1+1e-12):raise ValueError('Nonpassive or zero output')
        return {'path':str(target),'sha256':sha(target),'power_W':f['raw_power_sum'],'input_W':power,'index':f['index'],'messages':messages}
    finally:a.Close()

def main(out,waves):
    out=out.resolve();out.mkdir(parents=True,exist_ok=False);app=None
    state={'cases':[],'configuration':CONFIG,'config_sha256':sha(HERE/'config.json'),'alignment':ALIGN,'exports_pass':False,
           'source_hashes':{p.name:sha(p) for p in HERE.glob('*.py')},'centers':'Actual chief; POPD equality validated in v1'}
    try:
        Z,conn,app=connect();s=app.PrimarySystem;beamdir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES'
        for j,w in enumerate(waves):
            for pol in ('x','y'):
                start=time.perf_counter();folder=out/f'{w:.6f}nm_{pol}';folder.mkdir()
                build(Z,s,ALIGN['mount_y_deg'],ALIGN['rf_decenter_mm'],False)
                s.SystemData.Wavelengths.GetWavelength(1).Wavelength=w/1000.
                s.SystemData.Polarization.Unpolarized=False;s.SystemData.Polarization.Jx=float(pol=='x');s.SystemData.Polarization.Jy=float(pol=='y')
                s.UpdateStatus();s.SaveAs(str(folder/'nominal.zmx'))
                if str(s.GetCurrentStatus()):raise RuntimeError(str(s.GetCurrentStatus()))
                prefix='ct2_'+hashlib.sha256(str(folder).encode()).hexdigest()[:16]
                up=export(Z,s,app,folder,prefix,w,pol)
                stop=folder/'stop_input.zbf';loss=resample_stop(up['path'],stop,1024,3.2)
                nativein=beamdir/(prefix+'_input.ZBF');shutil.copy2(stop,nativein)
                circular(Z,s.LDE.GetSurfaceAt(6),100.);s.UpdateStatus();s.SaveAs(str(folder/'downstream.zmx'))
                down=export(Z,s,app,folder,prefix,w,pol,nativein);ray=rays(Z,s)[0]
                R,o=matrix(s,15)
                planes={}
                for i in (5,8,10,13,15):
                    Ri,oi=matrix(s,i);planes[str(i)]={'R':Ri.tolist(),'origin_mm':oi.tolist()}
                row={'wavelength_nm':float(w),'polarization':pol,'upstream':up,'stop':loss,
                     'downstream':{'final':down,'beam_center_local_mm':ray[4:7].tolist()},'chief':ray.tolist(),
                     'medium_index':float(index(w)),'RF_R':R.tolist(),'RF_origin_mm':o.tolist(),'planes':planes,
                     'seconds':time.perf_counter()-start}
                save(folder/'case.json',row);state['cases'].append(row);update(out/'series.json',state)
                print(json.dumps({'i':j+1,'total_waves':len(waves),'w':w,'pol':pol,'seconds':row['seconds'],'RF_W':down['power_W']}),flush=True)
        state['exports_pass']=True
    except Exception:state['error']=traceback.format_exc();print(state['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        update(out/'series.json',state)
    return 0 if state['exports_pass'] else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--waves',type=float,nargs='+')
    a=p.parse_args();sys.exit(main(a.output,all_waves() if a.waves is None else a.waves))
