"""Physical multimode/design comparison, exact per-mode cache, one Slurm GPU.

Frozen pilot equations/ports are read-only dependencies. CPU constructs GH
metadata and handles I/O only; propagation, coherent and incoherent powers use
CuPy. A three-wavelength comparison is not a physical fullband/ILS result.
"""
from pathlib import Path
import argparse
import gc
import hashlib
import importlib.util
import json
import os
import sys
import time
import numpy as np

HERE = Path(__file__).resolve().parent
PILOT = Path('/data/run01/scxl838/system_realism_stage2_gpu_pilot_20261019_v2/code')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(obj, stream, indent=2, allow_nan=False)


def state(path, obj):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(obj, indent=2, allow_nan=False), encoding='utf-8')
    temp.replace(path)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(',', ':'))


def points(config, order, source_points):
    if order == 0:
        return [dict(source_point_id='center', source_xy_m=[0.0, 0.0], source_probability=1.0)]
    return source_points(order, config['source_fwhm_um_xy'])


def mode_input(config, base, case, design, wave, source_xy, pol, direction):
    return dict(run_configuration=config, frozen_pilot_configuration=base, case=case,
                values=base['cases'][case], design=design, wavelength_nm=float(wave),
                source_xy_m=source_xy, polarization=pol, direction=direction,
                source_probability_in_field=False, materials='original_nominal_user_waiver_not_identity_validation')


def cache_key(inputs):
    # Weights/order are in group metadata, not in each mode's physical field.
    return hashlib.sha256(canonical(inputs).encode()).hexdigest()


def evaluate(b, pilot, transform, config, base, case, design, wave, point, pol):
    from power_contract import FixedReceiver, raw_sample_power
    from receiver_port import raw_receiver
    from incident_port import ideal_imaged_aperture_port, attach_port
    from mode_tables import ideal_direction
    xp = b.xp
    direction = ideal_direction(point['source_xy_m'], design['focal_length_mm'],
                                config['relay_magnification'], config['chief_direction_deg_xy'])
    inputs = mode_input(config, base, case, design, wave, point['source_xy_m'], pol, direction)
    c = pilot.cavity(b, base['cases'][case], wave, direction['legacy_theta_deg_xy'], base)
    aperture = xp.sqrt(b.eq.circle_weights(c.x, c.y, design['stop_diameter_mm']*0.5e-3, sub=8))
    port = ideal_imaged_aperture_port(xp, c, pol, aperture,
                                    plane_wave_flux_density=config['relative_pre_aperture_plane_flux_density'])
    attach_port(xp, c, port)
    receiver = FixedReceiver((float(np.sin(np.deg2rad(.1))), 0.), base['spatial']['na'])
    response = raw_receiver(xp, transform, b.eq.disk, c, c.paths(returns=12), receiver,
                            synchronize=b.synchronize, **pilot.options(base))
    carrier = xp.exp(1j*xp.arange(13)*c.phi).astype(xp.complex128)
    sample = raw_sample_power(xp, response, carrier)
    if not bool(xp.all(xp.isfinite(sample))) or bool(xp.any(sample < 0)):
        raise ValueError('Nonfinite/negative physical sample power; not clipped')
    arrays = dict(raw_gram=b.host(response.path_gram), reference=b.host(response.reference_flux),
                  sample=b.host(sample), carrier=b.host(carrier),
                  post_stop_input_flux=np.asarray(float(xp.sum(aperture**2)*c.dx**2) *
                                                  config['relative_pre_aperture_plane_flux_density']))
    b.synchronize()
    del c, aperture, port, response, carrier, sample
    gc.collect(); xp.get_default_memory_pool().free_all_blocks()
    return inputs, arrays


def load_or_compute(b, pilot, transform, config, base, out, case, design, wave, point, pol, budget_end):
    from mode_tables import ideal_direction
    direction = ideal_direction(point['source_xy_m'], design['focal_length_mm'],
                                config['relay_magnification'], config['chief_direction_deg_xy'])
    inputs = mode_input(config, base, case, design, wave, point['source_xy_m'], pol, direction)
    key = cache_key(inputs)
    directory = out/'mode_cache'/key
    npz, meta = directory/'response.npz', directory/'result.json'
    if meta.exists():
        saved = json.loads(meta.read_text())
        assert saved['key'] == key and sha(npz) == saved['npz_sha256']
        assert canonical(json.loads((directory/'inputs.json').read_text())) == canonical(inputs)
        with np.load(npz, allow_pickle=False) as archive:
            return {name:archive[name] for name in archive.files}, key, False
    if time.monotonic() >= budget_end:
        return None, key, False
    if directory.exists():
        raise RuntimeError('Incomplete mode cache; preserve and investigate before continuation: '+key)
    directory.mkdir()
    save(directory/'inputs.json', inputs)
    start = time.monotonic()
    actual, arrays = evaluate(b, pilot, transform, config, base, case, design, wave, point, pol)
    assert canonical(actual) == canonical(inputs)
    with npz.open('xb') as stream:
        np.savez_compressed(stream, **arrays)
    save(meta, dict(key=key, npz_sha256=sha(npz), inputs_sha256=sha(directory/'inputs.json'),
                    elapsed_seconds=time.monotonic()-start, job_id=os.environ['SLURM_JOB_ID']))
    return arrays, key, True


def control(b, pilot, transform, config, base, out):
    """Same +1sigma modes as the actual six-point pilot, not a new smoke-only job."""
    target = out/'frozen_pilot_control.json'
    if target.exists():
        result = json.loads(target.read_text()); assert result['passed']; return
    sigma = np.asarray(config['source_fwhm_um_xy'])*1e-6/(2*np.sqrt(2*np.log(2)))
    point = dict(source_xy_m=sigma.tolist())
    reference = PILOT.parent/'output/interior_A_200nm.npz'
    errors = []
    with np.load(reference, allow_pickle=False) as expected:
        for pol in (0, 1):
            _, arrays = evaluate(b, pilot, transform, config, base, 'interior_A', config['designs'][0], 200., point, pol)
            scale = max(float(np.max(expected[f'pol{pol}_reference_flux'])), np.finfo(float).tiny)
            error = max(float(np.max(np.abs(arrays['sample']-expected[f'pol{pol}_raw_sample'])))/scale,
                        float(np.max(np.abs(arrays['reference']-expected[f'pol{pol}_reference_flux'])))/scale)
            errors.append(error)
    assert max(errors) <= config['closure_max_abs'], errors
    save(target, dict(passed=True, maximum_relative_error=max(errors),
                     frozen_reference_sha256=sha(reference), scope='actual_unchanged_RF_mode_physical_forward'))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args(); out = args.output
    assert os.environ.get('SLURM_JOB_ID'), 'Physical evaluation is compute-node only'
    config = json.loads((HERE/'config.json').read_text())
    assert sha(PILOT/'config.json') == config['base_pilot_config_sha256']
    base = json.loads((PILOT/'config.json').read_text())
    out.mkdir(parents=True, exist_ok=True); (out/'mode_cache').mkdir(exist_ok=True); (out/'groups').mkdir(exist_ok=True)
    frozen = out/'configuration.json'
    if frozen.exists():
        assert canonical(json.loads(frozen.read_text())) == canonical(config)
    else:
        save(frozen, config)
    job = os.environ['SLURM_JOB_ID']; started = time.monotonic()
    save(out/f'started_{job}.json', dict(job_id=job, config_sha256=sha(HERE/'config.json')))
    try:
        sys.path.insert(0, str(PILOT))
        spec = importlib.util.spec_from_file_location('frozen_pilot_for_modes', PILOT/'pilot.py')
        pilot = importlib.util.module_from_spec(spec); spec.loader.exec_module(pilot)
        b, _, transform, runtime = pilot.initialize(base)
        from mode_tables import source_points
        from power_contract import ModalPowerSum
        save(out/f'runtime_{job}.json', runtime)
        control(b, pilot, transform, config, base, out)
        budget_end = started + config['time_budget_seconds']
        completed, new_modes, cache_hits, limited = [], 0, 0, False
        for order in config['orders']:
            for design in config['designs']:
                for wave in config['wavelengths_nm']:
                    for case in config['cases']:
                        label = f'{case}_{design["id"]}_{wave:g}nm_q{order}'
                        group_path = out/'groups'/(label+'.json')
                        if group_path.exists():
                            completed.append(json.loads(group_path.read_text())); continue
                        modes, totals, stop_power = [], ModalPowerSum(b.xp, (5,)), 0.
                        for point in points(config, order, source_points):
                            for pol in (0, 1):
                                arrays, key, fresh = load_or_compute(b, pilot, transform, config, base, out,
                                    case, design, wave, point, pol, budget_end)
                                if arrays is None:
                                    limited = True; break
                                weight = point['source_probability']*.5
                                totals.add(b.xp.asarray(arrays['sample']), b.xp.asarray(arrays['reference']), weight)
                                stop_power += weight*float(arrays['post_stop_input_flux'])
                                modes.append(dict(cache_key=key, weight=weight, source_xy_m=point['source_xy_m'], polarization=pol))
                                new_modes += int(fresh); cache_hits += int(not fresh)
                                state(out/'progress.json', dict(job_id=job, group=label, modes_done=len(modes),
                                    modes_required=2*(1 if order==0 else order**2), completed_groups=len(completed),
                                    new_modes_this_job=new_modes, cache_hits=cache_hits))
                            if limited: break
                        if limited: break
                        ratio = b.host(totals.ratio())
                        result = dict(group=label, case=case, design=design, wavelength_nm=wave, order=order,
                            modes=modes, sum_probability=totals.weight_sum, sample=b.host(totals.sample).tolist(),
                            reference=b.host(totals.reference).tolist(), ratio=ratio.tolist(),
                            relative_post_stop_flux=stop_power, instrument_applied=False,
                            relative_powers_not_absolute_source_collection=True, fullband_qualified=False)
                        if order != 0:
                            center = json.loads((out/'groups'/f'{case}_{design["id"]}_{wave:g}nm_q0.json').read_text())
                            result['extended_minus_point_ratio'] = (ratio-np.asarray(center['ratio'])).tolist()
                        if order in (5, 7, 9):
                            prior_order = {5:3, 7:5, 9:7}[order]
                            prior = json.loads((out/'groups'/f'{case}_{design["id"]}_{wave:g}nm_q{prior_order}.json').read_text())
                            delta = float(np.max(np.abs(ratio-np.asarray(prior['ratio']))))
                            result.update(previous_order=prior_order, mode_delta_max_abs=delta,
                                          sampled_mode_step_passed=delta <= config['mode_quadrature_max_abs'])
                        if order == 9:
                            seven = json.loads((out/'groups'/f'{case}_{design["id"]}_{wave:g}nm_q7.json').read_text())
                            result['sampled_mode_converged'] = result['sampled_mode_step_passed'] and seven['sampled_mode_step_passed']
                            if not result['sampled_mode_converged']:
                                result['failure_reason'] = 'GH mode integral underresolved at registered orders; threshold unchanged'
                        save(group_path, result); completed.append(result)
                        print(json.dumps({key:value for key,value in result.items() if key!='modes'}), flush=True)
                        del totals
                    if limited: break
                if limited: break
            if limited: break
        total_groups = len(config['orders'])*len(config['designs'])*len(config['wavelengths_nm'])*len(config['cases'])
        summary = dict(job_id=job, completed_groups=len(completed), total_groups=total_groups,
            budget_limited=limited, all_groups_completed=len(completed)==total_groups,
            new_modes_this_job=new_modes, cache_hits=cache_hits, elapsed_seconds=time.monotonic()-started,
            failed_sampled_convergence=[row['group'] for row in completed if row.get('sampled_mode_converged') is False],
            fullband_qualified=False, real_OAP_validated=False, production_release=False)
        save(out/f'chunk_{job}.json', summary); state(out/'continuation.json', summary)
        print(json.dumps(summary), flush=True)
    except Exception as exc:
        save(out/f'failure_{job}.json', dict(job_id=job, type=type(exc).__name__, message=str(exc),
                                         elapsed_seconds=time.monotonic()-started))
        raise


if __name__ == '__main__':
    main()
