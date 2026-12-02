"""Catalog C79-80 revision. V1's out-of-range 200nm failure is preserved.

RF medium is Corning 7980 KrF, NOT silently interchangeable with legacy
Malitson silica. A downstream adapter must explicitly use this same index.
"""
import numpy as np
from nominal_train import connect,sha,cb,circular,matrix,rays,PARTS
from nominal_train import build as build_v1
PARTS={**PARTS,'plates':{**PARTS['plates'],'material_model':'Installed CORNING C79-80, 7980 KrF; catalog validity 185-1120nm; bulk absorption data absent'}}

def index(wave_nm):
    u=(np.asarray(wave_nm)/1000.)**2
    return np.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))

def build(Z,s,mount_y_deg=-1.,rf_decenter_mm=(0.,0.),resample=False,grid=512):
    build_v1(Z,s,mount_y_deg,rf_decenter_mm,resample,grid)
    if not s.SystemData.MaterialCatalogs.IsCatalogInUse('CORNING'):s.SystemData.MaterialCatalogs.AddCatalog('CORNING')
    for i in (8,13,15):s.LDE.GetSurfaceAt(i).Material='C79-80'
    s.UpdateStatus()

def align(Z,s):
    def val(a):
        build(Z,s,a);r=rays(Z,s)[0]
        if r[2] or r[3]:raise RuntimeError(f'Chief failed {r}')
        return index(400.)*r[7]-np.sin(np.deg2rad(.1))
    x0,x1=-1.,0.;v0,v1=val(x0),val(x1)
    for _ in range(8):
        x2=x1-v1*(x1-x0)/(v1-v0);v2=val(x2)
        if abs(v2)<1e-12:break
        x0,v0,x1,v1=x1,v1,x2,v2
    if abs(v2)>=1e-10:raise RuntimeError('Alignment failed')
    r=rays(Z,s)[0];R,_=matrix(s,15);R0,_=matrix(s,12)
    decenter=(R0.T@(R@r[4:7]))[:2]
    build(Z,s,x2,decenter)
    return {'mount_y_deg':float(x2),'rf_decenter_mm':decenter.tolist(),'alignment_wavelength_nm':400.,
            'target_air_equivalent_theta_deg':.1,'chief_at_rf':rays(Z,s)[0].tolist()}
