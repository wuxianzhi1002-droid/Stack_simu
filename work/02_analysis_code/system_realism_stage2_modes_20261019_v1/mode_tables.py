"""Deterministic source quadrature/ideal paraxial direction tables, not optics.

The Gaussian brightness, achromaticity, spatial incoherence and equal two
polarization weights are DESIGN ASSUMPTIONS. No OAP ray trace, throughput,
RF electric field, diffraction, source angular radiance or propagation is
calculated here. Quadrature construction is CPU metadata preparation only.
"""
import math
import numpy as np


def source_points(order, fwhm_um_xy):
    """Tensor GH integrates one normalized, untruncated 2-D Gaussian density."""
    if type(order) is not int or order not in (3, 5, 7, 9):
        raise ValueError('Expected a registered Gauss-Hermite order 3/5/7/9')
    width = np.asarray(fwhm_um_xy, dtype=np.float64)
    if width.shape != (2,) or not np.isfinite(width).all() or np.any(width <= 0):
        raise ValueError('Expected two finite positive intensity FWHM widths')
    sigma_m = width * 1e-6 / (2 * np.sqrt(2 * np.log(2)))
    t, w = np.polynomial.hermite.hermgauss(order)
    points = []
    for ix in range(order):
        for iy in range(order):
            xy = np.sqrt(2.) * sigma_m * np.array([t[ix], t[iy]])
            points.append(dict(source_point_id=f'x{ix:02d}_y{iy:02d}',
                               source_xy_m=xy.tolist(), source_probability=float(w[ix]*w[iy]/np.pi)))
    return points


def ideal_direction(source_xy_m, focal_length_mm, magnification, chief_deg_xy):
    """Registered ideal thin-collimator convention, NOT an actual mirror model.

    Local source axes are identified with global port x/y. Paraxial offsets
    delta_theta = -source_xy / (f*M) are added to the legacy two-angle
    convention, whose air-equivalent transverse k/k0 is (sin tx, sin ty).
    This signed mapping/inversion is provisional until an optical prescription
    or external field's coordinate transform is available and independently
    checked. It is NOT a general exact 3-D angular rotation.
    """
    source = np.asarray(source_xy_m, dtype=np.float64)
    chief = np.asarray(chief_deg_xy, dtype=np.float64)
    if source.shape != (2,) or chief.shape != (2,):
        raise ValueError('Expected two source coordinates and legacy chief angles')
    if not np.isfinite(source).all() or not np.isfinite(chief).all():
        raise ValueError('Nonfinite source coordinates/chief angles')
    if not math.isfinite(focal_length_mm) or focal_length_mm <= 0:
        raise ValueError('Expected positive focal length')
    if not math.isfinite(magnification) or magnification <= 0:
        raise ValueError('Positive registered relay magnitude required')
    delta = -source / (focal_length_mm * 1e-3 * magnification)
    theta = chief + np.rad2deg(delta)
    nxy = np.sin(np.deg2rad(theta))
    if np.any(np.abs(theta) >= 90.) or np.dot(nxy, nxy) >= 1:
        raise ValueError('Mapped legacy angles leave forward propagating cone')
    return dict(paraxial_delta_angle_rad_xy=delta.tolist(),
                legacy_theta_deg_xy=theta.tolist(),
                air_equivalent_direction_cosines_xy=nxy.tolist())


def design_cases(c):
    a = c['illumination']
    f0, d0 = a['anchor_focal_length_mm'], a['anchor_stop_diameter_mm']
    pairs = [(f0, d0)]
    pairs += [(f, d0) for f in a['focal_length_mm_candidates'] if f != f0]
    pairs += [(f0, d) for d in a['stop_diameter_mm_candidates'] if d != d0]
    return [dict(id=f'f{f:g}_D{d:g}', focal_length_mm=f, stop_diameter_mm=d,
                 relay_magnification=a['relay_magnification']) for f, d in pairs]


def build_tables(c):
    a = c['illumination']
    if c['source']['quadrature_orders_per_axis'] != [3, 5, 7, 9]:
        raise ValueError('Unexpected quadrature sequence')
    if c['gates']['closure_max_abs'] != 1e-9 or c['gates']['mode_quadrature_max_abs'] != 2e-5:
        raise ValueError('Scientific thresholds must not be relaxed')
    tables = []
    for case in design_cases(c):
        for order in c['source']['quadrature_orders_per_axis']:
            modes = []
            points = source_points(order, c['source']['fwhm_um_xy'])
            for point in points:
                direction = ideal_direction(point['source_xy_m'], case['focal_length_mm'],
                                            case['relay_magnification'], a['chief_direction_deg_xy'])
                for pol in (0, 1):
                    modes.append(dict(**point, **direction,
                                      mode_id=point['source_point_id'] + f'_pol{pol}',
                                      polarization_label=f'orthogonal_mode_{pol}_basis_not_exported',
                                      polarization_probability=.5,
                                      mode_probability=.5*point['source_probability'],
                                      RF_port_complex_field_provided=False))
            tables.append(dict(design=case, order_per_axis=order, modes=modes,
                               source_points=len(points), polarization_modes=len(modes),
                               sum_mode_probability=math.fsum(row['mode_probability'] for row in modes),
                               stop_throughput_included=False, source_spectrum_included=False,
                               source_emission_na_weighting_included=False,
                               port_polarization_basis_defined=False))
    return tables
