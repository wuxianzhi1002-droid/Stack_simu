"""Unqualified fixed-axis/raw-flux adapter derived from v5 streaming equations.

Explicit dependencies are injected; this module does NOT install/monkeypatch
anything, alter the active v5, build illumination fields or run a GPU job.
CPU finite-sum contract controls do not replace frozen GPU/old-field regression.
"""
from itertools import chain
from power_contract import RawModeResponse


def raw_receiver(xp, transform, disk, c, fields, receiver, *,
                 pupil_radial=128, pupil_azimuthal=512,
                 roi_radial=12, roi_azimuthal=48, roi_diameter_m=200e-6,
                 roi_centers_m=((0., 0.),), focus_depth_m=0., synchronize=lambda: None):
    """Preserve all path cross terms and incident reference before normalization.

    fields must be a sized, lazy iterable of physical RF-port Ex/Ey paths.
    c.incident is the per-mode reference on the SAME plane/grid/field scale.
    receiver.center_k is independent of c.kcentral. Units/sign/admittance and
    air-equivalent focus convention match the pinned continuous receiver.
    """
    centers = xp.asarray(roi_centers_m, dtype=xp.float64)
    if centers.ndim != 2 or centers.shape[1] != 2 or not len(centers):
        raise ValueError('Expected nonempty ROI centers')
    if not bool(xp.all(xp.isfinite(centers))):
        raise ValueError('Nonfinite ROI centers')
    number = len(fields) + 1
    if number < 2:
        raise ValueError('At least one physical path required')
    ax, ay = receiver.center_k(float(c.k))
    phase = xp.exp(-1j * (ax * c.x + ay * c.y))
    qx, qy, qw = disk(c.k * receiver.na, pupil_radial, pupil_azimuthal)
    scale = c.side
    source_x = xp.ascontiguousarray(c.x.ravel() / scale)
    source_y = xp.ascontiguousarray(c.y.ravel() / scale)
    sx, sy = xp.ascontiguousarray(qx * scale), xp.ascontiguousarray(qy * scale)
    kx, ky = qx + ax, qy + ay
    kz_squared = (c.k * c.nr) ** 2 - kx ** 2 - ky ** 2
    air_kz_squared = c.k ** 2 - kx ** 2 - ky ** 2
    if bool(xp.min(kz_squared) <= 0) or bool(xp.min(air_kz_squared) <= 0):
        raise ValueError('Receiver requires propagating components')
    kz = xp.sqrt(kz_squared)
    defocus = xp.exp(-1j * (xp.sqrt(air_kz_squared) - c.k) * focus_depth_m)
    x, y, weight = disk(roi_diameter_m / 2, roi_radial, roi_azimuthal)
    points = len(x)
    x = xp.ascontiguousarray((x[None, :] + centers[:, 0, None]).ravel() / scale)
    y = xp.ascontiguousarray((y[None, :] + centers[:, 1, None]).ravel() / scale)
    e = xp.empty((number, 2, len(centers), points), dtype=xp.complex128)
    u = xp.empty_like(e)
    count = 0
    for j, field in enumerate(chain(iter(fields), (c.incident,))):
        if field.dtype != xp.complex128 or field.shape != (2,) + c.x.shape:
            raise ValueError('Expected complex128 RF-port tangential Ex/Ey')
        if not bool(xp.all(xp.isfinite(field))):
            raise ValueError('Nonfinite RF-port field')
        coeff = xp.ascontiguousarray((field * phase[None]).reshape(2, -1))
        spectra = transform.nufft2d3(source_x, source_y, coeff, sx, sy,
                                    isign=-1, eps=1e-12, nthreads=2).reshape(2, -1) * c.dx ** 2
        del coeff, field
        spectra *= defocus
        ez = (kx * spectra[0] + ky * spectra[1]) / kz
        dual = xp.stack(((kz * spectra[0] + kx * ez) / c.k,
                         (kz * spectra[1] + ky * ez) / c.k))
        coefficients = xp.concatenate((spectra, dual), axis=0)
        coefficients *= qw[None] / (2 * xp.pi) ** 2
        image = transform.nufft2d3(sx, sy, xp.ascontiguousarray(coefficients), x, y,
                                   isign=1, eps=1e-12, nthreads=2).reshape(4, len(centers), points)
        e[j], u[j] = image[:2], image[2:]
        del spectra, ez, dual, coefficients, image
        count += 1
        synchronize()
    if count != number:
        raise ValueError('Lazy path length mismatch')
    cross = xp.einsum('icrq,jcrq,q->rij', e, u.conj(), weight)
    flux = (cross + cross.conj().transpose(0, 2, 1)) / 2
    ref = flux[:, -1, -1].real.copy()
    gram = flux[:, :-1, :-1].copy()
    if not bool(xp.all(xp.isfinite(flux))) or bool(xp.any(ref < 0)):
        raise ValueError('Nonfinite raw flux or negative reference')
    return RawModeResponse(gram, ref)
