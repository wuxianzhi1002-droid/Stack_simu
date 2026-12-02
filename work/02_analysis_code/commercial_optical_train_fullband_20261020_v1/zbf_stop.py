"""Power-preserving sample-area conversion; power outside physical stop LOST.

No renormalization after crop. Native complex samples and time convention stay
native. Gaussian pilot metadata is inherited only for the near-waist plane.
"""
import struct,sys
from pathlib import Path
import numpy as np
from scipy.interpolate import RectBivariateSpline
from nominal_train import ANALYSIS
sys.path.insert(0,str(ANALYSIS/'zemax_pop_validation_20261019_v1'))
from zbf_reader import read_zbf

def resample_stop(source,target,n=1024,width_mm=3.2):
    f=read_zbf(source)
    if f['index']!=1. or abs(f['pilot_zx_m'])>f['pilot_rayleigh_x_m'] or abs(f['pilot_zy_m'])>f['pilot_rayleigh_y_m']:
        raise ValueError('Expected near-waist air-plane source')
    dx=width_mm*1e-3/n;x=(np.arange(n)-n//2)*dx;X,Y=np.meshgrid(x,x)
    if min(x)<max(f['x_m'].min(),f['y_m'].min()) or max(x)>min(f['x_m'].max(),f['y_m'].max()):raise ValueError('Spatial extrapolation prohibited')
    mask=np.zeros((n,n))
    for ox in (np.arange(8)+.5)/8-.5:
        for oy in (np.arange(8)+.5)/8-.5:mask+=((X+ox*dx)**2+(Y+oy*dx)**2<=(.5e-3)**2)/64
    fields=[]
    for key in ('Ex','Ey'):
        value=f[key]/np.sqrt(f['dx_m']*f['dy_m'])
        a=RectBivariateSpline(f['y_m'],f['x_m'],value.real)(x,x)+1j*RectBivariateSpline(f['y_m'],f['x_m'],value.imag)(x,x)
        fields.append(a*np.sqrt(mask)*dx)
    out=np.asarray(fields)
    header=bytearray(Path(source).read_bytes()[:196]);struct.pack_into('<ii',header,4,n,n)
    struct.pack_into('<dd',header,36,dx*1e3,dx*1e3)
    payload=np.stack((out.real,out.imag),axis=-1).astype('<f8')
    with Path(target).open('xb') as stream:stream.write(header);stream.write(payload.tobytes())
    g=read_zbf(target)
    if g['raw_power_sum']>=f['raw_power_sum'] or g['raw_power_sum']<=0:raise ValueError('Invalid stop power loss')
    return {'input_power_W':f['raw_power_sum'],'stop_power_W':g['raw_power_sum'],
            'fraction':g['raw_power_sum']/f['raw_power_sum'],'grid':n,'width_mm':width_mm,
            'renormalized':False,'interpolation':'Native real/imag cubic; sample-area conversion, sqrt subcell stop coverage'}
