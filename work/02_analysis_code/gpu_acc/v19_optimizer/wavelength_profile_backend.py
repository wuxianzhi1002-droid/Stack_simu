"""Strict EQ-99X wavelength-coordinate nuisance backends for V19.

The generator is untouched.  The inverse-only curve uses the generator sign
convention axis_error = reported - true, so candidate pixel centers are
reported - delta_lambda.  TMM, source, QE, photon conversion, ILS and reference
normalization retain the V18 operation order.
"""
from __future__ import annotations
from typing import Any
import numpy as np
from scipy.ndimage import gaussian_filter1d
from v10_gpu.backend.numpy_backend import NumpyStrictTMMBackend
from v10_gpu.spectrometer.contract import C0_M_S, PLANCK_CONSTANT_J_S, build_contract
from v16_optimizer.eq99x_spectrometer import (
    Eq99xCupyStrictSpectrometerBackend,
    eq99x_source_numpy,
)

COEFFICIENT_ORDER=("a0_nm","a1_nm","a2_nm")
CONTROL_ORDER=("b_minus_nm","b_mid_nm","b_plus_nm")
PROFILE_CURVE_BOUND_NM=0.018
BOUNDARY_MARGIN_FRACTION=0.02
BOUNDARY_HIT_FRACTION=1.0e-5

def normalized_coordinate(reported_nm):
    axis=np.asarray(reported_nm,dtype=np.float64)
    if axis.ndim!=1 or axis.size<2 or np.any(~np.isfinite(axis)) or np.any(np.diff(axis)<=0):
        raise ValueError("reported wavelength axis must be finite and increasing")
    center=0.5*float(axis[0]+axis[-1])
    half_span=0.5*float(axis[-1]-axis[0])
    if half_span<=0: raise ValueError("wavelength half span must be positive")
    return (axis-center)/half_span,center,half_span

def controls_to_coefficients(controls):
    b=np.asarray(controls,dtype=np.float64)
    if b.shape[-1]!=3 or np.any(~np.isfinite(b)):
        raise ValueError("controls must end in three finite values")
    return np.stack((
        0.25*(b[...,0]+2.0*b[...,1]+b[...,2]),
        0.5*(b[...,2]-b[...,0]),
        0.25*(b[...,0]-2.0*b[...,1]+b[...,2]),
    ),axis=-1)

def coefficients_to_curve(coefficients,x):
    a=np.asarray(coefficients,dtype=np.float64)
    xx=np.asarray(x,dtype=np.float64)
    if a.shape[-1]!=3 or np.any(~np.isfinite(a)):
        raise ValueError("coefficients must end in three finite values")
    return a[...,0,None]+a[...,1,None]*xx+a[...,2,None]*xx*xx

def controls_to_curve(controls,x):
    return coefficients_to_curve(controls_to_coefficients(controls),x)

def nuisance_boundary_metrics(controls,coefficients,bound=PROFILE_CURVE_BOUND_NM):
    b=np.asarray(controls,dtype=np.float64)
    a=np.asarray(coefficients,dtype=np.float64)
    if b.shape!=(3,) or a.shape!=(3,): raise ValueError("three controls and coefficients required")
    distance_control=(float(bound)-np.abs(b))/float(bound)
    distance_coefficient=(float(bound)-np.abs(a))/float(bound)
    return {
        "allowed_coefficient_marginal_range_nm":[-float(bound),float(bound)],
        "bernstein_control_range_nm":[-float(bound),float(bound)],
        "control_hits":[CONTROL_ORDER[i] for i in np.where(distance_control<=BOUNDARY_HIT_FRACTION)[0]],
        "control_near_boundary":[CONTROL_ORDER[i] for i in np.where(distance_control<BOUNDARY_MARGIN_FRACTION)[0]],
        "coefficient_hits":[COEFFICIENT_ORDER[i] for i in np.where(distance_coefficient<=BOUNDARY_HIT_FRACTION)[0]],
        "coefficient_near_boundary":[COEFFICIENT_ORDER[i] for i in np.where(distance_coefficient<BOUNDARY_MARGIN_FRACTION)[0]],
        "normalized_control_distance":distance_control,
        "normalized_coefficient_distance":distance_coefficient,
    }

class NumpyWavelengthProfileBackend:
    backend_name="cpu_numpy_eq99x_wavelength_profile"
    def __init__(self,reported_wavelengths_um,generator_config,internal_margin_nm=None):
        self.contract=build_contract(reported_wavelengths_um,generator_config,internal_margin_nm)
        self.tmm_backend=NumpyStrictTMMBackend(self.contract.internal_um)
        c=self.contract
        self.x,self.lambda0_nm,self.delta_lambda_nm=normalized_coordinate(c.reported_nm)
        internal=c.internal_nm
        source=eq99x_source_numpy(internal,generator_config)
        half=max(c.qe_center_nm-c.wavelength_start_nm,c.wavelength_stop_nm-c.qe_center_nm)
        qn=np.clip((internal-c.qe_center_nm)/half,-1.0,1.0)
        qe=c.qe_edge+(c.qe_peak-c.qe_edge)*(1.0-qn**2)
        photon=PLANCK_CONSTANT_J_S*C0_M_S/(internal*1e-9)
        self.electron_weight=source*c.optical_throughput*qe/photon
        self.reference_filtered=gaussian_filter1d(
            self.electron_weight,sigma=c.ils_sigma_samples,axis=-1,
            mode="nearest",truncate=c.ils_truncate_sigma)
    def _params(self,values):
        p=np.asarray(values,dtype=np.float64)
        if p.ndim==1:p=p[None,:]
        if p.ndim!=2 or p.shape[1]!=6 or len(p)==0 or np.any(~np.isfinite(p)):
            raise ValueError("parameters must have shape (B,6)")
        return p
    def _curves(self,values,batch):
        q=np.asarray(values,dtype=np.float64)
        if q.ndim==1:q=q[None,:]
        if q.shape!=(batch,self.contract.reported_nm.size) or np.any(~np.isfinite(q)):
            raise ValueError("axis error curves have wrong shape")
        return q
    def _sample(self,values,centers):
        c=self.contract
        pos=(centers-c.internal_nm[0])/c.internal_step_nm
        left=np.clip(np.floor(pos).astype(np.int64),0,c.internal_nm.size-2)
        alpha=pos-left
        lo=np.take_along_axis(values,left,axis=1)
        hi=np.take_along_axis(values,left+1,axis=1)
        return lo+alpha*(hi-lo)
    def predict_batch_axis_error(self,params_batch,axis_error_batch):
        p=self._params(params_batch); curves=self._curves(axis_error_batch,len(p)); c=self.contract
        reflectance=self.tmm_backend.predict_batch(p)
        filtered=gaussian_filter1d(
            self.electron_weight[None,:]*reflectance,sigma=c.ils_sigma_samples,
            axis=-1,mode="nearest",truncate=c.ils_truncate_sigma)
        centers=c.reported_nm[None,:]-curves
        sample=self._sample(filtered,centers)
        reference=self._sample(np.broadcast_to(self.reference_filtered[None,:],filtered.shape),centers)
        return c.exposure_ratio*sample/np.maximum(reference,1e-30)
    def predict_batch_coefficients(self,params_batch,coefficients):
        p=self._params(params_batch)
        curves=coefficients_to_curve(np.asarray(coefficients,dtype=np.float64),self.x)
        return self.predict_batch_axis_error(p,curves)
    def predict_batch_profile(self,params_batch,controls):
        b=np.asarray(controls,dtype=np.float64)
        return self.predict_batch_coefficients(params_batch,controls_to_coefficients(b))
    def predict_batch(self,params_batch):
        p=self._params(params_batch)
        return self.predict_batch_axis_error(p,np.zeros((len(p),self.contract.reported_nm.size)))
    def predict(self,params):
        return self.predict_batch(params)[0]

class CupyWavelengthProfileBackend(Eq99xCupyStrictSpectrometerBackend):
    backend_name="cuda_cupy_eq99x_wavelength_profile"
    def __init__(self,reported_wavelengths_um,generator_config,internal_margin_nm=None,device_id=0):
        super().__init__(reported_wavelengths_um,generator_config,internal_margin_nm,device_id)
        cp=self.cp;c=self.contract
        x,self.lambda0_nm,self.delta_lambda_nm=normalized_coordinate(c.reported_nm)
        self.x=x
        with self.device:
            self.internal_nm_device=cp.asarray(c.internal_nm,dtype=cp.float64)
            self.reported_nm_device=cp.asarray(c.reported_nm,dtype=cp.float64)
            self.x_device=cp.asarray(x,dtype=cp.float64)
            self.reference_filtered_device=self._convolve_device(self.electron_weight_device)
            self.internal_start_nm=float(c.internal_nm[0])
            self.internal_step_nm=float(c.internal_step_nm)
            self.synchronize()
    def _sample_candidate_device(self,values,centers):
        cp=self.cp
        pos=(centers-self.internal_start_nm)/self.internal_step_nm
        left=cp.clip(cp.floor(pos).astype(cp.int64),0,self.internal_nm_device.size-2)
        alpha=pos-left.astype(cp.float64)
        lo=cp.take_along_axis(values,left,axis=1)
        hi=cp.take_along_axis(values,left+1,axis=1)
        return lo+alpha*(hi-lo)
    def predict_batch_axis_error_device(self,params_device,axis_error_device):
        cp=self.cp
        with self.device:
            p=cp.asarray(params_device,dtype=cp.float64)
            if p.ndim==1:p=p[None,:]
            if p.ndim!=2 or p.shape[1]!=6 or p.shape[0]==0: raise ValueError("device parameters must be (B,6)")
            q=cp.asarray(axis_error_device,dtype=cp.float64)
            if q.shape!=(p.shape[0],self.reported_nm_device.size): raise ValueError("device curve shape mismatch")
            if not bool(cp.all(cp.isfinite(p)).item()) or not bool(cp.all(cp.isfinite(q)).item()):
                raise ValueError("device inputs contain NaN/Inf")
            reflectance=self.tmm_backend.predict_batch_device(p)
            filtered=self._convolve_device(self.electron_weight_device[None,:]*reflectance)
            centers=self.reported_nm_device[None,:]-q
            sample=self._sample_candidate_device(filtered,centers)
            reference=self._sample_candidate_device(
                cp.broadcast_to(self.reference_filtered_device[None,:],filtered.shape),centers)
            return self.contract.exposure_ratio*sample/cp.maximum(reference,1e-30)
    def predict_batch_coefficients_device(self,params_device,coefficients_device):
        cp=self.cp
        a=cp.asarray(coefficients_device,dtype=cp.float64)
        if a.ndim==1:a=a[None,:]
        curve=a[:,0:1]+a[:,1:2]*self.x_device[None,:]+a[:,2:3]*self.x_device[None,:]**2
        return self.predict_batch_axis_error_device(params_device,curve)
    def predict_batch_profile_device(self,params_device,controls_device):
        cp=self.cp;b=cp.asarray(controls_device,dtype=cp.float64)
        if b.ndim==1:b=b[None,:]
        a=cp.stack((
            0.25*(b[:,0]+2*b[:,1]+b[:,2]),
            0.5*(b[:,2]-b[:,0]),
            0.25*(b[:,0]-2*b[:,1]+b[:,2])),axis=1)
        return self.predict_batch_coefficients_device(params_device,a)
    def predict_batch_axis_error(self,params_batch,axis_error_batch):
        p=self.parameters_to_device(params_batch)
        with self.device:
            q=self.cp.asarray(axis_error_batch,dtype=self.cp.float64)
            y=self.predict_batch_axis_error_device(p,q);self.synchronize()
            return self.cp.asnumpy(y).astype(np.float64,copy=False)
    def predict_batch_coefficients(self,params_batch,coefficients):
        p=self.parameters_to_device(params_batch)
        with self.device:
            a=self.cp.asarray(coefficients,dtype=self.cp.float64)
            y=self.predict_batch_coefficients_device(p,a);self.synchronize()
            return self.cp.asnumpy(y).astype(np.float64,copy=False)
    def predict_batch_profile(self,params_batch,controls):
        p=self.parameters_to_device(params_batch)
        with self.device:
            b=self.cp.asarray(controls,dtype=self.cp.float64)
            y=self.predict_batch_profile_device(p,b);self.synchronize()
            return self.cp.asnumpy(y).astype(np.float64,copy=False)

class OracleGpuView:
    backend_name="cuda_cupy_eq99x_high_order_oracle_view"
    def __init__(self,backend,curve):
        self.backend=backend;self.cp=backend.cp;self.device=backend.device
        q=np.asarray(curve,dtype=np.float64)
        if q.shape!=(backend.contract.reported_nm.size,) or np.any(~np.isfinite(q)):
            raise ValueError("invalid oracle curve")
        with self.device:self.curve_device=self.cp.asarray(q,dtype=self.cp.float64)
    def predict_batch_device(self,params_device):
        p=self.cp.asarray(params_device,dtype=self.cp.float64)
        if p.ndim==1:p=p[None,:]
        curves=self.cp.broadcast_to(self.curve_device[None,:],(p.shape[0],self.curve_device.size))
        return self.backend.predict_batch_axis_error_device(p,curves)
    def predict_batch(self,params):
        p=self.backend.parameters_to_device(params)
        with self.device:
            y=self.predict_batch_device(p)
            self.synchronize()
            return self.cp.asnumpy(y).astype(np.float64,copy=False)
    def memory_stats(self): return self.backend.memory_stats()
    def synchronize(self): return self.backend.synchronize()

class OracleCpuView:
    backend_name="cpu_numpy_eq99x_high_order_oracle_view"
    def __init__(self,backend,curve):
        self.backend=backend;self.curve=np.asarray(curve,dtype=np.float64)
    def predict_batch(self,params):
        p=np.asarray(params,dtype=np.float64)
        if p.ndim==1:p=p[None,:]
        return self.backend.predict_batch_axis_error(p,np.broadcast_to(self.curve[None,:],(len(p),len(self.curve))))
    def predict(self,params): return self.predict_batch(params)[0]
