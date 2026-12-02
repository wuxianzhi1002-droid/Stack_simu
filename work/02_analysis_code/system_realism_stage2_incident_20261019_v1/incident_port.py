"""RF z=0 global Ex/Ey port and ideal incident-field controls, not OAP optics.

Explicit array backend only; no production-source edits, GPU discovery or
fallback. The NEW field is an ideal imaged-aperture effective-port assumption.
It does not propagate a source, ray trace a mirror, import ZBF, or determine
f-dependent collected radiance. Source/mode probabilities are NOT in the field.
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class RFIncidentPort:
    wavelength_nm: float
    medium_index: float
    side_m: float
    direction_cosines_xy: tuple
    x_m: object
    y_m: object
    ex_ey: object
    kind: str
    amplitude_convention: str
    plane_wave_flux_density: object
    source_mode_probability_included: bool = False
    z_m: float = 0.
    time_convention: str = 'exp(-i_omega_t)'
    frame: str = 'RF_z0_global_xy_tangential'


def transverse_basis(xp, direction_cosines_xy, medium_index):
    """Two real orthonormal E3 bases transverse in the lossless port medium.

    Transverse k/k0 uses the legacy AIR-equivalent theta convention; physical
    kz/k0=sqrt(n_medium^2-nx^2-ny^2). Do not silently use an air polarization
    basis for the RF incident field, whose original boundary is silica->air.
    """
    nxy = xp.asarray(direction_cosines_xy, dtype=xp.float64)
    if nxy.shape != (2,) or not bool(xp.all(xp.isfinite(nxy))):
        raise ValueError('Expected finite transverse direction cosines')
    if not math.isfinite(medium_index) or medium_index <= 0:
        raise ValueError('Expected a positive real lossless port index')
    kz2 = medium_index**2 - float(xp.dot(nxy, nxy))
    if kz2 <= 0:
        raise ValueError('Nonpropagating input carrier')
    nz = math.sqrt(kz2)
    khat = xp.concatenate((nxy, xp.asarray([nz], dtype=xp.float64))) / medium_index
    axis = xp.asarray([1., 0., 0.], dtype=xp.float64)
    e0 = axis - xp.dot(axis, khat)*khat
    if float(xp.linalg.norm(e0)) < 1e-8:
        axis = xp.asarray([0., 1., 0.], dtype=xp.float64)
        e0 = axis - xp.dot(axis, khat)*khat
    e0 /= xp.linalg.norm(e0)
    e1 = xp.cross(khat, e0)
    return xp.stack((e0, e1)), nz


def legacy_port(xp, c):
    """Disabled-new-illumination path: byte-value copy, no renormalization."""
    field = c.incident.copy()
    if field.dtype != xp.complex128 or field.shape != (2,) + c.x.shape:
        raise ValueError('Legacy port shape/dtype mismatch')
    return RFIncidentPort(float(c.w), float(c.nr), float(c.side),
                          tuple(float(v/c.k) for v in c.kcentral),
                          c.x.copy(), c.y.copy(), field, 'legacy_exact_copy',
                          'unchanged_legacy_tangential_Ex_Ey_amplitude', None)


def ideal_imaged_aperture_port(xp, c, polarization_index, amplitude_transmission, *,
                               plane_wave_flux_density):
    """One ideal per-mode field at RF, with explicit PRE-aperture flux scale.

    Flux density omits the same universal physical prefactor as the old model;
    it is relative, not watts. It is specified BEFORE the aperture and never
    readjusted to keep post-aperture or ROI power constant. A real source's
    radiance/collection/f dependence must be supplied separately. Unit values
    may be used for labeled shape controls, not absolute-throughput claims.
    """
    if type(polarization_index) is not int or polarization_index not in (0, 1):
        raise ValueError('Expected one of two deterministic polarization modes')
    if not math.isfinite(plane_wave_flux_density) or plane_wave_flux_density <= 0:
        raise ValueError('Explicit positive relative pre-aperture flux scale required')
    transmission = xp.asarray(amplitude_transmission)
    if transmission.dtype != xp.float64 or transmission.shape != c.x.shape:
        raise ValueError('Expected float64 aperture-amplitude map on exact cavity grid')
    if not bool(xp.all(xp.isfinite(transmission))) or bool(xp.any(transmission < 0)) or bool(xp.any(transmission > 1)):
        raise ValueError('Passive real aperture amplitude must be within [0,1]')
    direction = tuple(float(v/c.k) for v in c.kcentral)
    basis, nz = transverse_basis(xp, direction, float(c.nr))
    # For a transverse full E3 unit vector, z-flux in old units is nz*|E3|^2.
    # Two orthogonal modes therefore have the same PRE-aperture plane flux.
    amplitude = math.sqrt(plane_wave_flux_density / nz)
    carrier = xp.exp(1j*(c.kcentral[0]*c.x + c.kcentral[1]*c.y))
    field = xp.ascontiguousarray(basis[polarization_index, :2, None, None] *
                                amplitude * transmission[None] * carrier[None], dtype=xp.complex128)
    return RFIncidentPort(float(c.w), float(c.nr), float(c.side), direction,
                          c.x.copy(), c.y.copy(), field, 'ideal_imaged_aperture_control',
                          'relative_pre_aperture_plane_flux_not_ROI_normalized',
                          float(plane_wave_flux_density))


def attach_port(xp, c, port):
    """Attach only to a newly constructed, matching per-mode cavity instance.

    Never change c.kcentral/theta/phi/wafer_phase after construction: doing so
    would invalidate carrier-factored path reconstruction. No resampling,
    origin shift, carrier replacement, polarization rotation or power scaling
    is hidden in this operation. The receiving axis is a separate interface.
    """
    if (port.frame, port.time_convention, port.z_m) != ('RF_z0_global_xy_tangential', 'exp(-i_omega_t)', 0.):
        raise ValueError('Explicit frame/phase-plane conversion required')
    if port.source_mode_probability_included:
        raise ValueError('Mode probability must be applied once at raw power sum')
    if (port.wavelength_nm, port.medium_index, port.side_m) != (float(c.w), float(c.nr), float(c.side)):
        raise ValueError('Port wavelength/medium/side mismatch')
    direction = tuple(float(v/c.k) for v in c.kcentral)
    if port.direction_cosines_xy != direction:
        raise ValueError('Construct cavity at the mode angle; do not mutate its carrier metadata')
    if not bool(xp.array_equal(port.x_m, c.x)) or not bool(xp.array_equal(port.y_m, c.y)):
        raise ValueError('Grid/origin mismatch; no implicit resampling')
    field = xp.asarray(port.ex_ey)
    if field.dtype != xp.complex128 or field.shape != (2,) + c.x.shape:
        raise ValueError('Expected complex128 global tangential field')
    if not bool(xp.all(xp.isfinite(field))):
        raise ValueError('Nonfinite incident field')
    c.incident = field.copy()
