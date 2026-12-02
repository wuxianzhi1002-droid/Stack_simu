"""Explicit file input power calibration after v1 exposed header-efficiency reuse.

ZBF input is normalized by POP. We request exactly the independently integrated
post-stop power (not 1 W/header efficiency), and retain an input-plane readback.
"""
from pathlib import Path
import argparse,json,shutil,sys
import pop_split_v1 as engine
from zbf_stop import read_zbf
from nominal_train import sha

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
            waist=w/1e6*203.2/(engine.np.pi*8.)
            for i,v in enumerate((waist,waist,0.,0.,0.,0.,0.,0.)):p.SetParameterValue(i,v)
            requested=1.
        else:
            p.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.File;p.BeamTypeFilename=beamfile.name
            p.ReadPowerFromFile=False;requested=read_zbf(beamfile)['raw_power_sum']
        p.UseTotalPower=True;p.TotalPower=requested
        sample=getattr(Z.Analysis.SampleSizes,f'S_{grid}x{grid}')
        p.XSampling=sample;p.YSampling=sample;p.XWidth=width_mm;p.YWidth=width_mm
        p.OutputBeamFile=prefix+'.ZBF';p.SaveOutputBeam=True;p.SaveBeamAtAllSurfaces=True
        p.SaveTo(str(folder/f'{prefix}_settings.cfg'));p.Save()
        a.ApplyAndWaitForCompletion();r=a.GetResults();messages=[str(r.GetMessageAt(i).Text) for i in range(r.NumberOfMessages)]
        files=[]
        for source in sorted(beamdir.glob(prefix+'*.ZBF')):
            dst=folder/source.name;shutil.copy2(source,dst);f=read_zbf(dst)
            files.append({'path':str(dst),'sha256':sha(dst),'power_W':f['raw_power_sum'],'dx_m':f['dx_m'],'dy_m':f['dy_m'],'index':f['index'],
                          'pilot_zx_m':f['pilot_zx_m'],'pilot_rayleigh_x_m':f['pilot_rayleigh_x_m'],
                          'pilot_zy_m':f['pilot_zy_m'],'pilot_rayleigh_y_m':f['pilot_rayleigh_y_m']})
        center=[float(s.MFE.GetOperandValue(Z.Editors.MFE.MeritOperandType.POPD,end,1,1,d,0,0,0,0)) for d in (11,12,13)]
        final=next(v for v in files if Path(v['path']).stem==prefix)
        return {'final':final,'files':files,'messages':messages,'beam_center_local_mm':center,
                'requested_input_W':requested,'use_total_power':bool(p.UseTotalPower),'read_power_from_file':bool(p.ReadPowerFromFile)}
    finally:a.Close()

engine.export=export
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--alignment',type=Path,required=True)
    p.add_argument('--waves-nm',type=float,nargs='+',default=[200.,400.,600.]);p.add_argument('--coarse-grid',type=int,default=512)
    p.add_argument('--grid',type=int,default=1024);p.add_argument('--width-mm',type=float,default=3.2)
    p.add_argument('--pols',nargs='+',default=['x','y']);a=p.parse_args()
    sys.exit(engine.main(a.output,a.alignment,a.waves_nm,a.coarse_grid,a.grid,a.width_mm,a.pols))
