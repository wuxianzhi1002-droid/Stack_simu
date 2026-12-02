"""Read back native/packed inputs without claiming unexecuted GPU qualification.

Run only after native_initial.py and pack_fields.py --watch finish. This is
input verification/plotting, not a CPU production fallback.
"""
import argparse,ast,hashlib,json,platform,sys
from pathlib import Path
import numpy as np
from common import HERE,ROOT,CONFIG,sha,save

def main(output):
    output.mkdir(parents=True,exist_ok=False)
    result=ROOT/'work/04_results_and_datasets'/HERE.name
    native=result/'native_initial_01';packed=result/'packed_initial_01'
    series=json.loads((native/'series.json').read_text(encoding='utf-8'))
    manifest=json.loads((packed/'fields.json').read_text(encoding='utf-8'))
    if not series.get('exports_pass') or not manifest.get('completed'):raise ValueError('Native or packing incomplete')
    plan=json.loads((HERE/'initial_plan.json').read_text())
    waves=np.unique(np.r_[np.arange(199.,601.,5.),601.,200.,400.,600.,CONFIG['native_holdout_nm']])
    records=manifest['records']
    if set(waves)!=set(r['wavelength_nm'] for r in records) or len(records)!=93 or len(series['cases'])!=186:raise ValueError('Not all 93 wavelengths / 186 polarizations')
    checked=[];native_checked=[]
    for row in records:
        w=row['wavelength_nm'];file=packed/row['file'];meta=packed/f'field_{w:.6f}.json'
        if sha(file)!=row['sha256']:raise ValueError('Packed field changed')
        with np.load(file,allow_pickle=False) as data:
            e=data['envelope'];ax=data['x_m'];ay=data['y_m']
            if e.shape!=(2,2,512,512) or e.dtype!=np.complex128 or not np.isfinite(e).all():raise ValueError('Invalid field array')
            if not np.isfinite(ax).all() or not np.array_equal(ax,ay) or len(ax)!=512:raise ValueError('Invalid grid')
            energy=np.sum(abs(e)**2,axis=(1,2,3))*(ax[1]-ax[0])**2
            if not (energy>0).all():raise ValueError('Nonpositive incident field')
        if row['actual_API_position_error_mm']>1e-9 or row['actual_API_carrier_error']>1e-11:raise ValueError('Chief geometry differs from actual API')
        for order in (3,5,7):
            modes=row['source_tables'][str(order)];weights=np.array([p['weight'] for p in modes])
            if len(modes)!=order**2 or not (weights>0).all() or abs(weights.sum()-1)>1e-13:raise ValueError('Bad incoherent source weights')
            for point in modes:
                arrays=[point[k] for k in ('xy_mm','shift_m','carrier','mix_real','mix_imag')]
                if not all(np.isfinite(np.asarray(a)).all() for a in arrays):raise ValueError('Nonfinite source input')
        for beam in row['native_beams']:
            if sha(beam['path'])!=beam['sha256']:raise ValueError('Original native RF field changed')
            native_checked.append(beam)
        checked.append({'wavelength_nm':w,'file':row['file'],'sha256':sha(file),'metadata':meta.name,
                        'metadata_sha256':sha(meta),'field_energy_proxy':energy.tolist(),
                        'position_error_mm':row['actual_API_position_error_mm'],'carrier_error':row['actual_API_carrier_error']})
    source_hashes={}
    for path in HERE.iterdir():
        if path.is_file() and path.suffix in ('.py','.json','.sbatch','.ps1'):
            if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8'))
            source_hashes[path.name]=sha(path)
    deployment=json.loads((result/'smoke_deployment.json').read_text())
    for name,origin in deployment['origins'].items():
        if sha(origin)!=deployment['files'][name]:raise ValueError('Frozen smoke input changed')
    with np.load(result/'instrument_01/instrument.npz',allow_pickle=False) as instrument:
        axis=instrument['axis_nm'];expected=np.linspace(200.,600.,20001)
        if not np.allclose(axis,expected,rtol=0,atol=1e-12):raise ValueError('Output instrument axis changed')
        instrument_shapes={k:list(instrument[k].shape) for k in instrument.files}
    with np.load(result/'cpu_smoke_01/reference.npz',allow_pickle=False) as reference:
        if not all(np.isfinite(reference[k]).all() for k in reference.files):raise ValueError('CPU reference invalid')
        ratios=reference['ratio'].tolist()
    report={'input_preparation_pass':True,'actual_POP_wavelengths':len(checked),'actual_polarized_POP_cases':len(series['cases']),
            'native_RF_hashes_rechecked':len(native_checked),'packed_field_shape':[2,2,512,512],'records':checked,
            'code_sha256':source_hashes,'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,
            'instrument_shapes':instrument_shapes,'CPU_reference_GH3_400nm_ratio':ratios,
            'GPU_smoke_executed':False,'fullband_generated':False,'finite_source_convergence_pass':False,
            'exact_off_axis_POP_validation_complete':False,'actual_apparatus_qualified':False,
            'transport_boundary':'Finite source uses local shift-invariant diffraction proxy. Config text checked separately denotes intended validation, NOT an executed off-axis POP check.',
            'compute_blocker':'Public partitions reject AssocMaxSubmitJobLimit (association MaxSubmit=0); HP account/partition invalid. No real job was submitted.',
            'authority':'No waiting for real parameters; engineering approximations approved. Compute route remains separate from missing physical parameters.'}
    save(output/'preparation_audit.json',report)
    save(output/'all_fields_manifest.json',{'records':checked,'orders':[3,5],
         'note':'Exact-input forward calculation only; no inverse initial values. All nodes still require compute.'})
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,3,figsize=(11,3.8),constrained_layout=True)
    for ax,w in zip(axes,(200.,400.,600.)):
        with np.load(packed/f'field_{w:.6f}.npz') as d:
            intensity=.5*np.sum(abs(d['envelope'])**2,axis=(0,1));xy=d['x_m']*1e3
        im=ax.imshow(intensity,origin='lower',extent=[xy[0],xy[-1],xy[0],xy[-1]],cmap='magma')
        ax.set(title=f'{w:g} nm: center-mode basis',xlabel='RF x (mm)',ylabel='RF y (mm)');fig.colorbar(im,ax=ax,label='Relative intensity')
    fig.savefig(output/'native_center_RF_fields.png',dpi=180);plt.close(fig)
    print(json.dumps({k:v for k,v in report.items() if k not in ('records','code_sha256')},indent=2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    main(p.parse_args().output)
