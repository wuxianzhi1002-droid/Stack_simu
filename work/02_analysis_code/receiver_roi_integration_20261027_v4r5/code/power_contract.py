"""Raw modal-power interfaces, not a qualified illumination/receiver model.

Array arithmetic uses an explicit NumPy (local controls) or CuPy namespace.
No GPU discovery, CPU fallback, source import, job submission or file IO occurs.
The omitted common physical flux prefactor is the same as the pinned receiver;
these are relative fluxes, not watts or absolute photon rates.
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class FixedReceiver:
    """Global transverse direction cosines, fixed across illumination modes."""
    direction_cosines_xy: tuple
    na: float

    def __post_init__(self):
        xy = tuple(float(v) for v in self.direction_cosines_xy)
        if len(xy) != 2 or not all(math.isfinite(v) for v in xy):
            raise ValueError('Expected two finite receiver direction cosines')
        if not math.isfinite(self.na) or not 0 < self.na < 1:
            raise ValueError('Invalid receiver NA')
        if math.hypot(*xy) + self.na >= 1:
            raise ValueError('Receiver disk must stay in the air propagating cone')
        object.__setattr__(self, 'direction_cosines_xy', xy)

    def center_k(self, vacuum_k):
        if not math.isfinite(vacuum_k) or vacuum_k <= 0:
            raise ValueError('Expected positive vacuum wavenumber')
        return tuple(vacuum_k * v for v in self.direction_cosines_xy)


@dataclass(frozen=True)
class RawModeResponse:
    path_gram: object
    reference_flux: object


def raw_sample_power(xp, response, path_coefficients):
    """Coherent paths within ONE mode; coefficients include carrier/normalizers.

    The Gram convention is G_ij = integral(E_i * conj(U_j)), so the quadratic
    form is a_i G_ij conj(a_j), NOT conj(a_i) G_ij a_j. Never reuse one chief
    ray's carrier phase or central factors for all illumination modes.
    """
    g = xp.asarray(response.path_gram)
    a = xp.asarray(path_coefficients)
    r = xp.asarray(response.reference_flux)
    if g.dtype != xp.complex128 or a.dtype != xp.complex128 or r.dtype != xp.float64:
        raise TypeError('Raw Gram/carrier/reference require complex128/float64')
    if g.ndim != 3 or g.shape[1] != g.shape[2] or a.shape != (g.shape[1],):
        raise ValueError('Expected ROI x paths x paths Gram and one path vector')
    if r.shape != (g.shape[0],):
        raise ValueError('Reference ROI shape mismatch')
    if not all(bool(xp.all(xp.isfinite(v))) for v in (g, a, r)):
        raise ValueError('Nonfinite raw response')
    return xp.einsum('i,rij,j->r', a, g, a.conj()).real


class ModalPowerSum:
    """Streaming incoherent sum of raw sample/reference powers, no field sum.

    Weights include source quadrature/polarization probabilities exactly once.
    Individual reference channels may be zero; only the final ratio requires
    positive total reference. Do not normalize each mode to unit ROI power.
    """
    def __init__(self, xp, shape):
        self.xp = xp
        self.sample = xp.zeros(shape, dtype=xp.float64)
        self.reference = xp.zeros(shape, dtype=xp.float64)
        self.weight_sum = 0.0
        self.mode_count = 0

    def add(self, sample, reference, weight):
        xp = self.xp
        if not math.isfinite(weight) or weight < 0:
            raise ValueError('Invalid incoherent mode weight')
        s, r = xp.asarray(sample), xp.asarray(reference)
        if s.dtype != xp.float64 or r.dtype != xp.float64:
            raise TypeError('Raw powers require float64')
        if s.shape != self.sample.shape or r.shape != self.reference.shape:
            raise ValueError('Modal power axis mismatch; broadcasting is forbidden')
        if not bool(xp.all(xp.isfinite(s))) or not bool(xp.all(xp.isfinite(r))):
            raise ValueError('Nonfinite modal power')
        if bool(xp.any(s < 0)) or bool(xp.any(r < 0)):
            raise ValueError('Negative power must be investigated, not silently clipped')
        self.sample += weight * s
        self.reference += weight * r
        self.weight_sum += weight
        self.mode_count += 1

    def ratio(self, linear_detector=None):
        """Sum first, optionally apply SAME linear detector to both, then divide.

        The existing response() which already divides by a frozen reference is
        NOT a suitable callback. A new raw source/QE/ILS/sampling operator must
        be supplied for the actual detector integration; this interface alone
        does not qualify that operator or the instrument's calibration.
        """
        xp = self.xp
        if self.mode_count == 0 or self.weight_sum <= 0:
            raise ValueError('No positive-weight mode')
        s = self.sample.copy()
        r = self.reference.copy()
        if linear_detector is not None:
            s, r = linear_detector(s), linear_detector(r)
        if s.shape != r.shape or s.dtype != xp.float64 or r.dtype != xp.float64:
            raise ValueError('Detector sample/reference output mismatch')
        if not bool(xp.all(xp.isfinite(s))) or not bool(xp.all(xp.isfinite(r))):
            raise ValueError('Nonfinite detector powers')
        if bool(xp.any(s < 0)) or bool(xp.any(r <= 0)):
            raise ValueError('Final powers require nonnegative sample/positive reference')
        return s / r
