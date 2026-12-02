"""Complete native complex-array/power checks and paired sampling sensitivity.

No optical forward model runs locally. Sampling deltas are measured separately
from file correctness and geometric validity. Never turn failed deltas into a pass.
"""
from pathlib import Path
import argparse,json,re
import numpy as np
from scipy.interpolate import RectBivariateSpline
from common import HERE,ROOT,OUT,SOURCE,sha,save,state
from native_fields import read_zbf

def summary_field(f):
    e=np.stack((f['Ex'],f['Ey']))/np.sqrt(f['dx_m']*f['dy_m'])
    density=np.sum(abs(e)**2,axis=0);total=density.sum()
    return {'shape':list(e.shape),'power_W':float(total*f['dx_m']*f['dy_m']),
            'centroid_m':[float(np.sum(density*f['x_m'][None])/total),float(np.sum(density*f['y_m'][:,None])/total)],
            'finite_complex128':bool(e.dtype==np.complex128 and np.isfinite(e).all())}

def compare(a,b):
    # Compare on identical physical coordinates in the common grid support.
    x=a['x_m'];y=a['y_m'];x=x[(x>=b['x_m'][0])&(x<=b['x_m'][-1])];y=y[(y>=b['y_m'][0])&(y<=b['y_m'][-1])]
    def sample(f):
        result=[]
        for key in ('Ex','Ey'):
            v=f[key]/np.sqrt(f['dx_m']*f['dy_m'])
            result.append(RectBivariateSpline(f['y_m'],f['x_m'],v.real)(y,x)+1j*RectBivariateSpline(f['y_m'],f['x_m'],v.imag)(y,x))
        return np.stack(result)
    low=sample(a);high=sample(b);c=np.vdot(high,low);phase=c/abs(c) if abs(c)>0 else 1.
    err=float(np.linalg.norm(high*phase-low)/np.linalg.norm(high))
    ia=np.sum(abs(low)**2,axis=0);ib=np.sum(abs(high)**2,axis=0)
    return {'complex_relative_L2_after_global_piston':err,'global_piston_rad':float(np.angle(phase)),
            'intensity_relative_L2':float(np.linalg.norm(ia-ib)/np.linalg.norm(ib)),
            'total_power_relative_change':abs(a['raw_power_sum']/b['raw_power_sum']-1),
            'common_grid_shape':[len(y),len(x)],
            'comparison':'Same physical coordinates; only global piston removed, no beam fit or geometric alignment'}

def main(run_id):
    run=OUT/run_id;parent=OUT/(run_id+'_readback');parent.mkdir(exist_ok=False)
    manifest=json.loads((run/'manifest.json').read_text(encoding='utf-8'))
    for name,digest in manifest['code_sha256'].items():assert sha(HERE/name)==digest,('Run code changed',name)
    assert sha(SOURCE)==manifest['original_model_sha256']
    cases={};rows=[];pair=[]
    for path in sorted(run.glob('*/complete.json')):
        d=json.loads(path.read_text(encoding='utf-8'));folder=path.parent
        g=json.loads((folder/'geometry.json').read_text(encoding='utf-8'));assert g['passed']
        for stage in ('upstream','downstream'):
            record=d[stage];assert sha(record['path'])==record['sha256']
            f=read_zbf(record['path']);assert f['Ex'].dtype==np.complex128 and f['Ex'].shape==(d['grid'],d['grid'])
            assert f['raw_power_sum']==record['power_W'] and 0<f['raw_power_sum']<=record['requested_input_W']*(1+1e-9)
            assert abs(f['wavelength_vacuum_m']*1e9-d['wavelength_nm'])<1e-8
        with np.load(folder/'fields.npz') as arrays:
            f=read_zbf(d['downstream']['path']);assert np.array_equal(arrays['Ex'],f['Ex']) and np.array_equal(arrays['Ey'],f['Ey'])
        row={'case':folder.name,'wavelength_nm':d['wavelength_nm'],'polarization':d['polarization'],'grid':d['grid'],
             'OAP_power_W':d['upstream']['power_W'],'stop_power_W':d['stop']['stop_power_W'],'RF_power_W':d['downstream']['power_W'],
             'RF_field':summary_field(f),'OAP_edge8_fraction':d['upstream']['edge8_power_fraction'],
             'RF_edge8_fraction':d['downstream']['edge8_power_fraction'],'geometry_pass':True,'array_and_power_pass':True}
        rows.append(row);cases[(d['wavelength_nm'],d['polarization'],d['grid'])]=d
    grids=sorted(manifest['grids'])
    if len(grids)>=2:
        for wave in manifest['waves_nm']:
            for pol in manifest['polarizations']:
                for lo,hi in zip(grids[:-1],grids[1:]):
                    if (wave,pol,lo) not in cases or (wave,pol,hi) not in cases:continue
                    a=cases[wave,pol,lo];b=cases[wave,pol,hi]
                    value={'wavelength_nm':wave,'polarization':pol,'grids':[lo,hi]}
                    for stage in ('upstream','downstream'):
                        value[stage]=compare(read_zbf(a[stage]['path']),read_zbf(b[stage]['path']))
                    # New exploratory complex-field sampling criterion, not a
                    # replacement for the previous detected-spectrum 2e-5 gate.
                    value['field_sampling_diagnostic_pass']=bool(all(value[s]['complex_relative_L2_after_global_piston']<1e-3 and value[s]['total_power_relative_change']<1e-3 for s in ('upstream','downstream')))
                    pair.append(value)
    wanted=len(manifest['waves_nm'])*len(manifest['polarizations'])*len(grids)
    result={'native_completed_cases':len(rows),'requested_cases':wanted,'native_complete':len(rows)==wanted,
            'array_power_geometry_checks_pass':len(rows)==wanted,'cases':rows,'sampling_pairs':pair,
            'sampling_criterion':'Exploratory field relative complex L2 and total power change <1e-3; not the old spectral 2e-5 gate',
            'sampling_diagnostic_pass':bool(pair and len(pair)==len(manifest['waves_nm'])*len(manifest['polarizations'])*(len(grids)-1) and all(p['field_sampling_diagnostic_pass'] for p in pair)),
            'finite_EQ99X_source_ensemble_qualified':False,'fullband_or_inverse_recomputed':False,
            'geometry_fix_is_not_actual_apparatus_qualification':True}
    save(parent/'readback.json',result)
    state(stage='native_field_readback_complete',completed=result['native_complete'] and result['sampling_diagnostic_pass'],
          native_complete=result['native_complete'],geometry_pass=True,array_power_pass=result['array_power_geometry_checks_pass'],
          sampling_pass=result['sampling_diagnostic_pass'],readback=str(parent/'readback.json'),
          next_step='If sampling fails, preserve results and continue independent denser/native-window validation; do not lower criterion')
    print(json.dumps({'cases':len(rows),'sampling':pair,'sampling_pass':result['sampling_diagnostic_pass']},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);main(p.parse_args().run_id)
