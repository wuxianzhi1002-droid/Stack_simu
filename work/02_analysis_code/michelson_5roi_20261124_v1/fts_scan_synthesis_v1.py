"""Spectrum-bin to shared-OPD interferogram; slow-envelope physical representation.
Input is COMPLEX CROSS COEFFICIENT with fast OPD carrier removed, not normalized spectrum.
"""
import numpy as np
from scipy.interpolate import CubicSpline

def synthesize(cross_slow, dc_slow, slow_opd_m, opd_step_m=80e-9, n_opd=200001):
 """cross shape (slow, rfft-bin, ROI), already includes per-bin spectral weight.
 dc shape (slow, ROI), already integrated over wave number. Returns actual sampled
 real interferograms and DC. Fixed frequency bins are rfftfreq(n_opd, opd_step_m).
 """
 cross=np.asarray(cross_slow,dtype=complex);dc=np.asarray(dc_slow,dtype=float);slow=np.asarray(slow_opd_m,dtype=float);nf=n_opd//2+1
 if n_opd%2!=1 or cross.ndim!=3 or cross.shape[:2]!=(len(slow),nf) or dc.shape!=(len(slow),cross.shape[-1]):raise ValueError('Invalid input dimensions')
 opd=(np.arange(n_opd)-n_opd//2)*opd_step_m
 if opd[0]<slow[0]-1e-14 or opd[-1]>slow[-1]+1e-14:raise ValueError('slow support does not span scan')
 # Fourier sum of a positive-frequency analytic spectrum at each slow position.
 fringes=np.empty((len(slow),n_opd,cross.shape[-1]),float)
 for j in range(len(slow)):
  spectrum=np.zeros((n_opd,cross.shape[-1]),complex);spectrum[:nf]=cross[j]
  fringes[j]=2*np.fft.fftshift(np.fft.fft(spectrum,axis=0),axes=0).real
 def diagonal_interpolate(values):
  spline=CubicSpline(slow,values,axis=0);i=np.clip(np.searchsorted(slow,opd,side='right')-1,0,len(slow)-2);t=(opd-slow[i])[:,None];idx=np.arange(n_opd);c=spline.c
  return ((c[0,i,idx]*t+c[1,i,idx])*t+c[2,i,idx])*t+c[3,i,idx]
 fringe=diagonal_interpolate(fringes); dc_i=CubicSpline(slow,dc,axis=0)(opd);return opd,dc_i,fringe,dc_i+fringe

def recover(fringe):
 """Complex calibrated Fourier bins; phase reference must be separately supplied."""
 x=np.asarray(fringe);return np.fft.rfft(np.fft.ifftshift(x,axes=0),axis=0)

def reference_ratio(sample_fringe,reference_fringe,threshold=1e-12):
 s=recover(sample_fringe);r=recover(reference_fringe);ok=abs(r)>threshold*np.max(abs(r),axis=0);ratio=np.full(r.shape,np.nan+0j);np.divide(s,r,out=ratio,where=ok);return ratio,ok
