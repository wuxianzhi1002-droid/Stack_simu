"""Strict version-1 binary ZBF reader. No guessed layouts or silent resampling."""
from pathlib import Path
import struct
import numpy as np

UNIT_TO_M={0:1e-3,1:1e-2,2:0.0254,3:1.0}

def read_zbf(path):
    data=Path(path).read_bytes()
    if len(data)<196:raise ValueError('Truncated ZBF header')
    version,nx,ny,polarized,unit,*unused=struct.unpack_from('<9i',data)
    if version!=1 or unit not in UNIT_TO_M or polarized not in (0,1):raise ValueError('Unsupported ZBF version/units/polarization')
    if not(0<nx<=16384 and 0<ny<=16384):raise ValueError('Invalid ZBF shape')
    values=struct.unpack_from('<20d',data,36)
    dx,dy,zx,rx,wx,zy,ry,wy,wavelength,index,receiver,system=values[:12]
    expected=196+16*nx*ny*(2 if polarized else 1)
    if len(data)!=expected:raise ValueError(f'ZBF length mismatch: {len(data)} != {expected}')
    payload=np.frombuffer(data,dtype='<f8',offset=196).copy()
    pair=payload[:2*nx*ny].reshape(ny,nx,2)
    ex=pair[:,:,0]+1j*pair[:,:,1]
    if polarized:
        pair=payload[2*nx*ny:].reshape(ny,nx,2);ey=pair[:,:,0]+1j*pair[:,:,1]
    else:ey=np.zeros_like(ex)
    scale=UNIT_TO_M[unit]
    if min(dx,dy,wavelength,index)<=0:raise ValueError('Invalid ZBF physical metadata')
    if not(np.isfinite(ex).all() and np.isfinite(ey).all()):raise ValueError('Nonfinite ZBF field')
    return dict(Ex=ex,Ey=ey,x_m=(np.arange(nx)-nx//2)*dx*scale,y_m=(np.arange(ny)-ny//2)*dy*scale,
        dx_m=dx*scale,dy_m=dy*scale,wavelength_medium_m=wavelength*scale,
        wavelength_vacuum_m=wavelength*scale*index,index=index,
        pilot_zx_m=zx*scale,pilot_rayleigh_x_m=rx*scale,pilot_waist_x_m=wx*scale,
        pilot_zy_m=zy*scale,pilot_rayleigh_y_m=ry*scale,pilot_waist_y_m=wy*scale,
        version=version,unit_code=unit,polarized=bool(polarized),
        raw_power_sum=float(np.sum(abs(ex)**2+abs(ey)**2)),
        normalization='ZBF raw samples; power-sum versus irradiance-area checked against POP report; not presumed V/m')
