"""Freeze this one-time check's local code, small inputs and explicit gate result.

No optical computation, deletion, automatic retry, remote job or scheduled task.
Requires all declared native runs and independent readbacks to have finished.
"""
import datetime,json,shutil,sys
from pathlib import Path
from common import HERE,OUT,SOURCE,ROOT,save,sha,state
from native_fields import READER,OLD

def read(relative):return json.loads((OUT/relative).read_text(encoding='utf-8'))

if __name__=='__main__':
    output=OUT/'delivery_01';output.mkdir(exist_ok=False)
    for p in HERE.glob('*.py'):compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
    names=['all_segments_03/all_segments.json','fields_06_readback/readback.json',
           'artifact_audit_06/artifact_audit.json','artifact_audit_07/artifact_audit.json',
           'comparison_actual_spacing_07/comparison.json','native_layout_03/layout_report.json',
           'reference_invariance_01/invariance.json']
    reports={name:read(name) for name in names}
    geometry=reports[names[0]];fields=reports[names[1]];cross=reports[names[4]]
    assert geometry['passed'] and geometry['source_unchanged']
    assert fields['native_complete'] and fields['array_power_geometry_checks_pass']
    assert reports[names[2]]['passed'] and reports[names[3]]['passed']
    assert reports[names[5]]['passed'] and reports[names[6]]['all_physical_ray_invariance_pass']
    for run in ('fields_06','fields_07'):
        m=read(run+'/manifest.json');r=read(run+'/run_summary.json')
        assert r['stage']=='completed' and r['all_native_cases_complete']
        assert all(sha(HERE/k)==v for k,v in m['code_sha256'].items()),(run,'source changed')
    assert sha(SOURCE)=='474342c7ad8d40765c2a6a9944b04012007ed3107b66b57bd354a8505b7a7034'
    frozen=output/'frozen_sources';frozen.mkdir();copied=[]
    allow=list(HERE.glob('*.py'))+[SOURCE,READER,READER.parent/'connect_probe.py',OLD/'zbf_stop.py',
        Path('D:/Users/wuxianzhi/Documents/Zemax/Glasscat/CORNING.AGF'),
        Path('D:/Users/wuxianzhi/Documents/Zemax/Glasscat/CORNING.BGF')]
    for p in allow:
        target=frozen/('original_nominal.zmx' if p==SOURCE else p.name)
        assert not target.exists();shutil.copy2(p,target)
        copied.append({'source':str(p),'saved':str(target),'sha256':sha(target)})
    install=Path('D:/Program Files/Ansys Zemax OpticStudio 2024 R1.00')
    binary_hashes={str(install/n):sha(install/n) for n in ('OpticStudio.exe','ZOSAPI.dll','ZOSAPI_Interfaces.dll','ZOSAPI_NetHelper.dll')}
    sampling=bool(fields['sampling_diagnostic_pass'] and cross['full_field_sampling_gate'])
    summary={'time':datetime.datetime.now().astimezone().isoformat(),
             'one_time_check_started':'2026-10-21T06:15:19+08:00','one_time_check_finished':True,
             'geometry_all_successive_surfaces_pass':True,'native_array_power_hash_pass':True,
             'native_baseline_cases':12,'native_actual_spacing_control_cases':1,
             'field_sampling_pass':sampling,'controlled_field_qualification_pass':sampling,
             'finite_EQ99X_source_ensemble_qualified':False,'fullband_or_inverse_recomputed':False,
             'final_native_model':str(OUT/'geometry_05/real_reflection.zmx'),
             'final_native_model_sha256':sha(OUT/'geometry_05/real_reflection.zmx'),
             'final_native_layout_model':str(OUT/'native_layout_03/corrected_scientific_model.zmx'),
             'reports':{name:sha(OUT/name) for name in names},'frozen_sources':copied,
             'installed_native_binary_sha256':binary_hashes,'metadata_python':sys.version,
             'source_focus_preserved':True,'physical_D1mm_aperture_preserved':True,
             'old_models_and_failed_runs_preserved':True,'no_future_automation_created':True,
             'next_step':'Sampling failure is retained; no production/fullband release. Further native per-surface propagation/window/aperture studies need a new frozen run, not looser criteria.'}
    save(output/'delivery_manifest.json',summary)
    state(stage='validation_passed' if sampling else 'validation_not_passed',completed=sampling,
          one_time_check_finished=True,geometry_pass=True,array_power_hash_pass=True,sampling_pass=sampling,
          final_model=summary['final_native_model'],delivery_manifest=str(output/'delivery_manifest.json'),
          next_step=summary['next_step'])
    print({'geometry':True,'arrays_power':True,'sampling':sampling,'delivery':str(output/'delivery_manifest.json')},flush=True)
