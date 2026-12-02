"""Isolated validation adapters, not a replacement of the formal inverse model."""
from dataclasses import dataclass
import numpy as np
from prysm.propagation import angular_spectrum

@dataclass(frozen=True)
class FieldPort:
    wavelength_m: float
    pitch_m: float
    origin_m: tuple = (0., 0., 0.)
    frame: tuple = ((1.,0.,0.), (0.,1.,0.), (0.,0.,1.))
    medium_n: float = 1.
    mode_id: str = 'mode0'
    phase_reference: str = 'RF_lower_surface'
    time_sign: str = 'exp(-i*omega*t)'
    polarization: str = 'tangential_E_x'

    def validate(self):
        a = np.asarray(self.frame)
        if not (self.wavelength_m > 0 and self.pitch_m > 0):
            raise ValueError('Positive SI wavelength and pitch required')
        if not np.allclose(a.T @ a, np.eye(3), atol=1e-12) or np.linalg.det(a) < 0:
            raise ValueError('Right-handed orthonormal frame required')
        if self.time_sign != 'exp(-i*omega*t)':
            raise ValueError('Unsupported temporal sign')

def exact_tf(shape, wavelength_m, pitch_m, path_m, medium_n=1.):
    """Positive path for BOTH forward and physical return propagation.

    FFT uses unshifted frequency ordering. No automatic padding/resampling.
    Local propagation axis changes at a reflection; reverse propagation is
    not the numerical inverse of the forward propagation.
    """
    fy = np.fft.fftfreq(shape[0], pitch_m)[:,None]
    fx = np.fft.fftfreq(shape[1], pitch_m)[None,:]
    k = 2*np.pi*medium_n/wavelength_m
    kz = np.sqrt(k*k-(2*np.pi)**2*(fx*fx+fy*fy)+0j)
    return np.exp(1j*kz*path_m)

def propagate(field, port, path_m):
    port.validate()
    if path_m < 0:
        raise ValueError('Physical path length cannot be negative')
    tf = exact_tf(field.shape, port.wavelength_m, port.pitch_m, path_m, port.medium_n)
    return angular_spectrum(np.asarray(field, np.complex128),
        port.wavelength_m*1e6, port.pitch_m*1e3, path_m*1e3, Q=1, tf=tf)

def silica_n(wavelength_nm):
    """Nominal Sellmeier model, NOT a measured RF coating/material calibration."""
    w2 = (np.asarray(wavelength_nm)/1000)**2
    return np.sqrt(1 + .6961663*w2/(w2-.0684043**2)
        + .4079426*w2/(w2-.1162414**2) + .8974794*w2/(w2-9.896161**2))

def indices(wavelength_nm, reference='silica'):
    w = np.atleast_1d(wavelength_nm).astype(float)
    u = w/1000
    nref = silica_n(w) if reference == 'silica' else np.full_like(w, float(reference))
    return np.array([nref, np.ones_like(w), np.full_like(w,1.41),
        np.full_like(w,1.5)+.05j, 1.55+.005/u**2, 2.4+.02/u**2,
        np.full_like(w,1.1)+2.5j], complex)

def rt(wavelength_nm, n, thickness_nm, transverse_n=0., polarization='p'):
    """Tangential E amplitudes at exact bounding planes; no added port phase.

    n is (media,wavelength), thickness_nm contains only internal layers.
    Positive Im(n), exp(-i wt), forward exp(+i kz z).
    """
    w = np.atleast_1d(wavelength_nm)
    n = np.asarray(n, complex)
    c = np.sqrt(1-(np.asarray(transverse_n)/n)**2+0j)
    c = np.where((n*c).imag < -1e-14, -c, c)
    q = n/c if polarization == 'p' else n*c
    a = np.ones_like(w,complex); b = np.zeros_like(a)
    cc = b.copy(); d = a.copy()
    for j, thick in enumerate(thickness_nm, 1):
        delta = 2*np.pi*n[j]*c[j]*thick/w
        co = np.cos(delta); si = -1j*np.sin(delta)
        a,b,cc,d = a*co+b*si*q[j], a*si/q[j]+b*co, cc*co+d*si*q[j], cc*si/q[j]+d*co
    den = q[0]*a+q[0]*q[-1]*b+cc+q[-1]*d
    r = (q[0]*a+q[0]*q[-1]*b-cc-q[-1]*d)/den
    t = 2*q[0]/den
    R = abs(r)**2
    T = q[-1].real/q[0].real*abs(t)**2
    return r,t,R,T

def cavity_terms(wavelength_nm, film_nm, reference='silica', gap_angle_deg=.1):
    n = indices(wavelength_nm, reference)
    invariant = np.sin(np.deg2rad(gap_angle_deg))
    c = np.sqrt(1-(invariant/n)**2+0j)
    q = n/c
    r0 = (q[0]-q[1])/(q[0]+q[1])
    rback = -r0
    tdown = 2*q[0]/(q[0]+q[1]); tup = 2*q[1]/(q[0]+q[1])
    rw = rt(wavelength_nm,n[1:],film_nm,invariant)[0]
    return r0,rback,tdown,tup,rw,c[1]

def cavity_r(wavelength_nm, parameters_nm, reference='silica', gap_angle_deg=.1):
    a,b,c,d,e,costheta = cavity_terms(wavelength_nm,parameters_nm[1:],reference,gap_angle_deg)
    phase = np.exp(4j*np.pi*parameters_nm[0]*costheta/np.asarray(wavelength_nm))
    return a+c*d*e*phase/(1-b*e*phase)
