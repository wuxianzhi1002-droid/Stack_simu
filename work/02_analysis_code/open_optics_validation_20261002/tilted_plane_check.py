"""Independent 1-D exact plane-wave reflection at a tilted, planar wafer.

Analytic wave-vector reflection + direct nonuniform Fourier synthesis;
compares the low-NA phase-screen cavity at identical RF planes. Film
coefficients use the angle relative to the wafer normal. No gridded tilted
interface/voxel approximation. This does not validate a 2-D relay or RF top.
"""
import argparse,time
from pathlib import Path
import numpy as np
from interfaces import indices,rt
from run_validation import save,relative,P

def solve(N,beta_deg,center_um=0.,wave_nm=400.,returns=16):
    side=.002;dx=side/N;x=(np.arange(N)-N//2)*dx
    k=2*np.pi/(wave_nm*1e-9);kx=2*np.pi*np.fft.fftfreq(N,dx);kz=np.sqrt(k*k-kx*kx)
    slope=np.tan(np.deg2rad(beta_deg));nn=np.array([-slope,1.])/np.sqrt(1+slope*slope)
    dot=kx*nn[0]+kz*nn[1];ox=kx-2*dot*nn[0];oz=kz-2*dot*nn[1]
    # Spectrum is for physical x origin, while FFT assumes sample index origin.
    filmn=indices(np.full(N,wave_nm))[1:]
    relative_t=(kx*nn[1]-kz*nn[0])/k
    rw=rt(np.full(N,wave_nm),filmn,P[1:],relative_t)[0]*(-oz/kz)
    # Reflection of each plane wave at z=L+slope*x, evaluated back at z=0.
    matrix=np.exp(1j*x[:,None]*ox[None,:])*np.exp(1j*(kz-oz)*1e-4)[None,:]*rw[None,:]/N
    deorigin=np.exp(-1j*kx*x[0])
    def exact_reflect(e):return matrix@(np.fft.fft(e)*deorigin)
    H=np.exp(1j*kz*1e-4)
    def prop(e):return np.fft.ifft(np.fft.fft(e)*H)
    theta=np.deg2rad(.1);rwcentral=rt(np.array([wave_nm]),indices([wave_nm])[1:],P[1:],np.sin(theta))[0].item()
    screen=np.exp(2j*k*np.cos(theta)*slope*x)
    def approx_reflect(e):return prop(prop(e)*screen*rwcentral)
    nref=indices([wave_nm])[0,0];qref=nref/np.sqrt(1-(kx/k/nref)**2);qair=k/kz
    r0=(qref-qair)/(qref+qair);rb=-r0;td=2*qref/(qref+qair);tu=2*qair/(qref+qair)
    def diagonal(e,t):return np.fft.ifft(np.fft.fft(e)*t)
    inc=(abs(x)<=.0005)*np.exp(1j*k*np.sin(theta)*x)
    answers=[]
    for operator in [exact_reflect,approx_reflect]:
        e=diagonal(inc,td);total=diagonal(inc,r0)
        for _ in range(returns):
            r=operator(e);total+=diagonal(r,tu);e=diagonal(r,rb)
        answers.append(total)
    roi=abs(x-center_um*1e-6)<=100e-6
    exact,approx=answers
    phase=np.angle(np.vdot(exact[roi],approx[roi]));hint=phase/(2*k*np.cos(theta))*1e9
    return {'N':N,'beta_deg':beta_deg,'wave_nm':wave_nm,'ROI_center_um':center_um,
       'ROI_complex_relative_error':relative(approx[roi],exact[roi]),
       'whole_box_complex_relative_error':relative(approx,exact),
       'ROI_R_difference':float((np.sum(abs(approx[roi])**2)-np.sum(abs(exact[roi])**2))/np.sum(abs(inc[roi])**2)),
       'complex_field_phase_difference_rad':float(phase),
       'phase_over_2k_equivalent_nm_NOT_inverted_height':float(hint),
       'central_reflected_angle_deg':float(np.rad2deg(np.arctan2(np.sin(theta+2*np.deg2rad(beta_deg)),np.cos(theta+2*np.deg2rad(beta_deg)))))}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);a=ap.parse_args();out=Path(a.out)
    rows=[]
    for N in [256,512,1024]:
        for beta in [-.001,0.,.001]:
            row=solve(N,beta);rows.append(row);print(row,flush=True)
    save(out/'tilted_plane_check.json',{'model':'1D exact tilted infinite plane + angle-dependent multilayer p reflection + RF scattering; same discrete input angular spectrum',
        'comparison':'scalar central-angle phase screen, 16 returns, 1mm slit analogue and 200um ROI',
        'rows':rows,'full_2D_circular_aperture_relay_RF_top_validated':False})

if __name__=='__main__':main()
