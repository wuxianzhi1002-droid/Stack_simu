"""CuPy complex128 ZoomFFT, SciPy ZoomFFT conventions and FFT length."""
import cupy as cp
from scipy.fft import next_fast_len
class GpuZoomFFT:
 def __init__(self,n,fn,m=None,fs=2):
  self.n=int(n);self.m=int(m if m is not None else n);f1,f2=fn;self.nfft=next_fast_len(self.n+self.m-1);k=cp.arange(max(self.m,self.n),dtype=cp.float64);scale=(f2-f1)/fs;wk2=cp.exp((-1j*cp.pi*scale/self.m)*k*k);self.aw=cp.exp((-2j*cp.pi*f1/fs)*k[:self.n])*wk2[:self.n];self.fw=cp.fft.fft(1/cp.concatenate((wk2[self.n-1:0:-1],wk2[:self.m])),n=self.nfft);self.wk=wk2[:self.m];self.ys=slice(self.n-1,self.n+self.m-1)
 def __call__(self,x,axis=-1):
  if x.shape[axis]!=self.n:raise ValueError('CZT input length mismatch')
  v=cp.moveaxis(x,axis,-1);z=cp.fft.ifft(self.fw*cp.fft.fft(v*self.aw,n=self.nfft,axis=-1),axis=-1);return cp.moveaxis(z[...,self.ys]*self.wk,-1,axis)
