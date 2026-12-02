"""Local exact-input/device/provenance audit; no GPU and no new submission."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODE = ROOT / 'work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v2'
RESULTS = ROOT / 'work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v2'
EXPECTED_SHA = '6d866415ce0671b926766cfb10867afab9ef65308c30fbe3bb6a083ac80cbeb7'
EXPECTED_MANIFEST = '4b0f8d616890c706f6fe0a14ade5141ae89dc89d55ed4fb01c42c2692fd21e6d'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--snapshot', type=Path, required=True)
    args = parser.parse_args()
    snapshot = args.snapshot.resolve()
    assert snapshot == (RESULTS / 'unpacked_20261019_192725').resolve()
    target = snapshot / 'delivery_audit.json'
    assert not target.exists(), 'Do not overwrite a completed readback audit'
    archive = RESULTS / 'full_archive_1714087_20261019_192725.tar'
    assert sha(archive) == EXPECTED_SHA and archive.stat().st_size == 307200
    manifest_path = RESULTS / 'deployment_manifest.json'
    assert sha(manifest_path) == EXPECTED_MANIFEST
    manifest = read(manifest_path)
    assert len(manifest['files']) == 14
    for name, expected in manifest['files'].items():
        assert sha(ROOT / manifest['local_origins'][name]) == expected
    config = read(CODE / 'config.json')
    output = snapshot / 'output'
    report, runtime, readback = (read(output / 'pilot_report.json'), read(output / 'runtime.json'),
                                 read(snapshot / 'pilot_readback.json'))
    assert report['job_id'] == readback['job_id'] == '1714087'
    assert report['passed'] and readback['pilot_readback_passed'] and len(report['rows']) == 6
    assert runtime['availability']['visible_devices'] == 1
    expected_points = {(case, wave) for case in config['cases'] for wave in config['wavelengths_nm']}
    assert {(row['case'], row['wavelength_nm']) for row in report['rows']} == expected_points
    evidence = {str(manifest_path.relative_to(ROOT)):sha(manifest_path)}
    for row in report['rows']:
        stem = f"{row['case']}_{row['wavelength_nm']:g}nm"
        path = output / (stem + '.inputs.json')
        exact = read(path)
        assert exact['case'] == row['case'] and type(exact['wavelength_nm']) is float
        assert exact['wavelength_nm'] == row['wavelength_nm']
        assert canonical(exact['values']) == canonical(config['cases'][row['case']])
        assert canonical(exact['configuration']) == canonical(config), 'Changed value or JSON field type'
        assert exact['materials'] == 'original nominal; user waiver not identity validation'
        assert sha(path) == row['inputs_sha256']
        assert sha(output / (stem + '.npz')) == row['npz_sha256']
        evidence[str(path.relative_to(snapshot))] = sha(path)
    assert config['spatial']['grid'] == 3072
    assert (config['spatial']['pupil_radial'], config['spatial']['pupil_azimuthal']) == (512, 2048)
    assert (config['spatial']['roi_radial'], config['spatial']['roi_azimuthal']) == (96, 384)
    before = read(output / 'device_before_profile_1714087.json')
    module = read(output / 'device_after_module_1714087.json')
    venv = read(output / 'device_venv_1714087.json')
    for probe in [before, module, venv]:
        assert probe['job_id'] == '1714087' and probe['hostname'] == 'wqd10nah11g1'
        assert probe['overrides_device_visibility'] is False and probe['physical_model_executed'] is False
        assert probe['environment'] == before['environment']
    for probe in [module, venv]:
        assert probe['passed'] and probe['visible_devices'] == 1
        assert probe['gpu_name'] == runtime['availability']['device_name'] == 'NVIDIA GeForce RTX 5090'
    for path in [output/'runtime.json', output/'pilot_report.json', snapshot/'pilot_readback.json',
                 output/'device_before_profile_1714087.json', output/'device_after_module_1714087.json',
                 output/'device_venv_1714087.json', output/'environment_1714087.txt',
                 snapshot/'stage2_1714087.out', snapshot/'stage2_1714087.err']:
        assert path.is_file()
        evidence[str(path.relative_to(snapshot))] = sha(path)
    assert all(report[key] is False for key in
               ['fullband_qualified', 'mode_convergence_passed', 'real_OAP_validated', 'production_release'])
    result = dict(job_id='1714087', delivery_audit_passed=True, exact_configuration_and_types_passed=True,
                  device_provenance_passed=True, visible_devices=1, processed=6, passed=6,
                  gpu_name=runtime['availability']['device_name'], archive_sha256=EXPECTED_SHA,
                  manifest_sha256=EXPECTED_MANIFEST, evidence_sha256=evidence,
                  max_legacy_gram_abs=max(row['legacy_gram_max_abs'] for row in report['rows']),
                  max_legacy_ratio_abs=max(row['legacy_ratio_max_abs'] for row in report['rows']),
                  detector_controls=runtime['detector_controls'], pilot_wall_seconds=report['wall_seconds'],
                  GPU_peak_memory_bytes=report['GPU_peak_memory_bytes'],
                  GPU_pool_bytes_at_end=report['GPU_pool_bytes_at_end'],
                  CPU_GPU_optimizer_speedup_claimed=False, fullband_qualified=False,
                  mode_convergence_passed=False, real_OAP_validated=False, production_release=False,
                  source_sha256=sha(Path(__file__)), python=sys.version, platform=platform.platform(),
                  cwd=str(ROOT), random_seed=None)
    with target.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
    print(json.dumps({key: value for key, value in result.items() if key != 'evidence_sha256'}, indent=2))


if __name__ == '__main__':
    main()
