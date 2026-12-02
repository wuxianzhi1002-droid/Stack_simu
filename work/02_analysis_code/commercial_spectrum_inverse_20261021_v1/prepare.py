"""Isolate observations/known calibration; preserve original algorithm methods by AST."""
import ast,json,shutil,tarfile
import numpy as np
from common import HERE,ROOT,OUT,sha,save
if __name__=='__main__':
    OUT.mkdir(exist_ok=False)
    old=ROOT/'work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5'
    source=old/'fullband_20261020_2158_utf8_collection/output/fullband_job_fullband_20261020_2158_utf8/fullband_GH5.npz'
    assert sha(source)=='3763abdf9e43d9d9c0146f10a1a63361fa51927e7fbe208a55bdfff952c92015'
    assert json.loads((old/'fullband_20261020_2158_utf8_readback.json').read_text())['array_readback_pass']
    data=OUT/'data';data.mkdir()
    with np.load(source,allow_pickle=False) as d:
        assert d['roi_spectra'].shape==(5,20001)
        np.savez_compressed(data/'observations.npz',wavelength_nm=d['wavelength_nm'],spectra=d['roi_spectra'])
        # Independent reference arm is known calibration, never sample power or sample Gram.
        np.savez_compressed(data/'reference_calibration.npz',reference_raw=d['raw_reference'])
    snapshot=old/'immutable_nodes_1718321_v2'
    instrument=json.loads((snapshot/'data/instrument.json').read_text())
    save(data/'instrument.json',{k:instrument[k] for k in ('sigma_nm','internal_step_nm','truncate_sigma','exposure_ratio')})
    shutil.copy2(snapshot/'data/instrument.npz',data/'instrument.npz')
    meta=json.loads((snapshot/'data/field_199.000000.json').read_text(encoding='utf-8'))
    known={'roi_um':200.,'centers_nm':[[0.,0.],[-250000.,0.],[250000.,0.],[0.,-250000.],[0.,250000.]],
           'planes':{k:{'R':meta['planes'][k]['R']} for k in ('8','10','13','15')},
           'reference_material':'Corning C79-80 nominal Sellmeier; transparent',
           'incidence':'Known wavelength-dependent central ray from exported nominal optical geometry',
           'inverse_model':'13-path TMM + local wedge + uniform circular ROI; no finite-source/pupil correction',
           'source_quadrature_converged':False}
    assert not set(known)&{'gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm','case','truth','film_nm'}
    save(data/'known.json',known)
    frozen=OUT/'frozen';frozen.mkdir()
    sources={'seven_backend.py':ROOT/'work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/seven_backend.py',
             'invert_blind.py':ROOT/'work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3/invert_blind.py',
             'interfaces.py':ROOT/'work/02_analysis_code/open_optics_validation_20261002/interfaces.py',
             'commercial_model.py':ROOT/'work/02_analysis_code/commercial_optical_train_cloud_20261020_v5/model.py',
             'cloud_runtime.py':ROOT/'work/02_analysis_code/commercial_optical_train_cloud_20261020_v5/cloud_runtime.py'}
    for name,path in sources.items():shutil.copy2(path,frozen/name)
    # Keep the original optimization control flow; replace its input/backend qualification only.
    tree=ast.parse(sources['invert_blind.py'].read_text(encoding='utf-8'))
    original_main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    tree.body=[n for n in tree.body if not (isinstance(n,ast.FunctionDef) and n.name=='qualify')]
    for node in tree.body:
        if isinstance(node,ast.ImportFrom) and node.module=='seven_backend':node.module='inverse_backend'
    tree.body.insert(0,ast.ImportFrom(module='qualification',names=[ast.alias(name='qualify')],level=0))
    text=ast.unparse(ast.fix_missing_locations(tree))+'\n'
    # The original sys.path historical sibling is unnecessary; don't import old generator modules.
    text='\n'.join(line for line in text.splitlines() if not line.startswith('sys.path.insert('))+'\n'
    text=text.replace("        result = differential_evolution(","        global_started = time.perf_counter()\n        result = differential_evolution(")
    text=text.replace("        save(out / 'global.json'", "        global_seconds = time.perf_counter() - global_started\n        save(out / 'global.json'")
    text=text.replace('        for i, start in enumerate(chosen):','        local_started = time.perf_counter()\n        for i, start in enumerate(chosen):')
    text=text.replace("        rows.sort(key=lambda r: r['RMSE'])", "        local_seconds = time.perf_counter() - local_started\n        rows.sort(key=lambda r: r['RMSE'])")
    text=text.replace("summary = dict(stage='completed',", "summary = dict(global_DE_seconds=global_seconds, local_fit_seconds=local_seconds, stage='completed',")
    # Verify the added statements have not changed optimizer options or core calls.
    portmain=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name=='main')
    def calls(node):
        return [ast.dump(n) for n in ast.walk(node) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ('differential_evolution','least_squares')]
    assert calls(original_main)==calls(portmain)
    with (HERE/'run_inverse.py').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    save(OUT/'input_and_algorithm_audit.json',{'pass':True,'source_spectrum_sha256':sha(source),
        'observations_keys':['wavelength_nm','spectra'],'unknown_parameters_not_in_solver_inputs':True,
        'sample_raw_or_Gram_not_supplied':True,'known_reference_channel_supplied':True,
        'original_optimizer_calls_AST_identical':True,'sources':{k:sha(v) for k,v in sources.items()},
        'seed':2026102101,'generations':40,'local_nfev':100,'source_quadrature_qualified':False})
    print('Isolated observations and known calibration prepared; no optical forward executed',flush=True)
