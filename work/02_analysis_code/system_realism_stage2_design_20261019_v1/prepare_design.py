"""Validate and freeze a design/task manifest; never runs an optical model or submits jobs."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def validate(c):
    assert c['status'] == 'design_only_not_GPU_qualified'
    s, a, r, g = c['source'], c['illumination'], c['receiver'], c['gates']
    assert len(s['fwhm_um_xy']) == 2 and all(v > 0 for v in s['fwhm_um_xy'])
    assert s['quadrature_orders_per_axis'] == [3, 5, 7, 9]
    assert a['anchor_focal_length_mm'] in a['focal_length_mm_candidates']
    assert a['anchor_stop_diameter_mm'] in a['stop_diameter_mm_candidates']
    assert all(v > 0 for v in a['focal_length_mm_candidates'] + a['stop_diameter_mm_candidates'])
    assert a['relay_magnification'] > 0 and len(a['chief_direction_deg_xy']) == 2
    assert a['absolute_photons_available'] is False
    assert r['object_na'] == 0.0125 and len(r['roi_center_offsets_um']) == 5
    assert r['roi_diameter_um'] == 200.0
    assert g['closure_max_abs'] == 1e-9 and g['fullband_discretization_max_abs'] == 2e-5
    assert g['do_not_average_per_mode_normalized_ratios']
    assert g['single_scientific_job_at_a_time'] and g['do_not_modify_active_v5']
    spectral = c['spectral_contract']
    assert (spectral['reported_start_nm'], spectral['reported_stop_nm'], spectral['reported_step_nm']) == (200., 600., .02)
    assert spectral['points_per_channel'] == 20001 and spectral['channels'] == 5


def cases(c):
    a = c['illumination']
    f0, d0 = a['anchor_focal_length_mm'], a['anchor_stop_diameter_mm']
    pairs = [(f0, d0)]
    pairs += [(f, d0) for f in a['focal_length_mm_candidates'] if f != f0]
    pairs += [(f0, d) for d in a['stop_diameter_mm_candidates'] if d != d0]
    return [dict(id=f'f{f:g}_D{d:g}', focal_length_mm=f, stop_diameter_mm=d,
                 relay_magnification=a['relay_magnification']) for f, d in pairs]


def evidence():
    records = [
        ('v3_A_pupil_roi', ROOT / 'work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v3/unpacked_20261019_021312/local_verification/readback.json'),
        ('v5_latest_fullband', ROOT / 'work/04_results_and_datasets/system_realism_nominal_qualification_20261019_v5/unpacked_20261019_095503/local_verification/readback.json')]
    rows = []
    for label, path in records:
        data = json.loads(path.read_text(encoding='utf-8'))
        tasks = [row['task'] for row in data['rows'] if row['passed']]
        rows.append(dict(label=label, path=str(path.relative_to(ROOT)),
                         sha256=hashlib.sha256(path.read_bytes()).hexdigest(), passed_tasks=tasks,
                         stage0_release=data.get('stage0_release', False)))
    qualified = {t for row in rows for t in row['passed_tasks']}
    assert all(case + ':' + variant in qualified for case in ['interior_A', 'zero_tilt']
               for variant in ['pupil', 'roi', 'window', 'returns', 'instrument'])
    return rows


def build(c):
    validate(c)
    return dict(version=c['version'], status='DESIGN_PREPARED_NOT_SIMULATED',
                design_cases=cases(c), exploratory_pilot_cases=['interior_A', 'zero_tilt'],
                mode_sequence=[dict(order=n, source_points=n*n, orthogonal_polarization_modes=2*n*n)
                               for n in c['source']['quadrature_orders_per_axis']],
                execution_sequence=[
                    'disabled_new_illumination_exact_old_port_regression',
                    'single_off_axis_source_direction_phase_transverse_polarization_power_controls',
                    'finite_aperture_propagation_grid_and_window_controls',
                    'same_Gaussian_source_3x3_5x5_7x7_9x9_power_sum_convergence',
                    'anchor_then_four_single_factor_design_comparisons',
                    'full_200_600nm_5x20001_plus_17_holdouts',
                    'two_point_blind_inverse_only_after_new_numerical_gates'],
                field_adapter_contract=dict(
                    input='explicit_RF_z0_Ex_Ey_per_mode',
                    preserve_receiver_axis=True,
                    preserve_phase_reference=True,
                    preserve_intra_mode_cavity_path_interference=True,
                    aggregate_raw_sample_reference_separately=True,
                    legacy_normalized_Gram_requires_restoring_each_mode_incident_ROI_flux=True),
                nonnegotiable_gates=c['gates'], measured_runtime_seconds=None,
                GPU_executed=False, source_coherence_measured=False, real_OAP_validated=False,
                fullband_qualified=False, production_release=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    c = json.loads((HERE / 'design.json').read_text(encoding='utf-8'))
    manifest = build(c)
    manifest['baseline_evidence'] = evidence()
    manifest['source_files'] = {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
                                for f in [HERE / 'design.json', HERE / 'prepare_design.py', HERE / 'test_design.py']}
    manifest['local_preparation_environment'] = dict(python=sys.version, platform=platform.platform())
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'design_manifest.json').write_text(json.dumps(manifest, indent=2, allow_nan=False), encoding='utf-8')
    print(json.dumps(dict(status=manifest['status'], design_cases=len(manifest['design_cases']),
                         GPU_executed=False, production_release=False), indent=2))


if __name__ == '__main__':
    main()
