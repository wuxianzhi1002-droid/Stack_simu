"""Strict RF-plane complex-field NPZ contract. Bare ray/intensity files fail.

No interpolation, medium changes, normalization or field generation in reader.
One file = one exact wavelength and one coherent mode. Weights stay external.
"""
from pathlib import Path
import json,zipfile
import numpy as np

SCHEMA='rf-incident-complex-field-20261020-v1'
REQUIRED={'metadata_json','x_m','y_m','ex_ey_V_m'}


def validate(meta,x,y,field):
    if meta.get('schema')!=SCHEMA:raise ValueError('Need an RF complex-field file, not bare rays or irradiance')
    if meta.get('frame')!='RF_z0_global_xy_tangential' or meta.get('time_convention')!='exp(-i_omega_t)' or meta.get('z_m')!=0.:
        raise ValueError('Explicit RF frame/time/plane registration required')
    if meta.get('mode_probability_included') is not False or meta.get('spectral_source_weight_included') is not False:
        raise ValueError('Mode/source weights must not be counted twice')
    if meta.get('units')!='V/m_peak_phasor':raise ValueError('Unspecified amplitude units')
    for name in ('wavelength_nm','medium_index'):
        if not np.isfinite(meta.get(name,np.nan)) or meta[name]<=0:raise ValueError('Invalid '+name)
    kxy=np.asarray(meta.get('carrier_k_over_k0_xy'),dtype=float)
    if kxy.shape!=(2,) or not np.isfinite(kxy).all() or np.linalg.norm(kxy)>=min(1.,meta['medium_index']):raise ValueError('Invalid carrier')
    if x.dtype!=np.float64 or y.dtype!=np.float64 or field.dtype!=np.complex128:raise ValueError('float64/complex128 required')
    if x.ndim!=1 or y.ndim!=1 or len(x)!=len(y) or len(x)<4 or len(x)>4096 or field.shape!=(2,len(y),len(x)):
        raise ValueError('Expected square 2-component spatial field')
    if not all(np.isfinite(a).all() for a in (x,y,field)):raise ValueError('Nonfinite field/grid')
    dx=x[1]-x[0];dy=y[1]-y[0]
    if min(dx,dy)<=0 or not np.allclose(np.diff(x),dx,rtol=1e-12,atol=1e-18) or not np.allclose(np.diff(y),dy,rtol=1e-12,atol=1e-18) or not np.isclose(dx,dy,rtol=1e-12,atol=1e-18):
        raise ValueError('Uniform increasing square grid required')
    if not np.any(abs(field)>0):raise ValueError('Zero field')


def write_field(path,meta,x,y,field):
    meta={**meta,'schema':SCHEMA};validate(meta,x,y,field)
    with Path(path).open('xb') as stream:
        np.savez_compressed(stream,metadata_json=json.dumps(meta,allow_nan=False),x_m=x,y_m=y,ex_ey_V_m=field)


def read_field(path):
    path=Path(path)
    if path.suffix.lower()!='.npz':raise ValueError('Bare ray/ZBF files require explicit conversion before this reader')
    with zipfile.ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist())>600_000_000:raise ValueError('Unpacked field exceeds 600MB')
    with np.load(path,allow_pickle=False) as a:
        if set(a.files)!=REQUIRED:raise ValueError('Missing complex field/phase contract; positions and ray directions are insufficient')
        meta=json.loads(str(a['metadata_json'].item()));x=a['x_m'].copy();y=a['y_m'].copy();e=a['ex_ey_V_m'].copy()
    validate(meta,x,y,e);return meta,x,y,e


def attach_file(path,c,RFIncidentPort,attach_port):
    meta,x,y,e=read_field(path)
    if meta['wavelength_nm']!=float(c.w) or meta['medium_index']!=float(c.nr):raise ValueError('Wavelength/medium mismatch')
    if not np.array_equal(x,c.x[0]) or not np.array_equal(y,c.y[:,0]):raise ValueError('Grid mismatch: explicit conversion needed')
    direction=tuple(float(v/c.k) for v in c.kcentral)
    if tuple(meta['carrier_k_over_k0_xy'])!=direction:raise ValueError('Carrier mismatch: construct a fresh matching cavity')
    port=RFIncidentPort(float(c.w),float(c.nr),float(c.side),direction,c.x.copy(),c.y.copy(),e,
                        'external_complex_field_file','SI_peak_V_m_not_ROI_normalized',None)
    attach_port(np,c,port);return meta
