"""Isolated angle-envelope adapter; unchanged normalized spatial equations."""
import numpy as np
from stable_backend import StableSpatialBackend

class WideSpatial(StableSpatialBackend):
    def __init__(self,config=None,backend='cuda',device_id=0):
        real=dict(config or {})
        super().__init__({**real,'beta_x_deg':0.,'beta_y_deg':0.},backend,device_id)
        self.p.update({k:real[k] for k in ('beta_x_deg','beta_y_deg') if k in real})
    def configuration(self,u):
        u=np.asarray(u,dtype=float)
        if u.shape!=(3,) or not np.isfinite(u).all() or not 95<=u[0]<=105 or (abs(u[1:])>.05+1e-12).any():
            raise ValueError('Expected L95..105 um / beta +/-0.05 deg')
        return {**self.p,'gap_um':float(u[0]),'beta_x_deg':float(u[1]),'beta_y_deg':float(u[2])}

def material_perturb(b,n_delta,k_delta):
    original=b.eq.indices
    names=['HSQ','PSS','SOC','TiO2']
    def indices(w):
        n=original(w).copy()
        for i,name in enumerate(names,2):
            n[i]=n[i].real*(1+n_delta[name])+1j*n[i].imag*(1+k_delta[name])
        return n
    b.eq.cavity_terms.__globals__['indices']=indices
    b.eq.indices=indices
    b.factors_dense=b.normalization_factors(b.w)
    b.factors_nodes=b.normalization_factors(b.knots)
