"""Independent read-only numerical consistency checks on both acquisition paths."""
from physics import *
from run_cases import FULL, V4_OUT
import numpy as np


def main():
    bundle,rad=initialize()
    geom=bundle['geometry']
    w=np.array([250.,252.,300.,400.,500.,600.])
    p=NOMINAL.copy()
    p[4]=0.
    a4={}
    a5={}
    result4=acquire(w,np.delete(p,4),geom,rad,stack='four',trace=a4,delta_T_K=.23,seed=6,**FULL)
    result5=acquire(w,p,geom,rad,stack='five',trace=a5,delta_T_K=.23,seed=6,**FULL)
    forward_check={field:float(np.max(np.abs(result4[field]-result5[field])))
                   for field in ('r_hat','sigma_r','opd_nom_nm','opd_true_nm')}
    forward_check['signal_frames_max_abs_e']=float(np.max(np.abs(
        a4['frames_after_monitor_e']-a5['frames_after_monitor_e'])))
    assert max(forward_check.values())==0.,forward_check

    old=read(V4_OUT/'blind_truth_table.json')['cases'][10]
    with np.load(V4_OUT/'blind_observations.npz',allow_pickle=False) as obs:
        idx=np.flatnonzero((obs['case_id']==10)&(obs['config']=='Opt250_Dopt_K10'))
        assert len(idx)==1
        idx=int(idx[0])
        old = v4.simulate_pzt_acquisition_v4(
            obs['wave_nm'][idx],old['theta_true'],geom,rad,seed=1010,
            delta_T_K=old['delta_T_K'],**FULL)
        rec=obs['r_hat_re'][idx]+1j*obs['r_hat_im'][idx]
        original={'case_id':10,'config':'Opt250_Dopt_K10',
                  'phasor_max_abs':float(np.max(np.abs(old['r_hat']-rec))),
                  'sigma_max_abs':float(np.max(np.abs(old['sigma_r']-obs['sigma_r'][idx])))}
    assert original['phasor_max_abs']<1e-11 and original['sigma_max_abs']<1e-11,original

    # At identical bounding indices only forward attenuation survives a uniform finite slab.
    wave=np.arange(249.8,600.21,.2)
    model=Cavity(wave,geom)
    n=barc_index(wave)
    _,t,R,T=model.rt(wave,np.stack((n,n,n)),[50.],0.)
    expected=np.exp(-4*np.pi*50*n.imag/wave)
    tmm_error=float(np.max(np.abs(expected-np.abs(t)**2)))
    assert float(np.max(R))<1e-20 and tmm_error<1e-13
    checks=dict(four_vs_zero_barc_full_RF_Tier1=forward_check,v4_frozen_HSQ_observation_replay=original,
                homogeneous_barc_tmm_intensity_max_abs_error=tmm_error,
                points=len(wave),support_nm=[float(wave.min()),float(wave.max())])
    write(OUT/'consistency_checks.json',checks)
    print(checks,flush=True)


if __name__=='__main__':
    main()
