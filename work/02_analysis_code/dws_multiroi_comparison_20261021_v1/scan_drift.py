"""Conditional scan and four-hour zero-drift study for frozen ROI + three-fiber DWS.

Uses static comparison.json and its declared assumptions. No physical device data.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
from scipy.signal import welch
import compare

DEG_TO_NRAD=np.pi/180*1e9

def allan(x,m):
    blocks=np.asarray(x[:len(x)//m*m]).reshape(-1,m).mean(axis=1)
    return float(np.sqrt(np.mean(np.diff(blocks)**2)/2)) if len(blocks)>1 else None

def run(previous):
    dws=previous['dws']; roi=previous['roi']
    c=compare.C; truth=np.array(c['mirror_truth_deg'])
    K=np.asarray(dws['K_rad_per_degree']); P=np.eye(3)-np.ones((3,3))/3
    A=np.linalg.pinv(P@K)@P
    h0,_=compare.complex_fiber([0.,0.])
    scans=[]
    for axis in (0,1):
        for offset in np.array([-1e-3,-1e-4,0.,1e-4,1e-3]):
            theta=truth.copy();theta[axis]+=offset
            h,_=compare.complex_fiber(theta)
            estimate=A@np.angle(h*np.conj(h0))
            scans.append({'axis':axis,'offset_deg':float(offset),
                          'bias_nrad':((estimate-theta)*DEG_TO_NRAD).tolist()})
    # Both methods observe the same fixed physical angle at t=0..4 h.
    # The environmental trajectories below are assumptions, not measurements.
    minutes=np.arange(0,241,dtype=float)
    rng=np.random.default_rng(c['seed']+2)
    dws0=np.array(dws['shot_sigma_nrad_analytic'])/np.sqrt(60.)
    roi0=np.array(roi['white_noise_scenarios'][1]['angle_sigma_nrad_analytic'])
    roi_gain=np.array(roi['one_channel_gain_1e_minus4_angle_shift_nrad'][2])
    dws_values=[];roi_values=[]
    for f in minutes/240:
        h,_=compare.complex_fiber(truth,shift_m=(50e-6*f,0.),Rm=1.-0.2*f,Rr=1.)
        dws_values.append(((A@np.angle(h*np.conj(h0))-truth)*DEG_TO_NRAD).tolist())
        roi_values.append((np.array(roi['white_noise_scenarios'][1]['angle_bias_nrad'])+f*roi_gain).tolist())
    dws_values=np.asarray(dws_values)+rng.normal(0,dws0,(len(minutes),2))
    roi_values=np.asarray(roi_values)+rng.normal(0,roi0,(len(minutes),2))
    report={}
    for name,data in [('dws',dws_values),('roi',roi_values)]:
        stats=[]
        for j in range(2):
            z=data[:,j]
            fs=1/60
            freq,p=welch(z,fs=fs,nperseg=64,detrend='linear')
            k=int(np.argmin(abs(freq-1e-3)))
            stats.append({'start_nrad':float(z[0]),'end_nrad':float(z[-1]),
                          'peak_to_peak_nrad':float(np.ptp(z)),
                          'std_nrad':float(np.std(z,ddof=1)),
                          'allan_nrad_at_60s':allan(z,1),
                          'allan_nrad_at_600s':allan(z,10),
                          'asd_nrad_per_sqrt_Hz_near_1mHz':float(np.sqrt(p[k])),
                          'asd_frequency_Hz':float(freq[k])})
        report[name]=stats
    return {'assumptions':{'duration_h':4,'sample_period_s':60,
                            'dws_shift_end_um':50,'dws_Rm_start_end_m':[1.,0.8],
                            'roi_Xplus_gain_end':1e-4,
                            'roi_white_sigma_per_spectral_sample_at_60s':1e-4,
                            'dws_power_W_per_fiber':c['detector_power_W_per_fiber'],
                            'dws_visibility':c['visibility'],
                            'time_series_is_conditional':True},
            'scan':scans,'fixed_angle_drift':report}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--previous',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    if args.output.exists(): raise SystemExit('Choose a new output path')
    previous=json.loads(args.previous.read_text(encoding='utf-8'))
    result=run(previous)
    result['previous_sha256']=hashlib.sha256(args.previous.read_bytes()).hexdigest()
    result['runner_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'output':str(args.output),'drift':result['fixed_angle_drift'],
                      'scan_max_abs_bias_nrad':float(np.max(np.abs([r['bias_nrad'] for r in result['scan']])))},indent=2))
if __name__=='__main__':main()
