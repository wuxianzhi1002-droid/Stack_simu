"""Slurm-only CuPy three-wave phase-2 pilot; no blind inversion or production.

Legacy CPU equations and v5 are read-only dependencies. Each mode uses one
fresh cavity at its own carrier, with an independently fixed receiving axis.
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
from detector_port import RawDetector

HERE = Path(__file__).resolve().parent
OLD = Path('/data/run01/scxl838/system_realism_stage01_20261017_v2')
V5 = Path('/data/run01/scxl838/system_realism_nominal_qualification_20261019_v5/code')
SNAPSHOT = OLD/'frozen_snapshot'


def save(path, obj):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(obj, stream, indent=2, allow_nan=False)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def initialize(config):
    if not os.environ.get('SLURM_JOB_ID'):
        raise RuntimeError('Physical evaluation is Slurm compute-node only')
    for directory in [SNAPSHOT/'work/02_analysis_code/multi_roi_gpu_20261010',
                      SNAPSHOT/'work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012', V5, HERE]:
        sys.path.insert(0, str(directory))
    spec = importlib.util.spec_from_file_location('frozen_v5_audit_for_stage2', V5/'audit.py')
    audit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(audit)
    base = json.loads((SNAPSHOT/'work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/baseline_manifest.json').read_text())['configuration']
    base.update(dict(zip(['gap_um', 'beta_x_deg', 'beta_y_deg', 'hsq_nm', 'pss_nm', 'soc_nm', 'tio2_nm'],
                         config['cases']['interior_A'])))
    b = audit.backend(base)
    from source_bridge import build_equations, verify_sources, availability
    import cufinufft
    ref_eq = build_equations(b.xp, cufinufft, gpu=True)
    # Bound independent transform rows without changing any original point.
    transform = b.eq.disk.__globals__['finufft']
    ref_eq.gram_many.__globals__['finufft'] = transform
    return b, ref_eq, transform, dict(availability=availability(), frozen_sources=verify_sources(),
                                    read_only_baseline_configuration=base,
                                    v5_streaming_closure=b.streaming_closure,
                                    transform_batch_closure=b.transform_batch_closure)


def cavity(b, case, wavelength, theta, config):
    p = config['spatial']
    return b.eq.Cavity(wavelength, n=p['grid'], side_m=p['window_mm']*1e-3,
                       beta_deg=case[1:3], theta_deg=theta,
                       parameters_nm=b.xp.asarray([case[0]*1000, *case[3:]], dtype=b.xp.float64),
                       beam_diameter_m=p['beam_mm']*1e-3, beam_profile=p['profile'])


def options(config):
    p = config['spatial']
    return dict(pupil_radial=p['pupil_radial'], pupil_azimuthal=p['pupil_azimuthal'],
                roi_radial=p['roi_radial'], roi_azimuthal=p['roi_azimuthal'],
                roi_diameter_m=p['roi_um']*1e-6, roi_centers_m=p['roi_centers_m'],
                focus_depth_m=p['focus_um']*1e-6)


def detector_controls(b):
    xp = b.xp
    raw = RawDetector(b)
    # These are synthetic dense spectra, not a three-point ILS interpolation.
    t = xp.linspace(0., 1., len(b.internal), dtype=xp.float64)
    signal = xp.stack([.2+.05*xp.sin((i+1)*t*20.) for i in range(5)])
    unit_reference = xp.ones_like(signal)
    old = b.response(signal)
    new = raw.ratio(signal, unit_reference)
    closure = float(xp.max(xp.abs(new-old)))
    reference_closure = float(xp.max(xp.abs(raw.apply(unit_reference)-b.reference[None]))) / max(1., float(xp.max(xp.abs(b.reference))))
    nonuniform_reference = .5+xp.broadcast_to(t[None], signal.shape)
    summed_then_filtered = raw.ratio(signal, nonuniform_reference)
    assert bool(xp.all(xp.isfinite(summed_then_filtered)))
    assert max(closure, reference_closure) <= 1e-9
    return dict(unit_reference_legacy_closure_max_abs=closure,
                reference_linear_operator_relative=reference_closure,
                nonuniform_reference_finite=True,
                fullband_physical_simulation=False)


def point(b, ref_eq, transform, config, name, values, wavelength, out):
    from power_contract import FixedReceiver, ModalPowerSum, raw_sample_power
    from receiver_port import raw_receiver
    from incident_port import legacy_port, ideal_imaged_aperture_port, attach_port
    from mode_tables import ideal_direction
    xp = b.xp
    label = f'{name}_{wavelength:g}nm'
    inputs = dict(case=name, values=values, wavelength_nm=wavelength, configuration=config,
                  materials='original nominal; user waiver not identity validation')
    save(out/(label+'.inputs.json'), inputs)
    receiver = FixedReceiver((float(np.sin(np.deg2rad(.1))), 0.), config['spatial']['na'])
    opt = options(config)
    start = time.perf_counter()
    c = cavity(b, values, wavelength, (.1, 0.), config)
    legacy_original = c.incident.copy()
    attach_port(xp, c, legacy_port(xp, c))
    assert bool(xp.array_equal(c.incident, legacy_original))
    del legacy_original
    response = raw_receiver(xp, transform, b.eq.disk, c, c.paths(returns=12), receiver,
                            synchronize=b.synchronize, **opt)
    # Original storage-heavy receiver is used only for the explicit legacy gate.
    original_paths = xp.stack(list(c.paths(returns=12)))
    old_normalized = ref_eq.gram_many(c, original_paths, receiver.na, **opt)
    del original_paths
    tested = response.path_gram/response.reference_flux[:, None, None]
    error = float(xp.max(xp.abs(tested-old_normalized)))
    carrier = xp.exp(1j*xp.arange(13)*c.phi).astype(xp.complex128)
    legacy_power = raw_sample_power(xp, response, carrier)
    old_ratio = xp.einsum('i,rij,j->r', carrier, old_normalized, carrier.conj()).real
    ratio_error = float(xp.max(xp.abs(legacy_power/response.reference_flux-old_ratio)))
    if max(error, ratio_error) > config['gates']['closure_max_abs']:
        raise ValueError(f'Legacy receiver/phase closure failed: {error}, {ratio_error}')
    arrays = dict(legacy_raw_gram=b.host(response.path_gram),
                  legacy_original_normalized_gram=b.host(old_normalized), legacy_carrier=b.host(carrier),
                  legacy_reference_flux=b.host(response.reference_flux),
                  legacy_raw_sample=b.host(legacy_power), legacy_ratio=b.host(old_ratio))
    del c, response, tested, old_normalized, carrier, legacy_power, old_ratio
    gc.collect(); xp.get_default_memory_pool().free_all_blocks()
    source = config['single_source_control']
    sigma = np.asarray(source['source_fwhm_um_xy'])*1e-6/(2*np.sqrt(2*np.log(2)))
    source_xy = sigma*np.asarray(source['source_xy_sigma'])
    direction = ideal_direction(source_xy, source['focal_length_mm'], source['relay_magnification'],
                                source['chief_direction_deg_xy'])
    totals = ModalPowerSum(xp, (5,))
    modes = []
    for pol, weight in enumerate(source['polarization_probabilities']):
        c = cavity(b, values, wavelength, direction['legacy_theta_deg_xy'], config)
        aperture = xp.sqrt(b.eq.circle_weights(c.x, c.y, .5e-3, sub=8))
        port = ideal_imaged_aperture_port(xp, c, pol, aperture,
                                         plane_wave_flux_density=source['plane_wave_flux_density'])
        attach_port(xp, c, port)
        response = raw_receiver(xp, transform, b.eq.disk, c, c.paths(returns=12), receiver,
                                synchronize=b.synchronize, **opt)
        carrier = xp.exp(1j*xp.arange(13)*c.phi).astype(xp.complex128)
        sample = raw_sample_power(xp, response, carrier)
        totals.add(sample, response.reference_flux, weight)
        arrays.update({f'pol{pol}_raw_gram': b.host(response.path_gram),
                       f'pol{pol}_raw_sample': b.host(sample),
                       f'pol{pol}_reference_flux': b.host(response.reference_flux),
                       f'pol{pol}_carrier': b.host(carrier)})
        modes.append(dict(polarization=pol, weight=weight, medium_index=float(c.nr),
                          phi=float(c.phi), incident_port_kind=port.kind,
                          amplitude_convention=port.amplitude_convention))
        del c, aperture, port, response, carrier, sample
        gc.collect(); xp.get_default_memory_pool().free_all_blocks()
    arrays.update(sample_total=b.host(totals.sample), reference_total=b.host(totals.reference),
                  off_axis_ratio=b.host(totals.ratio()), wavelength_nm=np.asarray(wavelength))
    if not all(np.isfinite(a).all() for a in arrays.values()):
        raise ValueError('Nonfinite saved pilot arrays')
    npz = out/(label+'.npz')
    with npz.open('xb') as stream:
        np.savez_compressed(stream, **arrays)
    b.synchronize()
    result = dict(case=name, wavelength_nm=wavelength, passed=True,
                  legacy_gram_max_abs=error, legacy_ratio_max_abs=ratio_error,
                  source_xy_m=source_xy.tolist(), provisional_ideal_direction=direction,
                  receiver_direction_cosines_xy=receiver.direction_cosines_xy,
                  modes=modes, elapsed_seconds=time.perf_counter()-start,
                  npz_sha256=sha(npz), inputs_sha256=sha(out/(label+'.inputs.json')),
                  fullband_qualified=False, spatial_or_mode_convergence_passed=False,
                  real_OAP_validated=False, production_release=False)
    save(out/(label+'.json'), result)
    print(json.dumps(result), flush=True)
    del totals, arrays
    gc.collect(); xp.get_default_memory_pool().free_all_blocks()
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    config = json.loads((HERE/'config.json').read_text(encoding='utf-8'))
    args.output.mkdir(parents=True, exist_ok=True)
    if (args.output/'pilot_started.json').exists():
        raise RuntimeError('Existing pilot invocation: do not overwrite or rerun blindly')
    save(args.output/'pilot_started.json', dict(job_id=os.environ.get('SLURM_JOB_ID'),
         config_sha256=sha(HERE/'config.json'), config=config))
    started = time.perf_counter()
    try:
        b, ref_eq, transform, runtime = initialize(config)
        runtime['detector_controls'] = detector_controls(b)
        save(args.output/'runtime.json', runtime)
        rows = []
        for name, values in config['cases'].items():
            for wavelength in config['wavelengths_nm']:
                rows.append(point(b, ref_eq, transform, config, name, values, wavelength, args.output))
        report = dict(job_id=os.environ['SLURM_JOB_ID'], rows=rows, passed=True,
                      wall_seconds=time.perf_counter()-started,
                      GPU_pool_bytes_at_end=b.xp.get_default_memory_pool().total_bytes(),
                      GPU_peak_memory_bytes=None,
                      scope=config['scope'], numerical_gate_scope='three wavelengths, effective ideal RF port only',
                      fullband_qualified=False, mode_convergence_passed=False,
                      real_OAP_validated=False, production_release=False)
        save(args.output/'pilot_report.json', report)
    except Exception as exc:
        save(args.output/'failure.json', dict(type=type(exc).__name__, message=str(exc),
             job_id=os.environ.get('SLURM_JOB_ID'), elapsed_seconds=time.perf_counter()-started))
        raise


if __name__ == '__main__':
    main()
