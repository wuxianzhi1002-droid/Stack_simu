"""Repair test for coarse frequency sampling of small pupils.

Zero-padding changes pupil quadrature, not the original cavity grid. A scalar
intensity-only pupil approximation is deliberately NOT used: same E/flux
observable as the core model. Cropping is back onto the original spatial grid.
"""
import argparse
from pathlib import Path
import numpy as np
from spatial import Cavity
from run_tests import save
from spatial import circle_weights
from threadpoolctl import threadpool_limits
threadpool_limits(2)

def observe(c,e,na,padding):
    n=c.n; size=n*padding; pad=(size-n)//2
    ep=np.pad(e,((0,0),(pad,pad),(pad,pad)))
    f=2*np.pi*np.fft.fftfreq(size,c.dx);kx,ky=np.meshgrid(f,f)
    kz=np.sqrt((c.k*c.nr)**2-kx**2-ky**2)
    mask=(kx-c.kcentral[0])**2+(ky-c.kcentral[1])**2<=(c.k*na)**2
    ef=np.fft.fft2(ep)*mask
    ez=(kx*ef[0]+ky*ef[1])/kz
    uf=np.array([(kz*ef[0]+kx*ez)/c.k,(kz*ef[1]+ky*ez)/c.k])
    image=np.fft.ifft2(ef)[:,pad:pad+n,pad:pad+n]
    dual=np.fft.ifft2(uf)[:,pad:pad+n,pad:pad+n]
    roi=circle_weights(c.x,c.y,100e-6,sub=16)
    return np.sum(np.real(image*np.conj(dual))*roi)

def main(out):
    rows=[]
    for w in [200.,400.,600.]:
        for n,paddings in [(256,[1,2,4,8]),(512,[2,4])]:
            c=Cavity(w,n=n,beta_deg=(.0008,.0006));p=c.paths()
            total=np.sum(p*np.exp(1j*np.arange(len(p))*c.phi)[:,None,None,None],axis=0)
            for na in [.002,.0003]:
                for pad in paddings:
                    value=observe(c,total,na,pad)/observe(c,c.incident,na,pad)
                    row={'w_nm':w,'N':n,'padding':pad,'NA':na,'R':value};rows.append(row)
                    print('PUPIL',row,flush=True)
                    save(out/'pupil_refine.json',{'rows':rows,'scope':'Separate repair test. Not automatically substituted into the fullband unpadded Gram forward.'})

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args();main(Path(args.out))
