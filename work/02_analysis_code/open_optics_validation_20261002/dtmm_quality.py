"""Investigate a failed dtmm finite-beam gate; no production integration."""
import argparse,time
from pathlib import Path
import numpy as np
import dtmm
from run_validation import save,relative
from interfaces import rt

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args()
    out=Path(args.out);a=np.load(out/'dtmm_matched_fields.npz')
    incident=a['incident'];expected=a['expected'];waves=np.array([400.]);pixel=200.
    data=(np.array([100.]),np.full((1,64,64,3),16.),np.zeros((1,64,64,3)))
    f=np.fft.fftfreq(64,pixel)*400;bx,by=np.meshgrid(f,f)
    beta=np.hypot(bx,by);mask=beta<.8;phi=np.arctan2(by,bx);c=np.cos(phi);s=np.sin(phi)
    mat=np.array([np.ones(beta.size),np.full(beta.size,4),np.ones(beta.size)],complex)
    safe=np.where(mask,beta,0.).ravel()
    tp=rt(np.full(beta.size,400.),mat,[20000.],safe,'p')[1].reshape(beta.shape)
    ts=rt(np.full(beta.size,400.),mat,[20000.],safe,'s')[1].reshape(beta.shape)
    Ein=np.stack([np.squeeze(incident[...,0,:,:]),np.squeeze(incident[...,2,:,:])])
    X=np.fft.fft2(Ein[0]);Y=np.fft.fft2(Ein[1]);pp=X*c+Y*s;ss=-X*s+Y*c
    expected_t=np.stack([np.fft.ifft2(mask*(tp*pp*c-ts*ss*s)),np.fft.ifft2(mask*(tp*pp*s+ts*ss*c))])
    costheta=np.sqrt(1-np.where(mask,beta,0.)**2)
    def flux(E):
        X=np.fft.fft2(E[0]);Y=np.fft.fft2(E[1]);pp=X*c+Y*s;ss=-X*s+Y*c
        return np.sum(mask*(abs(pp)**2/costheta+abs(ss)**2*costheta))
    pin=flux(Ein)
    rows=[];dtmm.conf.set_verbose(0)
    # np.inf enumerates each angular member and was stopped after >10 minutes;
    # homogeneous reflection=1 has an exact Fourier-mode reference already.
    for quality in [1,3]:
        for passes in [25,49]:
            start=time.perf_counter();fin=(incident.copy(),waves,pixel)
            fout=dtmm.transfer_field(fin,data,beta=.2,phi=0.,reflection=1,diffraction=quality,npass=passes,method='2x2',nin=1,nout=1)
            r=fin[0]-incident;actual=np.stack([np.squeeze(r[...,0,:,:]),np.squeeze(r[...,2,:,:])])
            transmitted=np.stack([np.squeeze(fout[0][...,0,:,:]),np.squeeze(fout[0][...,2,:,:])])
            row={'diffraction':'inf' if np.isinf(quality) else quality,'passes':passes,
                 'relative_reflected_E_error':relative(actual,expected),'seconds':time.perf_counter()-start,
                 'R_plus_T_net':float((-dtmm.field.field2intensity(r).sum()+dtmm.field.field2intensity(fout[0]).sum())/dtmm.field.field2intensity(incident).sum()),
                 'relative_transmitted_E_error':relative(transmitted,expected_t),
                 'R_plus_T_from_E_angular_flux':float((flux(actual)+flux(transmitted))/pin),
                 'independent_R_plus_T_from_E_angular_flux':float((flux(expected)+flux(expected_t))/pin)}
            rows.append(row);print(row,flush=True);save(out/'dtmm_quality.json',rows)
            np.savez_compressed(out/f'dtmm_quality_{quality}_{passes}.npz',actual=actual,expected=expected)

if __name__=='__main__':main()
