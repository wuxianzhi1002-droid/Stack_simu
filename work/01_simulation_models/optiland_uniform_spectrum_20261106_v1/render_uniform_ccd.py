"""Render a uniform-in-wavelength synthetic science CCD using cached native ray kernels."""
import argparse, csv, json, math, time, hashlib, sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path(__file__).resolve().parents[3]
OLD=ROOT/"work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1"
ORDERS=ROOT/"work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv"
N=2048; PITCH=.0135; TEXP=.1; GAIN=2.; BIAS=100.; DARK=.02; READ=3.; QE=.8
ETA=lambda x:.25*(1+.20*np.cos(2*np.pi*(x-200)/400))
H=6.62607015e-34; C=299792458.
P_TOTAL=4.807323954473517e-10; S0=P_TOTAL/400.0

def read_intervals():
    with ORDERS.open(encoding="utf-8-sig",newline="") as f:
        return sorted([(int(r["order"]),float(r["lambda_min_nm"]),float(r["lambda_max_nm"])) for r in csv.DictReader(f)],key=lambda q:q[1])
def render(step_max,tag):
    t0=time.time(); intervals=read_intervals()
    power=np.zeros((N,N),np.float64); electrons=np.zeros_like(power)
    budget={k:0. for k in ["input_W","eta_loss_W","optical_loss_W","geometric_clip_W","science_deposited_W"]}
    summaries=[]; samples_total=0
    for m,lo,hi in intervals:
        z=np.load(OLD/f"native_anchors/order_{m:03d}_anchors.npz")
        aw=np.asarray(z["wavelength_nm"],float); coords=np.asarray(z["coords_mm"],float); trans0=np.asarray(z["ray_transmission"],float); rw=np.asarray(z["ray_weights"],np.float64); rw/=rw.sum()
        interp=PchipInterpolator(aw,coords,axis=0,extrapolate=False); ti=PchipInterpolator(aw,trans0,axis=0,extrapolate=False)
        n=int(np.ceil((hi-lo)/step_max)); step=(hi-lo)/n; wavelengths=lo+(np.arange(n,dtype=np.float64)+.5)*step
        order_in=0.;order_dep=0.
        print(f"order {m}: {n} cells, actual d_lambda={step:.12g} nm",flush=True)
        for lam in wavelengths:
            pin=S0*step; eta=float(ETA(lam)); after=pin*eta
            xy=interp(lam); tr=np.clip(ti(lam),0,1)
            ix=np.floor(xy[:,0]/PITCH+N/2).astype(np.int64); iy=np.floor(xy[:,1]/PITCH+N/2).astype(np.int64)
            inside=(ix>=0)&(ix<N)&(iy>=0)&(iy<N); good=inside&(tr>0)
            wg=rw*tr; total=min(1.,max(0.,float(np.dot(rw,tr)))); onsite=min(total,max(0.,float(np.dot(wg,inside)))); deposit=min(onsite,max(0.,float(np.dot(wg,good))))
            budget["input_W"]+=pin; budget["eta_loss_W"]+=pin-after; budget["optical_loss_W"]+=after*(1-total); budget["geometric_clip_W"]+=after*max(0.,total-onsite); budget["science_deposited_W"]+=after*deposit
            if np.any(good):
                ids=iy[good]*N+ix[good]; w=wg[good]; np.add.at(power.ravel(),ids,after*w)
                ephoton=H*C/(lam*1e-9); np.add.at(electrons.ravel(),ids,after*w*QE*TEXP/ephoton)
            order_in+=pin; order_dep+=after*deposit
        samples_total+=n;summaries.append({"order_m":m,"lambda_lo_nm":lo,"lambda_hi_nm":hi,"cell_count":n,"actual_cell_nm":step,"input_power_W":order_in,"deposited_power_W":order_dep})
    adu=(electrons+TEXP*DARK+BIAS*GAIN)/GAIN
    path=Path(__file__).resolve().parent/f"science_ccd_uniform_{tag}.npz"
    np.savez_compressed(path,pixel_power_W=power,expected_electrons=electrons,expected_ADU=adu,exposure_s=TEXP,gain_e_per_ADU=GAIN,bias_ADU=BIAS,dark_e_per_pixel_s=DARK,read_noise_e_rms=READ,qe=QE,continuum_step_max_nm=step_max,S0_W_per_nm=S0,line_count=0)
    budget.update({"status":"RENDERED_NEW_UNIFORM_SYNTHETIC_CCD","tag":tag,"requested_max_step_nm":step_max,"sample_count":samples_total,"line_count":0,"S0_W_per_nm":S0,"analytic_input_power_W":P_TOTAL,"deposited_expected_electrons":float(electrons.sum()),"deposited_pixel_power_W_sum":float(power.sum()),"expected_ADU_sum_including_bias_dark":float(adu.sum()),"elapsed_s":time.time()-t0,"energy_residual_W":budget["input_W"]-budget["eta_loss_W"]-budget["optical_loss_W"]-budget["geometric_clip_W"]-budget["science_deposited_W"],"orders":summaries,"reused_native_anchor_dir":"work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/native_anchors","forward_model":"New wavelength-cell midpoint integration over cached native geometric ray kernels; per-wavelength photon energy hc/lambda; ray area weights and transmission; single ideal FSR route.","scope":"Synthetic noiseless expected CCD; no camera measurement, no wave PSF, no optical retrace."})
    bp=Path(__file__).resolve().parent/f"energy_budget_uniform_{tag}.json";bp.write_text(json.dumps(budget,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in budget.items() if k!="orders"},indent=2),flush=True)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--max-step-nm",type=float,required=True);ap.add_argument("--tag",required=True);a=ap.parse_args();render(a.max_step_nm,a.tag)
