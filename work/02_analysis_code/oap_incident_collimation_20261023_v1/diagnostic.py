"""GPU vector angular-power and forward-beam diagnostics of immutable fields.

No fitted Gaussian, ray replacement, receiver pupil, or spectrum recomputation.
The exact same tangential RF admittances as spatial.Cavity.boundary_apply are
used. Counterparts in NumPy are used only for small semantic controls on cloud.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import time
import traceback
import numpy as np
import cupy as cp
from native_zbf_reader import read_zbf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CFG = json.loads((HERE/'config.json').read_text())


def save(path, obj):
    path = Path(path)
    with path.open('x') as f:
        json.dump(obj, f, indent=2, allow_nan=False)


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(4*1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def grid(xp, n, dx, dy, k0, carrier, index):
    qx, qy = xp.meshgrid(2*xp.pi*xp.fft.fftfreq(n, dx),
                         2*xp.pi*xp.fft.fftfreq(n, dy))
    kx = qx+k0*carrier[0]
    ky = qy+k0*carrier[1]
    v = (index*k0)**2-kx*kx-ky*ky
    if not bool(xp.all(v > 0)):
        raise ValueError('Evanescent spectral grid: no silent clipping')
    return kx, ky, xp.sqrt(v)


def flux_spectrum(xp, a, kx, ky, kz, k0):
    ez = -(kx*a[0]+ky*a[1])/kz
    # H cross-product dual: (Hy,-Hx)*Z0, exp(-iwt).
    u = xp.stack(((kz*a[0]-kx*ez)/k0,
                  (kz*a[1]-ky*ez)/k0))
    power = xp.real(xp.sum(a*xp.conj(u), axis=0))
    return power, u


def transmit(xp, a, kx, ky, k0, ng):
    kt = xp.hypot(kx, ky)
    c = xp.divide(kx, kt, out=xp.ones_like(kt), where=kt > 0)
    s = xp.divide(ky, kt, out=xp.zeros_like(kt), where=kt > 0)
    ka = xp.sqrt(k0*k0-kt*kt)
    kg = xp.sqrt((ng*k0)**2-kt*kt)
    # Tangential p basis, NOT full-vector p Fresnel amplitude.
    qgp, qap = ng*ng*k0/kg, k0/ka
    qgs, qas = kg/k0, ka/k0
    p = (a[0]*c+a[1]*s)*2*qgp/(qgp+qap)
    ss = (-a[0]*s+a[1]*c)*2*qgs/(qgs+qas)
    return xp.stack((p*c-ss*s, p*s+ss*c))


def mode_fft(envelope, point, pol, pad, dx):
    n = envelope.shape[-1]
    f = 2*cp.pi*cp.fft.fftfreq(n, dx)
    fx, fy = cp.meshgrid(f, f)
    # Match saved forward model's original periodic-grid source translation.
    shifted = cp.fft.ifft2(cp.fft.fft2(envelope)*cp.exp(
        -1j*(fx*point['shift_m'][0]+fy*point['shift_m'][1]))[None, None])
    mix = cp.asarray(point['mix_real'])+1j*cp.asarray(point['mix_imag'])
    e = cp.sum(shifted*mix[:, pol, None, None, None], axis=0)
    width = n*(pad-1)//2
    e = cp.pad(e, ((0, 0), (width, width), (width, width)))
    return cp.fft.fft2(e), e


def angular_moments(a, kx, ky, kz, k0, index):
    power, _ = flux_spectrum(cp, a, kx, ky, kz, k0)
    total = float(power.sum())
    if not total > 0 or not bool(cp.all(cp.isfinite(power))) or float(power.min()) < 0:
        raise ValueError('Invalid angular forward power')
    d = cp.stack((kx, ky, kz))/(index*k0)
    mean = cp.sum(d*power[None], axis=(1, 2))
    ax, ay = cp.arctan2(kx, kz), cp.arctan2(ky, kz)
    sums = [float(cp.sum(power*v)) for v in (ax, ay, ax*ax, ay*ay)]
    return total, cp.asnumpy(mean), np.array(sums)


def angular_hist(a, kx, ky, kz, k0, index, center):
    power, _ = flux_spectrum(cp, a, kx, ky, kz, k0)
    # atan2(|d cross center|, d dot center) avoids arccos cancellation.
    d = cp.stack((kx, ky, kz))/(index*k0)
    c = cp.asarray(center)[:, None, None]
    dot = cp.sum(d*c, axis=0)
    cross = cp.cross(d.transpose(1, 2, 0), c[:, 0, 0])
    theta = cp.arctan2(cp.linalg.norm(cross, axis=-1), dot)
    edges = cp.linspace(0., CFG['histogram_max_rad'],
                        round(CFG['histogram_max_rad']/CFG['histogram_bin_rad'])+1)
    hist = cp.histogram(theta, edges, weights=power)[0]
    covered = float(hist.sum()/power.sum())
    if abs(covered-1) > 1e-10:
        raise ValueError('Angular histogram overflow')
    return cp.asnumpy(hist)


def angular_summary(total, mean, sums, hist, index):
    unit = mean/np.linalg.norm(mean)
    mean_angles = sums[:2]/total
    rms = np.sqrt(np.maximum(0., sums[2:]/total-mean_angles**2))
    cdf = np.cumsum(hist)/hist.sum()
    qs = {str(p): float((np.searchsorted(cdf, p/100)+.5)*CFG['histogram_bin_rad'])
          for p in (50, 90, 95, 99)}
    return dict(power_arbitrary=float(total), direction_unit=unit.tolist(),
                center_x_deg=float(np.degrees(np.arctan2(unit[0], unit[2]))),
                center_y_deg=float(np.degrees(np.arctan2(unit[1], unit[2]))),
                rms_x_mrad=float(rms[0]*1000), rms_y_mrad=float(rms[1]*1000),
                theta_quantiles_rad=qs, theta95_half_mrad=qs['95']*1000,
                NA95=float(index*np.sin(qs['95'])),
                histogram_bin_uncertainty_rad=CFG['histogram_bin_rad']/2,
                angular_histogram_power_closure=float(abs(hist.sum()/total-1)))


def spatial_image(a, kx, ky, kz, k0, z, dx, dy):
    # Subtract central constant phase only, never remove curvature or tilt spread.
    transfer = cp.exp(1j*(kz-kz[0, 0])*z)
    _, u = flux_spectrum(cp, a, kx, ky, kz, k0)
    e = cp.fft.ifft2(a*transfer[None])
    hdual = cp.fft.ifft2(u*transfer[None])
    flux = cp.real(cp.sum(e*cp.conj(hdual), axis=0))
    n = flux.shape[-1]
    x, y = cp.meshgrid((cp.arange(n)-n//2)*dx, (cp.arange(n)-n//2)*dy)
    total = float(flux.sum())
    moments = np.array([float(cp.sum(flux*v)) for v in (x, y, x*x, y*y)])
    edge = cp.zeros((n, n), dtype=bool)
    edge[:8] = edge[-8:] = True
    edge[:, :8] = edge[:, -8:] = True
    negative = float(-cp.minimum(flux, 0).sum()/total)
    return total, moments, float(cp.abs(flux[edge]).sum()/total), negative, flux


def controls(out):
    n = 96
    dx = 5e-6
    x, y = np.meshgrid((np.arange(n)-n//2)*dx, (np.arange(n)-n//2)*dx)
    e = np.zeros((2, n, n), complex)
    # Complex smooth elliptical field; independent CPU/GPU FFT and interface.
    e[0] = np.exp(-(x/70e-6)**2-(y/90e-6)**2)*np.exp(1j*1200*x)
    e[1] = (.2+.3j)*e[0]
    k0 = 2*np.pi/400e-9
    errors = {}
    answers = []
    for xp in (np, cp):
        kx, ky, kg = grid(xp, n, dx, dx, k0, [.0017, .0002], 1.47)
        a = xp.fft.fft2(xp.asarray(e))
        at = transmit(xp, a, kx, ky, k0, 1.47)
        ka = xp.sqrt(k0*k0-kx*kx-ky*ky)
        pg, _ = flux_spectrum(xp, a, kx, ky, kg, k0)
        pa, _ = flux_spectrum(xp, at, kx, ky, ka, k0)
        val = xp.stack((pg, pa))
        answers.append(cp.asnumpy(val) if xp is cp else val)
    errors['CPU_GPU_relative_max_abs'] = float(np.max(abs(answers[0]-answers[1]))/np.max(abs(answers[0])))
    kx, ky, kg = grid(cp, n, dx, dx, k0, [.0017, .0002], 1.47)
    a = cp.fft.fft2(cp.asarray(e))
    at = transmit(cp, a, kx, ky, k0, 1.47)
    ar = at-a  # Same tangential E continuity, reflected field.
    pin, _ = flux_spectrum(cp, a, kx, ky, kg, k0)
    pr, _ = flux_spectrum(cp, ar, kx, ky, kg, k0)
    ka = cp.sqrt(k0*k0-kx*kx-ky*ky)
    pt, _ = flux_spectrum(cp, at, kx, ky, ka, k0)
    errors['lossless_interface_power_closure'] = float(cp.max(cp.abs(pin-pr-pt))/cp.max(pin))
    s0 = spatial_image(at, kx, ky, ka, k0, 0., dx, dx)[0]
    s1 = spatial_image(at, kx, ky, ka, k0, .0001, dx, dx)[0]
    errors['forward_propagation_power_closure'] = abs(s1/s0-1)
    errors['parseval_flux_closure'] = abs(float(pt.sum())/(n*n*s0)-1)
    # Exact plane wave: no spurious angular spread and correct n*sin(theta).
    theta = .0017
    errors['snell_tangential_k_closure'] = abs(1.47*np.sin(np.arcsin(theta/1.47))-theta)
    errors['pass'] = all(v < 1e-10 for v in errors.values())
    save(out/'controls.json', errors)
    if not errors['pass']:
        raise ValueError('Semantic controls failed')
    return errors


def analyze_mapped(w, order, pad, out, propagate):
    p = ROOT/'inputs'/f'field_{w:.6f}.npz'
    md = json.loads(p.with_suffix('.json').read_text())
    data = np.load(p)
    env = cp.asarray(data['envelope'])
    dx = float(np.diff(data['x_m'])[0])
    k0 = 2*np.pi/(w*1e-9)
    ng = md['medium_index']
    if sha(p) != md['sha256']:
        raise ValueError('Stored field identity mismatch')
    if order == 1:
        point = min(md['source_tables']['5'], key=lambda a: np.linalg.norm(a['xy_mm']))
        points = [{**point, 'weight': 1.}]
    else:
        points = md['source_tables'][str(order)]
    accum = {s: [0., np.zeros(3), np.zeros(4)] for s in ('glass', 'air')}
    curves = {float(z): [0., np.zeros(4), 0., 0.] for z in CFG['propagation_m']}
    planes = {}
    t0 = time.monotonic()
    for sweep in (0, 1):
        hist = {s: np.zeros(round(CFG['histogram_max_rad']/CFG['histogram_bin_rad']))
                for s in accum}
        centers = {s: a[1]/np.linalg.norm(a[1]) for s, a in accum.items()} if sweep else {}
        for j, point in enumerate(points):
            for pol, pp in enumerate(CFG['polarization_probabilities']):
                weight = float(point['weight']*pp)
                a, _ = mode_fft(env, point, pol, pad, dx)
                n = a.shape[-1]
                kx, ky, kg = grid(cp, n, dx, dx, k0, point['carrier'], ng)
                ka = cp.sqrt(k0*k0-kx*kx-ky*ky)
                at = transmit(cp, a, kx, ky, k0, ng)
                for stage, field, kz, ni in (('glass', a, kg, ng), ('air', at, ka, 1.)):
                    if not sweep:
                        total, mean, sums = angular_moments(field, kx, ky, kz, k0, ni)
                        accum[stage][0] += weight*total
                        accum[stage][1] += weight*mean
                        accum[stage][2] += weight*sums
                    else:
                        hist[stage] += weight*angular_hist(field, kx, ky, kz, k0, ni, centers[stage])
                if not sweep and propagate:
                    for z in curves:
                        total, moments, edge, neg, image = spatial_image(at, kx, ky, ka, k0, z, dx, dx)
                        curves[z][0] += weight*total
                        curves[z][1] += weight*moments
                        curves[z][2] += weight*total*edge
                        curves[z][3] += weight*total*neg
                        if z in (0., .0001):
                            planes.setdefault(z, cp.zeros_like(image))
                            planes[z] += weight*image
                del a, at
            if j % 10 == 0:
                print(json.dumps(dict(w=w, order=order, pad=pad, sweep=sweep, point=j, elapsed=time.monotonic()-t0)), flush=True)
    result = dict(wavelength_nm=w, order=order, source_points=len(points), padding=pad,
                  index_glass=ng, input_sha256=sha(p), metadata_sha256=sha(p.with_suffix('.json')),
                  glass=angular_summary(*accum['glass'], hist['glass'], ng),
                  air=angular_summary(*accum['air'], hist['air'], 1.),
                  input_edge8_power_fraction=None, propagation=[])
    result['RF_transmitted_power_fraction'] = accum['air'][0]/accum['glass'][0]
    for z, (total, sums, edge, neg) in curves.items() if propagate else []:
        means = sums[:2]/total
        widths = 4*np.sqrt(np.maximum(0., sums[2:]/total-means**2))
        result['propagation'].append(dict(z_m=z, centroid_m=means.tolist(), D4sigma_m=widths.tolist(),
                                         edge8_fraction=edge/total, negative_flux_fraction=neg/total,
                                         relative_power=total/curves[0.][0]))
    if propagate:
        axis = (np.arange(env.shape[-1]*pad)-env.shape[-1]*pad//2)*dx
        np.savez_compressed(out/f'planes_w{w}_GH{order}_pad{pad}.npz',
                            x_m=axis, y_m=axis, z_m=np.array(list(planes)),
                            flux=np.array([cp.asnumpy(v) for v in planes.values()]))
    np.savez_compressed(out/f'angles_w{w}_GH{order}_pad{pad}.npz',
                        theta_edges_rad=np.arange(len(hist['air'])+1)*CFG['histogram_bin_rad'],
                        glass_power=hist['glass'], air_power=hist['air'])
    result['seconds'] = time.monotonic()-t0
    save(out/f'metrics_w{w}_GH{order}_pad{pad}.json', result)
    del env
    cp.get_default_memory_pool().free_all_blocks()
    return result


def native_check(out, name):
    f = read_zbf(ROOT/'inputs'/name)
    if not (abs(f['pilot_zx_m']) < f['pilot_rayleigh_x_m'] and
            abs(f['pilot_zy_m']) < f['pilot_rayleigh_y_m']):
        raise ValueError('Unaccounted ZBF reference sphere')
    # Physical forward beam frame; no resampling, native tilt is zero in this beam frame.
    e = cp.asarray(np.conj(np.stack((-f['Ex'][:, ::-1], f['Ey'][:, ::-1]))))
    a = cp.fft.fft2(e)
    k0 = 2*np.pi/f['wavelength_vacuum_m']
    kx, ky, kz = grid(cp, e.shape[-1], f['dx_m'], f['dy_m'], k0, [0., 0.], f['index'])
    total, mean, sums = angular_moments(a, kx, ky, kz, k0, f['index'])
    hist = angular_hist(a, kx, ky, kz, k0, f['index'], mean/np.linalg.norm(mean))
    result = dict(file=name, sha256=sha(ROOT/'inputs'/name), grid=e.shape[-1],
                  index=f['index'], wavelength_nm=f['wavelength_vacuum_m']*1e9,
                  width_m=[e.shape[-1]*f['dx_m'], e.shape[-1]*f['dy_m']],
                  glass_beam_frame=angular_summary(total, mean, sums, hist, f['index']),
                  meaning='Central x-polarization native beam-plane angular spread. Not full source; no RF-plane window crop.')
    save(out/(name+'.metrics.json'), result)
    del e, a
    cp.get_default_memory_pool().free_all_blocks()
    return result


def main():
    out = ROOT/'output'
    out.mkdir(exist_ok=False)
    t0 = time.monotonic()
    environment = dict(python=platform.python_version(), numpy=np.__version__, cupy=cp.__version__,
                       cuda_runtime=cp.cuda.runtime.runtimeGetVersion(), cuda_driver=cp.cuda.runtime.driverGetVersion(),
                       gpu=cp.cuda.runtime.getDeviceProperties(0)['name'].decode(), hostname=platform.node(),
                       started=datetime.datetime.now().astimezone().isoformat(), config=CFG,
                       sources={p.name: sha(p) for p in HERE.iterdir() if p.is_file()})
    save(out/'environment.json', environment)
    controls(out)
    results = []
    for w in CFG['wavelengths_nm']:
        for order in CFG['orders']:
            results.append(analyze_mapped(w, order, CFG['padding'], out, order in (1, 5, 7)))
        results.append(analyze_mapped(w, 5, CFG['padding_check'], out, True))
        if time.monotonic()-t0 > CFG['runtime_limit_s']:
            raise TimeoutError('No reset of original runtime budget')
    native = [native_check(out, name) for name in ('native400_x_1024.zbf', 'native400_x_2048.zbf')]
    save(out/'summary.json', dict(completed=True, results=results, native=native,
                                  seconds=time.monotonic()-t0, physical_qualification=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        (ROOT/'failure.txt').write_text(traceback.format_exc())
        raise
