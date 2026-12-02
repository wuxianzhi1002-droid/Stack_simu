"""Continuous circular-pupil quadrature, SI units and exp(-i omega t).

The sampled RF-port field is a finite-window midpoint representation. We do
NOT claim to restore fields lost outside that window. Quadrature integrates
the pupil disk in polar coordinates rather than changing its physical NA.
"""
import numpy as np
import finufft
from numpy.polynomial.legendre import leggauss


def disk(radius, radial, azimuthal):
    t, w = leggauss(radial)
    r = (t + 1) * radius / 2
    rw = w * radius / 2 * r
    angle = (np.arange(azimuthal) + .5) * 2 * np.pi / azimuthal
    x = (r[:, None] * np.cos(angle)).ravel()
    y = (r[:, None] * np.sin(angle)).ravel()
    weight = np.repeat(rw * 2 * np.pi / azimuthal, azimuthal)
    return x, y, weight


def gram(cavity, paths, na, pupil_radial=128, pupil_azimuthal=512,
         roi_radial=12, roi_azimuthal=48, roi_diameter_m=200e-6,
         roi_center_m=(0., 0.), focus_depth_m=0.):
    return gram_many(cavity, paths, na, pupil_radial, pupil_azimuthal,
                     roi_radial, roi_azimuthal, roi_diameter_m,
                     [roi_center_m], focus_depth_m)[0]


def gram_many(cavity, paths, na, pupil_radial=128, pupil_azimuthal=512,
              roi_radial=12, roi_azimuthal=48, roi_diameter_m=200e-6,
              roi_centers_m=((0., 0.),), focus_depth_m=0.):
    """One physical return field and pupil transform, separate ROI fluxes.

    The regions are observation channels, not independent illumination beams.
    All channels use the same reference plane, films and propagation paths.
    """
    centers = np.asarray(roi_centers_m, dtype=float)
    if centers.ndim != 2 or centers.shape[1] != 2 or not len(centers):
        raise ValueError('Expected a nonempty list of ROI centers')
    c = cavity
    fields = np.concatenate((paths, c.incident[None]), axis=0)
    number = len(fields)
    ax, ay = c.kcentral
    # Demodulation keeps the type-3 transform bandwidth small; the common
    # image carrier cancels in E*conj(U), but physical k is used in admittance.
    fields = fields * np.exp(-1j * (ax*c.x + ay*c.y))[None, None]
    qx, qy, qw = disk(c.k*na, pupil_radial, pupil_azimuthal)
    scale = c.side
    source_x = np.ascontiguousarray(c.x.ravel()/scale)
    source_y = np.ascontiguousarray(c.y.ravel()/scale)
    sx = np.ascontiguousarray(qx*scale)
    sy = np.ascontiguousarray(qy*scale)
    spectra = finufft.nufft2d3(source_x, source_y,
        np.ascontiguousarray(fields.reshape(number*2, -1)), sx, sy,
        isign=-1, eps=1e-12, nthreads=2).reshape(number, 2, -1)*c.dx**2
    kx, ky = qx+ax, qy+ay
    kz_squared = (c.k*c.nr)**2-kx**2-ky**2
    air_kz_squared = c.k**2-kx**2-ky**2
    if np.min(kz_squared) <= 0 or np.min(air_kz_squared) <= 0:
        raise ValueError('Receiver requires propagating angular components')
    kz = np.sqrt(kz_squared)
    # Same air-equivalent defocus convention as the original ideal relay.
    spectra *= np.exp(-1j*(np.sqrt(air_kz_squared)-c.k)*focus_depth_m)
    ez = (kx*spectra[:, 0]+ky*spectra[:, 1])/kz
    dual = np.stack(((kz*spectra[:, 0]+kx*ez)/c.k,
                     (kz*spectra[:, 1]+ky*ez)/c.k), axis=1)
    x, y, weight = disk(roi_diameter_m/2, roi_radial, roi_azimuthal)
    points_per_roi = len(x)
    x = (x[None, :]+centers[:, 0, None]).ravel()
    y = (y[None, :]+centers[:, 1, None]).ravel()
    coefficients = np.concatenate((spectra, dual), axis=0)
    coefficients *= qw[None, None]/(2*np.pi)**2
    image = finufft.nufft2d3(sx, sy,
        np.ascontiguousarray(coefficients.reshape(number*4, -1)),
        np.ascontiguousarray(x/scale), np.ascontiguousarray(y/scale),
        isign=1, eps=1e-12, nthreads=2).reshape(number*2, 2, len(centers), points_per_roi)
    e, u = image[:number], image[number:]
    cross = np.einsum('icrq,jcrq,q->rij', e, u.conj(), weight)
    flux = (cross+cross.conj().transpose(0,2,1))/2
    ref = flux[:, -1, -1].real
    if not np.all(np.isfinite(ref)) or np.any(ref <= 0):
        raise ValueError('Nonpositive incident ROI flux')
    return flux[:, :-1, :-1]/ref[:, None, None]


def value(cavity, g):
    carrier = np.exp(1j*np.arange(len(g))*cavity.phi)
    return float(np.real(carrier@g@carrier.conj()))


def transform_unit_test():
    """Independent explicit finite sum, not another NUFFT implementation."""
    rng = np.random.default_rng(817)
    x, y = rng.uniform(-.5, .5, (2, 45))
    sx, sy = rng.uniform(-12, 12, (2, 31))
    coefficients = rng.normal(size=(3, 45))+1j*rng.normal(size=(3, 45))
    direct = coefficients@np.exp(-1j*(x[:, None]*sx+y[:, None]*sy))
    tested = finufft.nufft2d3(x, y, coefficients, sx, sy,
                            isign=-1, eps=1e-12, nthreads=2)
    return float(np.max(abs(tested-direct))/np.max(abs(direct)))
