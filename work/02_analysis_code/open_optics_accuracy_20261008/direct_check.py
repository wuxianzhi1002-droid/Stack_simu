"""Explicit two-transform sums independently verify receiver Gram pipeline."""
from types import SimpleNamespace
import numpy as np
from receiver import disk,gram
from run import save

n=32;side=.0016;dx=side/n;k=2*np.pi/400e-9;nr=1.46
x,y=np.meshgrid((np.arange(n)-n//2)*dx,(np.arange(n)-n//2)*dx)
axis=np.array([k*np.sin(np.deg2rad(.1)),0.])
incident=np.array([np.exp(-(x*x+y*y)/(2e-4)**2),.1j*np.exp(-(x*x+y*y)/(2e-4)**2)])
incident*=np.exp(1j*(axis[0]*x+axis[1]*y))
paths=np.array([(.31+.12j)*incident,incident*np.exp(1j*1200*x)[None]])
c=SimpleNamespace(incident=incident,x=x,y=y,kcentral=axis,side=side,dx=dx,k=k,nr=nr)
tested=gram(c,paths,.0003,8,32,8,32)
fields=np.concatenate((paths,incident[None]))*np.exp(-1j*(axis[0]*x+axis[1]*y))[None,None]
qx,qy,qw=disk(k*.0003,8,32)
forward=np.exp(-1j*(x.ravel()[:,None]*qx+y.ravel()[:,None]*qy))
spectra=(fields.reshape(6,-1)@forward).reshape(3,2,-1)*dx**2
kx,ky=qx+axis[0],qy+axis[1];kz=np.sqrt((k*nr)**2-kx*kx-ky*ky)
ez=(kx*spectra[:,0]+ky*spectra[:,1])/kz
dual=np.stack(((kz*spectra[:,0]+kx*ez)/k,(kz*spectra[:,1]+ky*ez)/k),axis=1)
rx,ry,rw=disk(100e-6,8,32)
inverse=np.exp(1j*(qx[:,None]*rx+qy[:,None]*ry))
e=((spectra*qw/(2*np.pi)**2).reshape(6,-1)@inverse).reshape(3,2,-1)
u=((dual*qw/(2*np.pi)**2).reshape(6,-1)@inverse).reshape(3,2,-1)
cross=np.einsum('icq,jcq,q->ij',e,u.conj(),rw)
flux=(cross+cross.conj().T)/2
direct=flux[:-1,:-1]/flux[-1,-1].real
error=float(np.max(abs(tested-direct))/np.max(abs(direct)))
save('receiver_direct_sum.json',dict(relative_complex_gram_error=error,passed=error<1e-10,
     scope='Independent explicit finite sums through both transforms and vector ROI flux; not continuum-space convergence.'))
assert error<1e-10
print('DIRECT PIPELINE',error,flush=True)
