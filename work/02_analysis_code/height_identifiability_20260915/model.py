"""Height identifiability: unchanged V18 limit and explicit bounded extensions.

All thicknesses and the reference-delay equivalent are nm. Angles remain
separate: alpha is the frozen RefReflector incidence; beta is a local-gap
wedge slope. The latter is NOT a complete finite-aperture Maxwell model.
"""
from __future__ import annotations
import sys
import time
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d

HERE = Path(__file__).resolve().parent
ANALYSIS = HERE.parent
sys.path[:0] = [str(ANALYSIS), str(ANALYSIS / 'gpu_acc')]
from v16_optimizer.eq99x_spectrometer import Eq99xNumpyStrictSpectrometerBackend

NAMES = ['Air_nm','HSQ_nm','PSS_nm','SOC_nm','TiO2_nm',
         'HSQ_dn_rel','PSS_dn_rel','SOC_dn_rel','TiO2_dn_rel',
         'PSS_dk_rel','Cu_dn_rel','Cu_dk_rel','HSQ_PSS_transition_nm',
         'axis_offset_plus_thermal_nm','axis_scale_ppm',
         'axis_shape1_nm','axis_shape2_nm','axis_shape3_nm',
         'wedge_beta_deg','ROI_center_um','ROI_width_um',
         'ROI_half_weight_asymmetry','reference_delay_equivalent_nm',
         'reference_amplitude_rel','ROI_chromatic_center_um']
LOW = np.array([95000,20,1,30,30]+[-.0005]*4+[-.01,-.0005,-.01,0]+[-.006,-10]+[-.006]*3+
               [.001,-2,90,-.5,-1,-.002,-.5],float)
HIGH = np.array([105000,40,20,50,50]+[.0005]*4+[.01,.0005,.01,2]+[.006,10]+[.006]*3+
                [.1,2,210,.5,1,.002,.5],float)
BASE = np.array([100000,30,10,40,40]+[0.]*13+[.01,0.,100.,0.,0.,0.,0.])
ACTIVE = {'structure':np.arange(5),'material_axis':np.arange(18),'geometry':np.arange(25)}

def freeze_parameters(stage, p):
    q = np.array(p, float, copy=True)
    if stage != 'geometry':
        q[...,18:] = BASE[18:]
        q[...,18] = 0.
    if stage == 'structure': q[...,5:18] = 0.
    return q

class Model:
    def __init__(self, config, axis, sigma, margin=.2, device='cpu', alpha=.1, chunk=8):
        self.device = device
        self.cpu = Eq99xNumpyStrictSpectrometerBackend(axis/1000, config, margin)
        self.formal = self.cpu.model
        self.config=config; self.axis=np.asarray(axis); self.sigma=np.asarray(sigma)
        self.alpha=alpha; self.chunk=chunk; self.calls=0; self.candidates=0; self.seconds=0.
        if device=='gpu':
            import cupy as cp
            from cupyx.scipy.ndimage import gaussian_filter1d as gf
            cp.cuda.Device(0).use()
            if cp.cuda.runtime.getDeviceCount()!=1: raise RuntimeError('Exactly one GPU required')
            self.xp=cp;self.gf=gf
        else:self.xp=np;self.gf=gaussian_filter1d
        xp=self.xp
        self.w=xp.asarray(self.formal.internal_nm)
        self.n0=xp.asarray(self.formal.n_matrix)
        self.k2=4*np.pi/self.w
        self.weight=xp.asarray(self.formal.electron_weight)
        self.ref_filtered=self.filter(self.weight)
        self.reported=xp.asarray(axis); self.sig=xp.asarray(sigma)
        x=(self.axis-400)/200
        # Fixed deterministic probe subspace, NOT a residual ensemble/prior.
        shapes=[]
        X=np.c_[np.ones_like(x),x]
        for f in [2.,5.,9.]:
            v=np.sin(np.pi*f*x+.37*f)
            v-=X@np.linalg.lstsq(X,v,rcond=None)[0]
            shapes.append(v/np.max(np.abs(v)))
        self.shapes=xp.asarray(shapes)
        self.step=self.formal.internal_step_nm
        self.low_internal=float(self.formal.internal_nm[0])
        self.stage='structure'

    def host(self,x):return self.xp.asnumpy(x) if self.device=='gpu' else np.asarray(x)
    def sync(self):
        if self.device=='gpu':self.xp.cuda.get_current_stream().synchronize()
    def filter(self,x):
        return self.gf(x,self.formal.ils_sigma_nm/self.formal.internal_step_nm,
                       axis=-1,mode='nearest',truncate=self.formal.ils_truncate_sigma)

    def _sample(self,v,centers):
        xp=self.xp
        # Same fixed physical grid, ILS first, then shifted pixel centers.
        pos=(centers-self.low_internal)/self.step
        i=xp.floor(pos).astype(xp.int64);a=pos-i
        i=xp.clip(i,0,len(self.w)-2)
        if v.ndim==1:return v[i]+a*(v[i+1]-v[i])
        rows=xp.arange(len(v))[:,None]
        return v[rows,i]+a*(v[rows,i+1]-v[rows,i])

    def film(self,p):
        xp=self.xp; B=len(p)
        n=[xp.broadcast_to(self.n0[j],(B,len(self.w))) for j in range(7)]
        if self.stage!='structure':
            for j in range(2,6):
                n[j]=n[j].real*(1+p[:,j+3,None])+1j*n[j].imag
            n[3]=n[3].real+1j*n[3].imag*(1+p[:,9,None])
            n[6]=n[6].real*(1+p[:,10,None])+1j*n[6].imag*(1+p[:,11,None])
        transition=p[:,12,None]
        # A lossless-to-absorbing effective transition replaces half of each
        # adjacent layer. Total physical film thickness is unchanged.
        ni=xp.sqrt(.5*(n[2]**2+n[3]**2))
        media=[n[1],n[2],ni,n[3],n[4],n[5],n[6]]
        tangent=self.n0[0]*np.sin(np.deg2rad(self.alpha))
        cos=[xp.sqrt(1-(tangent/m)**2) for m in media]
        cos=[xp.where(c.real<0,-c,c) for c in cos]
        q=[m/c for m,c in zip(media,cos)]
        ds=[p[:,1,None]-transition/2,transition,p[:,2,None]-transition/2,
            p[:,3,None],p[:,4,None]]
        r=(q[-2]-q[-1])/(q[-2]+q[-1])
        for j in range(4,-1,-1):
            a=(q[j]-q[j+1])/(q[j]+q[j+1])
            z=r*xp.exp(1j*self.k2*media[j+1]*cos[j+1]*ds[j])
            r=(a+z)/(1+a*z)
        qref=self.n0[0]/np.cos(np.deg2rad(self.alpha))
        a=(qref-q[0])/(qref+q[0])
        return r,a.real,cos[0].real

    def raw(self,p):
        xp=self.xp; b,a,ca=self.film(p)
        if self.stage=='geometry': a=a*(1+p[:,23,None])
        L=p[:,0,None]
        if self.stage!='geometry':
            z=b*xp.exp(1j*self.k2*ca*L)
            return xp.abs((a+z)/(1+a*z))**2
        slope=xp.tan(xp.deg2rad(p[:,18,None]))
        xc=p[:,19,None]+p[:,24,None]*(self.w-400)/200
        center=L+p[:,22,None]+1000*xc*slope
        width=1000*p[:,20,None]*slope
        eta=p[:,21,None]
        F=(1-a*a)*(1-xp.abs(b)**2)/(1-a*a*xp.abs(b)**2)
        # Exact integral of each local parallel-cavity response over two
        # half-ROIs. No harmonic truncation, includes all cavity orders.
        def average(center_gap,full_span):
            z=-a*b*xp.exp(1j*self.k2*ca*center_gap)
            v=self.k2*ca*full_span/2
            safe=xp.where(xp.abs(v)<1e-8,1.,v)
            series=(xp.log(1-z*xp.exp(-1j*v))-xp.log(1-z*xp.exp(1j*v)))/(2j*safe)
            series=xp.where(xp.abs(v)<1e-8,z/(1-z),series)
            return 1-F*(1+2*series.real)
        left=average(center-width/4,width/2)
        right=average(center+width/4,width/2)
        return .5*(1-eta)*left+.5*(1+eta)*right

    def predict_device(self,values,stage=None):
        if stage is not None:self.stage=stage
        if self.device=='cpu_numba':
            from cpu_kernels import predict
            self.calls+=1;self.candidates+=len(np.atleast_2d(values))
            return predict(self,values,self.stage)
        xp=self.xp;p=xp.asarray(values,dtype=xp.float64)
        if p.ndim==1:p=p[None,:]
        result=[]
        for start in range(0,len(p),self.chunk):
            q=p[start:start+self.chunk]
            curve=q[:,13,None]+q[:,14,None]*1e-6*(self.reported-400)+q[:,15:18]@self.shapes
            centers=self.reported-curve
            filtered=self.filter(self.weight*self.raw(q))
            result.append(self.formal.exposure_ratio*self._sample(filtered,centers)/self._sample(self.ref_filtered,centers))
        self.calls+=1;self.candidates+=len(p)
        return xp.concatenate(result)

    def predict(self,values,stage=None):return self.host(self.predict_device(values,stage))

    def objective_batch(self,values,target,stage):
        xp=self.xp
        y=self.predict_device(values,stage)
        return self.host(xp.sum(((y-target)/self.sig)**2,axis=1))

    def jacobian(self,p,stage,indices=None):
        indices=ACTIVE[stage] if indices is None else np.asarray(indices)
        steps=np.maximum((HIGH-LOW)*1e-6,1e-8)
        batch=np.repeat(np.asarray(p)[None,:],1+2*len(indices),axis=0)
        for j,k in enumerate(indices):batch[1+j,k]+=steps[k];batch[1+len(indices)+j,k]-=steps[k]
        ys=self.predict(batch,stage)
        J=(ys[1:1+len(indices)]-ys[1+len(indices):])/(2*steps[indices,None])
        return ys[0],J.T

    def audit(self):
        result={'device':self.device,'calls':self.calls,'candidates':self.candidates,
                'internal_points':len(self.w),'reported_points':len(self.axis),
                'internal_step_nm':self.step,'alpha_reflector_deg':self.alpha,
                'ILS_FWHM_nm':self.formal.ils_fwhm_nm,'chunk':self.chunk}
        if self.device=='gpu':
            cp=self.xp; props=cp.cuda.runtime.getDeviceProperties(0)
            name=props['name'];result['gpu_name']=name.decode() if isinstance(name,bytes) else name
            result['peak_pool_bytes']=cp.get_default_memory_pool().total_bytes()
        return result
