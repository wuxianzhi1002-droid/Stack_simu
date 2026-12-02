"""Native polarized POP with actual mirror branch; keep power and all complex outputs.

Uses the original Gaussian input definition and original flux-preserving stop
conversion. Does not synthesize fields from geometric rays or fit a wavefront.
"""
from pathlib import Path
import ast,hashlib,json,shutil,struct,sys
import numpy as np
from scipy.interpolate import RectBivariateSpline
from common import HERE,ROOT,OUT,OLD,save,sha
from model import frame

READER=ROOT/'work/02_analysis_code/zemax_pop_validation_20261019_v1/zbf_reader.py'
sys.path.insert(0,str(READER.parent))
from zbf_reader import read_zbf
ns={'np':np,'Path':Path,'struct':struct,'RectBivariateSpline':RectBivariateSpline,'read_zbf':read_zbf}
tree=ast.parse((OLD/'zbf_stop.py').read_text(encoding='utf-8-sig'))
node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='resample_stop')
exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(OLD/'zbf_stop.py'),'exec'),ns)
resample_stop=ns['resample_stop']

def export(Z,s,app,folder,stage,wave,pol,grid,beamfile=None):
    prefix='or21_'+hashlib.sha256((str(folder)+stage).encode()).hexdigest()[:16]
    beamdir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES';native=beamdir/(prefix+'.ZBF')
    assert not native.exists()
    analysis=s.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.PhysicalOpticsPropagation)
    try:
        p=Z.Analysis.PhysicalOptics.IAS_PhysicalOpticsPropagation(analysis.GetSettings())
        p.StartSurface.SetSurfaceNumber(1 if beamfile is None else 6)
        p.EndSurface.SetSurfaceNumber(5 if beamfile is None else 15)
        p.Wavelength.SetWavelengthNumber(1);p.Field.SetFieldNumber(1)
        p.UsePolarization=True;p.SeparateXY=False;p.SurfaceToBeam=-203.2 if beamfile is None else 0.
        if beamfile is None:
            p.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.GaussianWaist
            waist=wave/1e6*203.2/(np.pi*8.)
            for i,v in enumerate((waist,waist,0.,0.,0.,0.,0.,0.)):p.SetParameterValue(i,v)
            requested=1.
        else:
            p.BeamType=Z.Analysis.PhysicalOptics.POPBeamTypes.File;p.BeamTypeFilename=beamfile.name;p.ReadPowerFromFile=False
            requested=read_zbf(beamfile)['raw_power_sum']
        p.UseTotalPower=True;p.TotalPower=requested
        sample=getattr(Z.Analysis.SampleSizes,f'S_{grid}x{grid}');p.XSampling=sample;p.YSampling=sample
        p.XWidth=.6 if beamfile is None else 3.2;p.YWidth=p.XWidth
        p.SaveOutputBeam=True;p.SaveBeamAtAllSurfaces=False;p.OutputBeamFile=prefix+'.ZBF'
        p.SaveTo(str(folder/(stage+'_settings.cfg')))
        analysis.ApplyAndWaitForCompletion();result=analysis.GetResults()
        messages=[str(result.GetMessageAt(i).Text) for i in range(result.NumberOfMessages)]
        result.GetTextFile(str(folder/(stage+'_pop_report.txt')))
        if messages:raise RuntimeError('Native POP messages: '+str(messages))
        target=folder/(stage+'.zbf');shutil.copy2(native,target);f=read_zbf(target)
        if not 0<f['raw_power_sum']<=requested*(1+1e-9):raise ValueError('Native output zero/nonpassive')
        assert f['Ex'].shape==f['Ey'].shape==(grid,grid)
        density=abs(f['Ex'])**2+abs(f['Ey'])**2
        edge=np.zeros_like(density,dtype=bool);edge[:8]=True;edge[-8:]=True;edge[:,:8]=True;edge[:,-8:]=True
        row={'path':str(target),'sha256':sha(target),'grid':grid,'requested_input_W':requested,'power_W':f['raw_power_sum'],
             'index':f['index'],'wavelength_vacuum_nm':f['wavelength_vacuum_m']*1e9,
             'dx_m':f['dx_m'],'dy_m':f['dy_m'],'pilot_zx_m':f['pilot_zx_m'],'pilot_zy_m':f['pilot_zy_m'],
             'pilot_rayleigh_x_m':f['pilot_rayleigh_x_m'],'pilot_rayleigh_y_m':f['pilot_rayleigh_y_m'],
             'edge8_power_fraction':float(density[edge].sum()/density.sum()),'messages':messages,
             'origin':'Native polarized physical-optics propagation; native complex phase unchanged'}
        return row,f
    finally:analysis.Close()

def case(Z,s,app,folder,wave,pol,grid):
    up,f=export(Z,s,app,folder,'after_oap',wave,pol,grid)
    stopped=folder/'physical_stop_input.zbf';stop=resample_stop(up['path'],stopped,grid,3.2)
    beamdir=Path(str(app.SamplesDir)).parent/'POP/BEAMFILES'
    nativein=beamdir/('or21_'+hashlib.sha256(str(folder).encode()).hexdigest()[:16]+'_input.ZBF')
    assert not nativein.exists();shutil.copy2(stopped,nativein)
    # The physical D1 stop has already been applied once by sqrt-subcell conversion.
    # Enlarge only its computational re-entry aperture, exactly as the old split_v3.
    a=s.LDE.GetSurfaceAt(6).ApertureData
    setting=a.CreateApertureTypeSettings(Z.Editors.LDE.SurfaceApertureTypes.CircularAperture)
    setting._S_CircularAperture.MinimumRadius=0.;setting._S_CircularAperture.MaximumRadius=100.
    a.ChangeApertureTypeSettings(setting);s.LDE.GetSurfaceAt(6).SemiDiameter=100.
    s.UpdateStatus();s.SaveAs(str(folder/'downstream_computational_model.zmx'))
    down,g=export(Z,s,app,folder,'at_rf',wave,pol,grid,nativein)
    # Retain actual complex arrays and native axes in a standard local file.
    np.savez_compressed(folder/'fields.npz',Ex=g['Ex'],Ey=g['Ey'],x_m=g['x_m'],y_m=g['y_m'],
                        wavelength_vacuum_m=g['wavelength_vacuum_m'],index=g['index'])
    return {'upstream':up,'stop':stop,'downstream':down,'stop_applied_once':True,
            'reader_sha256':sha(READER),'resample_stop_source_sha256':sha(OLD/'zbf_stop.py')}
