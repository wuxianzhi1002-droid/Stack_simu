"""Isolated 2D vector angular-spectrum tilted cavity and ideal relay.

SI lengths internally, vacuum wavelengths; exp(-i wt). RF is z=0, wafer
z=L+tan(beta_x)*x+tan(beta_y)*y. Fields are global tangential Ex,Ey.
No RF upper face, real coating, real relay prescription or rough surface.
"""
from pathlib import Path
import sys
import numpy as np
import finufft

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'work/02_analysis_code/open_optics_validation_20261002'))
from interfaces import indices, rt, cavity_terms

P = np.array([100000.,30.,10.,40.,40.])

def circle_weights(x,y,radius,center=(0.,0.),sub=8):
    dx=x[0,1]-x[0,0]; a=np.zeros_like(x)
    for ox in (np.arange(sub)+.5)/sub-.5:
        for oy in (np.arange(sub)+.5)/sub-.5:
            a+=((x+ox*dx-center[0])**2+(y+oy*dx-center[1])**2<=radius**2)
    return a/sub**2

class Cavity:
    def __init__(self,wavelength_nm,n=256,side_m=1.6e-3,beta_deg=(.001,0.),
                 theta_deg=(.1,0.),parameters_nm=P,beam_diameter_m=1e-3,beam_profile='hard'):
        self.w=wavelength_nm; self.n=n; self.side=side_m; self.dx=side_m/n
        self.p=np.array(parameters_nm); self.L=self.p[0]*1e-9
        self.k=2*np.pi/(wavelength_nm*1e-9); self.nr=indices([wavelength_nm])[0,0].real
        ax=(np.arange(n)-n//2)*self.dx; self.x,self.y=np.meshgrid(ax,ax)
        f=2*np.pi*np.fft.fftfreq(n,self.dx); self.kx,self.ky=np.meshgrid(f,f)
        self.kz=np.sqrt(self.k**2-self.kx**2-self.ky**2)
        if not np.all(np.isfinite(self.kz)): raise ValueError('Evanescent grid not supported')
        self.krz=np.sqrt((self.k*self.nr)**2-self.kx**2-self.ky**2)
        kt=np.hypot(self.kx,self.ky); self.cp=np.divide(self.kx,kt,out=np.ones_like(kt),where=kt>0)
        self.sp=np.divide(self.ky,kt,out=np.zeros_like(kt),where=kt>0)
        self.theta=np.deg2rad(theta_deg); self.kcentral=self.k*np.sin(self.theta)
        self.phi=2*self.L*np.sqrt(self.k**2-np.sum(self.kcentral**2))
        self.normal=np.array([-np.tan(np.deg2rad(beta_deg[0])),-np.tan(np.deg2rad(beta_deg[1])),1.])
        self.normal/=np.linalg.norm(self.normal)
        self.ki=np.array([self.kx,self.ky,self.kz]); dot=np.einsum('i,iyx->yx',self.normal,self.ki)
        self.ko=self.ki-2*self.normal[:,None,None]*dot
        # Stable s/p bases, including the normal-incidence limit.
        s=np.cross(self.normal,self.ki.transpose(1,2,0)).transpose(2,0,1)
        sn=np.linalg.norm(s,axis=0); good=sn>1e-10*self.k
        s[:,good]/=sn[good]; s[:,~good]=np.array([0.,1.,0.])[:,None]
        pi=np.cross(s.transpose(1,2,0),(self.ki/self.k).transpose(1,2,0)).transpose(2,0,1)
        po=np.cross(s.transpose(1,2,0),(self.ko/self.k).transpose(1,2,0)).transpose(2,0,1)
        tr=np.sqrt(np.maximum(0.,1-(dot/self.k)**2))
        ni=indices([wavelength_nm])[1:,:,None]
        rp=rt(np.full((n,n),wavelength_nm),ni,self.p[1:],tr,'p')[0]
        rs=rt(np.full((n,n),wavelength_nm),ni,self.p[1:],tr,'s')[0]
        self.J=np.empty((2,2,n,n),complex)
        for j in range(2):
            ei=np.zeros((3,n,n)); ei[j]=1; ei[2]=-self.ki[j]/self.kz
            ap=np.sum(ei*pi,axis=0); ass=np.sum(ei*s,axis=0)
            # Tangential p reflection coefficient is minus the reflected p basis coefficient.
            self.J[:,j]=(-rp*ap)[None]*po[:2]+(rs*ass)[None]*s[:2]
        self.wafer_phase=np.exp(1j*((self.kz-self.ko[2])*self.L-self.phi))
        self.origin=np.exp(-1j*(self.kx+self.ky)*ax[0])/n**2
        self.plan=finufft.Plan(1,(n,n),n_trans=2,eps=1e-12,isign=1,dtype='complex128',nthreads=2)
        self.plan.setpts(np.ascontiguousarray((self.ko[1]*self.dx).ravel()),
                         np.ascontiguousarray((self.ko[0]*self.dx).ravel()))
        self.boundary={}
        for pol in ['p','s']:
            qa=self.k/self.kz if pol=='p' else self.kz/self.k
            qr=self.nr**2*self.k/self.krz if pol=='p' else self.krz/self.k
            r=(qr-qa)/(qr+qa)
            for name,v in [('r0',r),('rb',-r),('td',2*qr/(qr+qa)),('tu',2*qa/(qr+qa))]:
                self.boundary.setdefault(name,{})[pol]=v
        # Area-antialiased amplitude top-hat is a declared illumination assumption.
        if beam_profile=='hard':
            amplitude=np.sqrt(circle_weights(self.x,self.y,beam_diameter_m/2,sub=8))
        elif beam_profile=='supergaussian8':
            amplitude=np.exp(-(np.hypot(self.x,self.y)/(beam_diameter_m/2))**8)
        else:raise ValueError('Unknown explicit illumination profile')
        self.incident=np.zeros((2,n,n),complex)
        self.incident[0]=amplitude*np.exp(1j*(self.kcentral[0]*self.x+self.kcentral[1]*self.y))
        self._last_image=None

    def boundary_apply(self,e,name):
        a=self.boundary[name]; p=e[0]*self.cp+e[1]*self.sp; s=-e[0]*self.sp+e[1]*self.cp
        return np.array([a['p']*p*self.cp-a['s']*s*self.sp,a['p']*p*self.sp+a['s']*s*self.cp])

    def wafer(self,ef):
        c=np.einsum('ijyx,jyx->iyx',self.J,ef)*self.wafer_phase*self.origin
        return self.plan.execute(np.ascontiguousarray(c.reshape(2,-1)))

    def paths(self,returns=12):
        """Carrier-factored paths, prompt index 0; actual field=sum E_j exp(i*j*phi)."""
        fi=np.fft.fft2(self.incident)
        paths=[np.fft.ifft2(self.boundary_apply(fi,'r0'))]
        down=self.boundary_apply(fi,'td')
        for j in range(returns):
            up=np.fft.fft2(self.wafer(down))
            paths.append(np.fft.ifft2(self.boundary_apply(up,'tu')))
            down=self.boundary_apply(up,'rb')
        return np.array(paths)

    def image(self,e,na=.0125,focus_depth_m=0.,axis_theta_deg=(.1,0.)):
        """Ideal RF-lower-plane conjugate. Optional air-equivalent defocus is explicit.

        M=-.25 changes coordinates and amplitude, not this object-referred array.
        No lens aberrations or commercial objective properties are claimed.
        """
        axis=self.k*np.sin(np.deg2rad(axis_theta_deg))
        pupil=(self.kx-axis[0])**2+(self.ky-axis[1])**2<=(self.k*na)**2
        transfer=pupil*np.exp(-1j*(self.kz-self.k)*focus_depth_m)
        ef=np.fft.fft2(e)*transfer
        ez=(self.kx*ef[...,0,:,:]+self.ky*ef[...,1,:,:])/self.krz
        uf=np.stack(((self.krz*ef[...,0,:,:]+self.kx*ez)/self.k,
                     (self.krz*ef[...,1,:,:]+self.ky*ez)/self.k),axis=-3)
        return np.fft.ifft2(ef),np.fft.ifft2(uf)

    def gram(self,paths,roi_diameter_m=200e-6,roi_center_m=(0.,0.),na=.0125,focus_depth_m=0.,sub=8):
        mask=circle_weights(self.x,self.y,roi_diameter_m/2,roi_center_m,sub)
        key=(paths.__array_interface__['data'][0],paths.shape,na,focus_depth_m)
        if self._last_image is None or self._last_image[0]!=key:
            e,u=self.image(paths,na,focus_depth_m)
            inc,iu=self.image(self.incident,na,focus_depth_m)
            self._last_image=(key,paths,e,u,inc,iu)
        _,_,e,u,inc,iu=self._last_image
        ref=np.sum(np.real(inc*np.conj(iu))*mask)
        selected=mask>0; weight=np.sqrt(mask[selected])
        a=(e[:,:,selected]*weight).reshape(len(paths),-1)
        b=(u[:,:,selected]*weight).reshape(len(paths),-1)
        cross=a@b.conj().T
        return (cross+cross.conj().T)/2/ref

    def intensity(self,paths,**kwargs):
        g=self.gram(paths,**kwargs); v=np.exp(1j*np.arange(len(paths))*self.phi)
        return float(np.real(v@g@v.conj()))

def reconstruct(grams,wavelength_nm,gap_nm=100000.,theta_deg=(.1,0.)):
    w=np.asarray(wavelength_nm); theta=np.deg2rad(theta_deg)
    phase=4*np.pi*gap_nm*np.sqrt(1-np.sum(np.sin(theta)**2))/w
    v=np.exp(1j*np.arange(grams.shape[-1])[None,:]*phase[:,None])
    return np.real(np.einsum('ni,nij,nj->n',v,grams,v.conj()))

def central_amplitudes(wavelength_nm,npaths=13):
    """Known TMM path factors: do not approximate dispersive film phase by spline."""
    w=np.atleast_1d(wavelength_nm)
    r0,rb,td,tu,rw,cos=cavity_terms(w,P[1:])
    a=np.empty((len(w),npaths),complex);a[:,0]=r0
    a[:,1:]=(td*tu*rw)[:,None]*(rb*rw)[:,None]**np.arange(npaths-1)[None,:]
    return a

def remove_central_factors(grams,wavelength_nm):
    a=central_amplitudes(wavelength_nm,grams.shape[-1])
    factors=a[:,:,None]*a[:,None,:].conj()
    return grams/factors[:,None,:,:]

def restore_central_factors(geometry,wavelength_nm):
    a=central_amplitudes(wavelength_nm,geometry.shape[-1])
    return geometry*(a[:,:,None]*a[:,None,:].conj())[:,None,:,:]
