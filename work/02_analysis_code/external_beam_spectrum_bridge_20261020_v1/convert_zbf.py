"""Explicit, labeled CONTROL coupling from OAP ZBF to an RF-plane file.

Identity beam-coordinate relay registration and a thin linear phase ramp are
declared assumptions, not a validated actual OAP-to-RF optical path. Native
near-waist ZBF sign/units use the prior measured free-space interface controls.
No phase sphere restoration, hidden power normalization or source weighting.
"""
from pathlib import Path
import json,sys
import numpy as np
from scipy.interpolate import RectBivariateSpline
from local_runtime import ANALYSIS,sha
from rf_field_file import write_field
sys.path.insert(0,str(ANALYSIS/'zemax_pop_validation_20261019_v1'))
from zbf_reader import read_zbf

Z0=376.730313668


def spectral_flux(e,n,wavelength_nm,dx):
    k=2*np.pi/(wavelength_nm*1e-9);f=2*np.pi*np.fft.fftfreq(e.shape[-1],dx)
    kx,ky=np.meshgrid(f,f);nz=np.sqrt(n*n-(kx*kx+ky*ky)/k**2)
    kt=np.hypot(kx,ky);cp=np.divide(kx,kt,out=np.ones_like(kt),where=kt>0);sp=np.divide(ky,kt,out=np.zeros_like(kt),where=kt>0)
    a=np.fft.fft2(e);p=a[0]*cp+a[1]*sp;s=-a[0]*sp+a[1]*cp
    return float(np.sum(n*n/nz*abs(p)**2+nz*abs(s)**2)*dx**2/(2*Z0*e.shape[-1]**2))


def transmit(e,n1,n2,wavelength_nm,dx):
    k=2*np.pi/(wavelength_nm*1e-9);f=2*np.pi*np.fft.fftfreq(e.shape[-1],dx)
    kx,ky=np.meshgrid(f,f);q2=(kx*kx+ky*ky)/k**2
    if np.max(q2)>=min(n1*n1,n2*n2):raise ValueError('Unsupported evanescent grid')
    z1,z2=np.sqrt(n1*n1-q2),np.sqrt(n2*n2-q2)
    kt=np.hypot(kx,ky);cp=np.divide(kx,kt,out=np.ones_like(kt),where=kt>0);sp=np.divide(ky,kt,out=np.zeros_like(kt),where=kt>0)
    a=np.fft.fft2(e);p=a[0]*cp+a[1]*sp;s=-a[0]*sp+a[1]*cp
    out=[]
    for reflected in (False,True):
        qp1,qp2=n1*n1/z1,n2*n2/z2
        pp=(qp1-qp2)/(qp1+qp2) if reflected else 2*qp1/(qp1+qp2)
        ss=(z1-z2)/(z1+z2) if reflected else 2*z1/(z1+z2)
        out.append(np.fft.ifft2(np.stack((pp*p*cp-ss*s*sp,pp*p*sp+ss*s*cp))))
    power0=spectral_flux(e,n1,wavelength_nm,dx);powerT=spectral_flux(out[0],n2,wavelength_nm,dx);powerR=spectral_flux(out[1],n1,wavelength_nm,dx)
    return out[0],{'incident_W':power0,'transmitted_W':powerT,'reflected_W':powerR,'energy_relative_error':abs((powerT+powerR)/power0-1)}


def convert(source,target,c,config,circle_weights):
    f=read_zbf(source)
    if f['index']!=1. or abs(f['wavelength_vacuum_m']-c.w*1e-9)>1e-18:raise ValueError('Exact air/vacuum wavelength match required')
    if abs(f['pilot_zx_m'])>=f['pilot_rayleigh_x_m'] or abs(f['pilot_zy_m'])>=f['pilot_rayleigh_y_m']:
        raise ValueError('Outside Rayleigh range: reference-sphere restoration not qualified')
    x,y=c.x[0],c.y[:,0]
    if x.min()<f['x_m'].min() or x.max()>f['x_m'].max() or y.min()<f['y_m'].min() or y.max()>f['y_m'].max():raise ValueError('No spatial extrapolation')
    field=[]
    for key in ('Ex','Ey'):
        value=np.conj(f[key])*np.sqrt(2*Z0/(f['dx_m']*f['dy_m']))
        re=RectBivariateSpline(f['y_m'],f['x_m'],value.real,kx=3,ky=3)(y,x)
        im=RectBivariateSpline(f['y_m'],f['x_m'],value.imag,kx=3,ky=3)(y,x)
        field.append(re+1j*im)
    e=np.asarray(field,dtype=np.complex128)
    native_grid_paraxial_power=float(f['raw_power_sum'])
    area=c.dx**2
    before=float(np.sum(abs(e)**2)*area/(2*Z0))
    # This is a new declared 1mm stop on the RF-target grid, not recovery of a
    # hard edge missing from the coarse native OAP sample grid.
    transmission=np.sqrt(circle_weights(c.x,c.y,config['aperture_diameter_mm']*.5e-3,sub=8))
    e*=transmission[None]
    e*=np.exp(1j*(c.kcentral[0]*c.x+c.kcentral[1]*c.y))[None]
    e,energy=transmit(e,1.,float(c.nr),float(c.w),float(c.dx))
    if energy['energy_relative_error']>config['gates']['interface_energy_relative']:raise ValueError('Air/silica interface energy closure failed')
    meta={'wavelength_nm':float(c.w),'medium_index':float(c.nr),'frame':'RF_z0_global_xy_tangential',
          'time_convention':'exp(-i_omega_t)','z_m':0.,'units':'V/m_peak_phasor',
          'carrier_k_over_k0_xy':[float(v/c.k) for v in c.kcentral],
          'mode_probability_included':False,'spectral_source_weight_included':False,
          'source_identity':config['source_identity'],'source_zbf':str(Path(source).resolve()),'source_sha256':sha(source),
          'coupling_hypothesis':config['coupling_hypothesis'],'absolute_global_piston_registered':False,
          'within_one_mode_common_piston_irrelevant_to_path_interference':True,
          'resampling':'explicit complex real/imag tensor cubic; no extrapolation; not a convergence certificate',
          'native_grid_power_W':native_grid_paraxial_power,'cropped_before_aperture_paraxial_W':before,
          'interface':energy,'full_optical_path_qualified':False,'production_release':False}
    write_field(target,meta,x.copy(),y.copy(),np.ascontiguousarray(e));return meta
