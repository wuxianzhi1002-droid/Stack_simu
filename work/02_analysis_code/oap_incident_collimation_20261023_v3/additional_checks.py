"""Independent analytic Gaussian/plane-wave controls on cloud, after production.

Does not edit the frozen production script or overwrite its output folder.
"""
import json
import time
from pathlib import Path
import numpy as np
import cupy as cp
import diagnostic as d

out = d.ROOT/'additional_checks.json'
assert not out.exists()
start = time.monotonic()
n = 256
dx = 2e-6
axis = (cp.arange(n)-n//2)*dx
x, y = cp.meshgrid(axis, axis)
wx, wy = 50e-6, 64e-6
k0 = 2*np.pi/400e-9
field = cp.zeros((2, n, n), dtype=cp.complex128)
field[0] = cp.exp(-(x/wx)**2-(y/wy)**2)
a = cp.fft.fft2(field)
kx, ky, kz = d.grid(cp, n, dx, dx, k0, [0., 0.], 1.)
records = []
for z in (0., .01):
    power, sums, edge, negative, _ = d.spatial_image(a, kx, ky, kz, k0, z, dx, dx)
    widths = 4*np.sqrt(sums[2:]/power-(sums[:2]/power)**2)
    expected = 2*np.array([wx, wy])*np.sqrt(1+(2*z/(k0*np.array([wx, wy])**2))**2)
    records.append(dict(z_m=z, D4sigma_m=widths.tolist(), analytic_paraxial_D4sigma_m=expected.tolist(),
                        relative_difference=(widths/expected-1).tolist(), edge8_fraction=edge,
                        negative_flux_fraction=negative))
total, mean, sums = d.angular_moments(a, kx, ky, kz, k0, 1.)
rms = np.sqrt(sums[2:]/total-(sums[:2]/total)**2)
expected_rms = 1/(k0*np.array([wx, wy]))
# A carrier-only plane wave has a single populated spectral bin and zero spread.
plane = cp.zeros_like(a)
plane[0, 0, 0] = 1.
kxp, kyp, kzp = d.grid(cp, n, dx, dx, k0, [.0017, -.0003], 1.47)
pt, pm, ps = d.angular_moments(plane, kxp, kyp, kzp, k0, 1.47)
plane_rms = np.sqrt(np.maximum(0., ps[2:]/pt-(ps[:2]/pt)**2))
plane_hist = d.angular_hist(plane, kxp, kyp, kzp, k0, 1.47, pm/np.linalg.norm(pm))
plane_theta_bin = int(np.flatnonzero(plane_hist)[0])
max_gaussian = max(abs(v) for r in records for v in r['relative_difference'])
result = dict(analytic_Gaussian=records, angular_rms_rad=rms.tolist(),
              analytic_paraxial_rms_rad=expected_rms.tolist(),
              angular_rms_relative_difference=(rms/expected_rms-1).tolist(),
              plane_wave_rms_rad=plane_rms.tolist(), plane_wave_angular_bin=plane_theta_bin,
              pass_controls=bool(max_gaussian < 1e-4 and np.max(abs(rms/expected_rms-1)) < 1e-4
                                 and np.max(plane_rms) < 1e-10 and plane_theta_bin == 0),
              seconds=time.monotonic()-start,
              limitation='Analytic Gaussian is a software control only; never fitted to the actual OAP field.')
d.save(out, result)
if not result['pass_controls']:
    raise ValueError('Independent analytic control failed')
print(json.dumps(result), flush=True)
