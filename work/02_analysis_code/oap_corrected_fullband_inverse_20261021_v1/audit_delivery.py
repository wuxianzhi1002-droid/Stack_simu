"""Read complete native/packed/output artifacts and freeze small local sources.

No optical computation, no environment copying, and no remote restart.
"""
import argparse, ast, json, shutil, sys
from pathlib import Path
import numpy as np
from common import HERE, ROOT, OUT, MODEL, MODEL_SHA, sha, save, now
from native_zbf_reader import read_zbf

def main(name):
    target=OUT/name;target.mkdir(exist_ok=False)
    series=json.loads((OUT/'native_run01/series.json').read_text(encoding='utf-8'))
    pack=json.loads((OUT/'pack_run01/pack_state.json').read_text(encoding='utf-8'))
    assert series['exports_pass'] and len(series['cases'])==186 and len(series['waves_nm'])==93
    assert pack['completed'] and len(pack['records'])==93
    assert sha(MODEL)==MODEL_SHA==series['model_sha256']
    for n,h in series['local_source_hashes'].items():assert sha(HERE/n)==h
    deployment=json.loads((OUT/'deployment_01.json').read_text(encoding='utf-8'))
    for n,h in deployment['files'].items():
        p=OUT/'bundle'/n;assert sha(p)==h
        if n.startswith('code/'):assert sha(HERE/Path(n).name)==h
    beams={};maximum_wavelength_error=0.;reused=0
    for case in series['cases']:
        assert case['model_sha256']==MODEL_SHA
        reused+=bool(case['reused_exact_final_model_native_case'])
        for record in (case['upstream'],case['downstream']['final']):
            p=Path(record['path']);assert sha(p)==record['sha256']
            z=read_zbf(p);assert z['Ex'].shape==z['Ey'].shape==(1024,1024)
            power_in=record['input_W'] if 'input_W' in record else record['requested_input_W']
            assert 0<z['raw_power_sum']<=power_in*(1+1e-9)
            assert np.isclose(z['raw_power_sum'],record['power_W'],rtol=1e-13,atol=1e-14)
            e=abs(z['wavelength_vacuum_m']*1e9-case['wavelength_nm']);maximum_wavelength_error=max(maximum_wavelength_error,e)
            assert e<1e-7
            beams[str(p)]={'sha256':record['sha256'],'power_W':z['raw_power_sum'],'shape':[1024,1024]}
    assert reused==6
    packed={};alias=[];position=[];carrier=[]
    for row in pack['records']:
        p=OUT/'data'/row['file'];m=OUT/'data'/row['metadata']
        assert sha(p)==row['sha256'] and sha(m)==row['metadata_sha256']
        md=json.loads(m.read_text(encoding='utf-8'))
        assert md['native_source_config_sha256']==sha(HERE/'config.json')
        with np.load(p,allow_pickle=False) as z:
            assert z['envelope'].shape==(2,2,512,512) and z['envelope'].dtype==np.complex128
            assert all(np.isfinite(z[n]).all() for n in z.files)
        alias.extend(q['unsupported_alias_energy_fraction'] for q in md['mapping_checks'])
        position.append(md['actual_API_position_error_mm']);carrier.append(md['actual_API_carrier_error'])
        packed[row['file']]=row['sha256']
    assert max(position)<1e-9 and max(carrier)<1e-11
    small=target/'source_snapshot';small.mkdir();source_map={}
    for p in sorted(HERE.iterdir()):
        if p.is_file() and p.suffix in ('.py','.json','.sh'):
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            q=small/p.name;shutil.copy2(p,q);source_map[str(p)]={'copy':str(q.relative_to(target)),'sha256':sha(q)}
    dependencies=[MODEL,
        ROOT/'work/02_analysis_code/zemax_pop_validation_20261019_v1/zbf_reader.py',
        ROOT/'work/02_analysis_code/zemax_pop_validation_20261019_v1/connect_probe.py',
        ROOT/'work/02_analysis_code/commercial_optical_train_fullband_20261020_v1/zbf_stop.py',
        OUT/'data/instrument.json',OUT/'authorization.json',OUT/'port_audit.json',OUT/'mapping_environment.json']
    dep=target/'small_dependencies';dep.mkdir()
    for i,p in enumerate(dependencies):
        q=dep/(f'{i:02}_'+p.name);shutil.copy2(p,q);source_map[str(p)]={'copy':str(q.relative_to(target)),'sha256':sha(q)}
    inventory={str(p.relative_to(OUT)):sha(p) for p in sorted((OUT/'native_run01').rglob('*')) if p.is_file()}
    save(target/'native_files.json',inventory)
    result={'time':now(),'native_cases':186,'native_waves':93,'reused_exact_final_model_cases':reused,
            'native_ZBF_count':len(beams),'native_arrays_finite_and_power_pass':True,
            'maximum_wavelength_error_nm':maximum_wavelength_error,'beams':beams,
            'packed_fields':packed,'position_error_max_mm':max(position),'carrier_error_max':max(carrier),
            'mapping_unsupported_alias_energy_fraction_max':max(alias),
            'mapping_alias_is_diagnostic_not_convergence_proof':True,
            'frozen_deployment_sources_unchanged':True,'native_sources_unchanged':True,
            'small_sources':source_map,'native_file_inventory_sha256':sha(target/'native_files.json'),
            'engineering_complex_L2_limit':.03,'original_sampling_pass':False,'window_convergence_pass':False,
            'full_offaxis_POP_frame_qualified':False,'actual_apparatus_qualified':False,
            'runtime':{'python':sys.version,'numpy':np.__version__},'code':{'path':str(Path(__file__)),'sha256':sha(Path(__file__))}}
    save(target/'delivery_manifest.json',result)
    print(json.dumps({k:result[k] for k in ('native_cases','native_waves','native_ZBF_count','position_error_max_mm','carrier_error_max','mapping_unsupported_alias_energy_fraction_max')},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--name',default='delivery_01');main(p.parse_args().name)
