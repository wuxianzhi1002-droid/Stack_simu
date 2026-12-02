"""Meridional beam-plane -> RF plane angular-spectrum registration.

Actual chief/center from ZOS-API; exact longitudinal phase and vector projection.
NOT the previous ideal coordinate relay or independently imposed steering ramp.
Only the central meridional train is supported until 3D frame controls pass.
"""
import numpy as np
import finufft
from native_zbf_reader import read_zbf as native_read_zbf

def read_zbf(path):
    f=native_read_zbf(path)
    # Native signed-index +z frame -> right-handed physical forward beam frame.
    f['Ex']=-f['Ex'][:,::-1].copy();f['Ey']=f['Ey'][:,::-1].copy()
    f['x_m']=-f['x_m'][::-1].copy()
    return f
Z0=376.730313668

def register(row,c):
    f=read_zbf(row['downstream']['final']['path'])
    n=f['index'];w=float(row['wavelength_nm']);d=np.asarray(row['chief'][7:10],float)
    center=np.asarray(row['downstream']['beam_center_local_mm'])*1e-3
    if abs(d[1])>1e-12 or abs(center[2])>1e-12:raise ValueError('Unqualified nonmeridional frame')
    if abs(n-c.nr)>1e-12 or abs(w-c.w)>1e-10:raise ValueError('No silent medium/wavelength change')
    if abs(f['pilot_zx_m'])>=f['pilot_rayleigh_x_m'] or abs(f['pilot_zy_m'])>=f['pilot_rayleigh_y_m']:raise ValueError('Unqualified reference sphere')
    E=np.conj(np.stack((f['Ex'],f['Ey'])))*np.sqrt(2*Z0/(n*f['dx_m']*f['dy_m']))
    N=E.shape[-1];k=2*np.pi/(w*1e-9)
    kx,ky=np.meshgrid(2*np.pi*np.fft.fftfreq(N,f['dx_m']),2*np.pi*np.fft.fftfreq(N,f['dy_m']))
    kz=np.sqrt((n*k)**2-kx*kx-ky*ky)
    a=np.fft.fft2(E)/N**2*np.exp(-1j*(kx*f['x_m'][0]+ky*f['y_m'][0]))[None]
    az=-(kx*a[0]+ky*a[1])/kz
    ar=np.stack((d[2]*a[0]+d[0]*az,a[1]))
    qx=d[2]*kx+d[0]*kz;qy=ky
    outside=(abs(qx*c.dx)>=np.pi)|(abs(qy*c.dx)>=np.pi)
    loss=float(np.sum(abs(ar[:,outside])**2)/np.sum(abs(ar)**2))
    ar[:,outside]=0
    ar*=np.exp(-1j*(qx*center[0]+qy*center[1]))[None]
    plan=finufft.Plan(1,(c.n,c.n),n_trans=2,eps=1e-12,isign=1,dtype='complex128',nthreads=2)
    plan.setpts(np.ascontiguousarray((qy*c.dx).ravel()),np.ascontiguousarray((qx*c.dx).ravel()))
    out=plan.execute(np.ascontiguousarray(ar.reshape(2,-1)))
    if not np.isfinite(out).all():raise ValueError('Nonfinite RF mapping')
    return out,{'unsupported_alias_energy_fraction':loss,'beam_center_RF_m':center.tolist(),
                'carrier_k_over_k0_xy':(n*d[:2]).tolist(),'beam_axis_in_RF':d.tolist(),
                'projection':'Exact plane-wave k rotation, longitudinal E and NUFFT; meridional chain only',
                'medium_index':n,'native_power_W':f['raw_power_sum']}

def controls():
    # Algebraic plane-wave direction and tangential-vector checks independent
    # of real POP outputs; does not qualify the actual POP orientation by itself.
    a=.031;n=1.47;k=2*np.pi/400e-9
    B=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
    d=B@np.array([0,0,1.]);e=B@np.array([1,0,0.])
    return {'basis_orthogonality_max_abs':float(np.max(abs(B.T@B-np.eye(3)))),
            'plane_wave_k_dot_E':float(abs(np.dot(n*k*d,e))/(n*k)),
            'actual_POP_frame_qualified':False}
