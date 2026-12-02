"""Independent wider RF-plane mapping and denser finite-source diagnostics.

No new POP, no Gaussian wavefront fit, no new optical elements. GPU NUFFT
translates the frozen exact meridional mapping equation; a cloud CPU control
and the previously saved complex array both verify this translation first.
"""
import copy
import datetime
import json
from pathlib import Path
import time
import types
import numpy as np
import cupy as cp
import cufinufft
import diagnostic as d
from field_map import register, read_zbf
from geometry import source_table


def mapped(row, side, count):
    f = read_zbf(row['downstream']['final']['path'])
    w = row['wavelength_nm']
    nr = f['index']
    direction = np.array(row['chief'][7:10])
    center = np.array(row['downstream']['beam_center_local_mm'])*1e-3
    if not abs(f['pilot_zx_m']) < f['pilot_rayleigh_x_m'] or not abs(f['pilot_zy_m']) < f['pilot_rayleigh_y_m']:
        raise ValueError('Unaccounted ZBF reference sphere')
    e = cp.asarray(np.conj(np.stack((f['Ex'], f['Ey']))))*np.sqrt(2*376.730313668/(nr*f['dx_m']*f['dy_m']))
    native = e.shape[-1]
    k0 = 2*np.pi/(w*1e-9)
    kx, ky, kz = d.grid(cp, native, f['dx_m'], f['dy_m'], k0, [0, 0], nr)
    a = cp.fft.fft2(e)/native**2*cp.exp(-1j*(kx*f['x_m'][0]+ky*f['y_m'][0]))[None]
    az = -(kx*a[0]+ky*a[1])/kz
    ar = cp.stack((direction[2]*a[0]+direction[0]*az, a[1]))
    qx, qy = direction[2]*kx+direction[0]*kz, ky
    dx = side/count
    outside = (abs(qx*dx) >= np.pi)|(abs(qy*dx) >= np.pi)
    loss = float(cp.sum(abs(ar[:, outside])**2)/cp.sum(abs(ar)**2))
    ar[:, outside] = 0
    ar *= cp.exp(-1j*(qx*center[0]+qy*center[1]))[None]
    plan = cufinufft.Plan(1, (count, count), n_trans=2, eps=1e-12, isign=1, dtype='complex128')
    plan.setpts(cp.ascontiguousarray((qy*dx).ravel()), cp.ascontiguousarray((qx*dx).ravel()))
    result = plan.execute(cp.ascontiguousarray(ar.reshape(2, -1)))
    cp.cuda.Stream.null.synchronize()
    if not bool(cp.all(cp.isfinite(result))):
        raise ValueError('Nonfinite mapped field')
    return result, dict(unsupported_alias_energy_fraction=loss, native_sha256=d.sha(row['downstream']['final']['path']),
                        native_power_W=f['raw_power_sum'], input_grid=native, RF_grid=count, RF_side_m=side)


def row_for(w, pol, md):
    a = md['mapping_checks'][0]
    return dict(wavelength_nm=w, chief=[0.]*7+a['beam_axis_in_RF'],
                downstream=dict(final=dict(path=str(d.ROOT/'native'/f'w{w}_{pol}.zbf')),
                                beam_center_local_mm=(np.array(a['beam_center_RF_m'])*1000).tolist()))


def mapping_control(out):
    md = json.loads((d.ROOT/'seed/field_400.000000.json').read_text())
    row = row_for(400, 'x', md)
    cpu, _ = register(row, types.SimpleNamespace(n=512, dx=.0016/512, nr=md['medium_index'], w=400.))
    gpu, _ = mapped(row, .0016, 512)
    ga = cp.asnumpy(gpu)
    relative = float(np.linalg.norm(ga-cpu)/np.linalg.norm(cpu))
    peak = float(np.max(abs(ga-cpu))/np.max(abs(cpu)))
    saved = np.load(d.ROOT/'seed/field_400.000000.npz')
    x, y = np.meshgrid(saved['x_m'], saved['y_m'])
    old = saved['envelope'][0]*np.exp(1j*2*np.pi/400e-9*(md['carrier'][0]*x+md['carrier'][1]*y))[None]
    prior = float(np.linalg.norm(ga-old)/np.linalg.norm(old))
    record = dict(CPU_GPU_complex_relative_L2=relative, CPU_GPU_relative_peak_abs=peak,
                  frozen_saved_field_relative_L2=prior,
                  pass_controls=bool(max(relative, peak, prior) < 1e-8),
                  no_alignment_or_fit=True, normalization='Same physical array, no global piston removal')
    d.save(out/'mapping_controls.json', record)
    if not record['pass_controls']:
        raise ValueError('Wider-map CPU/GPU semantic control failed')


def main():
    start = time.monotonic()
    out = d.ROOT/'output'
    out.mkdir(exist_ok=False)
    d.controls(out)
    mapping_control(out)
    env = dict(started=datetime.datetime.now().astimezone().isoformat(), cupy=cp.__version__,
               numpy=np.__version__, cufinufft=cufinufft.__version__, config=d.CFG,
               hostname=__import__('platform').node(), python=__import__('platform').python_version(),
               sources={p.name:d.sha(p) for p in d.HERE.iterdir() if p.is_file()})
    d.save(out/'environment.json', env)
    results = []
    for w in d.CFG['wavelengths_nm']:
        md = json.loads((d.ROOT/f'seed/field_{w:.6f}.json').read_text())
        side, count = .0032, 1024
        axis = (cp.arange(count)-count//2)*side/count
        x, y = cp.meshgrid(axis, axis)
        fields, checks = [], []
        for pol in ('x', 'y'):
            e, check = mapped(row_for(w, pol, md), side, count)
            e *= cp.exp(-1j*2*cp.pi/(w*1e-9)*(md['carrier'][0]*x+md['carrier'][1]*y))[None]
            fields.append(cp.asnumpy(e))
            checks.append(check)
        target = d.ROOT/f'inputs/field_{w:.6f}.npz'
        np.savez_compressed(target, envelope=np.array(fields), x_m=cp.asnumpy(axis), y_m=cp.asnumpy(axis),
                            wavelength_nm=w, central_carrier=md['carrier'], medium_index=md['medium_index'])
        # Immutable deterministic source-input preparation: same frozen ray/Jones
        # routine and same Gaussian distribution, only quadrature order increased.
        _, tables = source_table(w, md['planes'], [3, 5, 7, 11, 15, 21], [100., 180.])
        table_error = max(abs(a['carrier'][j]-b['carrier'][j]) for a, b in zip(tables['5'], md['source_tables']['5']) for j in (0, 1))
        if table_error > 1e-12:
            raise ValueError('Frozen finite-source metadata reconstruction mismatch')
        new = copy.deepcopy(md)
        new.update(sha256=d.sha(target), source_tables=tables, mapping_checks=checks,
                   RF_window_m=side, RF_grid=count, seed_metadata_sha256=d.sha(d.ROOT/f'seed/field_{w:.6f}.json'),
                   metadata_reconstruction_carrier_max_abs=table_error)
        d.save(target.with_suffix('.json'), new)
        del fields, e, x, y
        cp.get_default_memory_pool().free_all_blocks()
        orders = d.CFG['orders']+([21] if w == 200 else [])
        for order in orders:
            results.append(d.analyze_mapped(w, order, 2, out, order in (5, 15, 21)))
            if time.monotonic()-start > 3000:
                raise TimeoutError('Original fixed runtime budget')
    d.save(out/'summary.json', dict(completed=True, results=results, seconds=time.monotonic()-start,
                                   fullband_unchanged=True, physical_qualification=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        (d.ROOT/'failure.txt').write_text(__import__('traceback').format_exc())
        raise
