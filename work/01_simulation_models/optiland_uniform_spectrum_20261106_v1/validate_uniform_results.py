"""Validate uniform-spectrum extraction, energy/photon budgets and mesh sensitivity."""
import csv,json,math,hashlib
from pathlib import Path
import numpy as np
from scipy.integrate import quad
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
ORDER_CSV=ROOT/"work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv"
P_TOTAL=4.807323954473517e-10; S0=P_TOTAL/400.; H=6.62607015e-34; C=299792458.;QE=.8;T=.1;GAIN=2.;BIAS=100.;DARK=.02;NPIX=2048**2
ETA=lambda x:.25*(1+.20*np.cos(2*np.pi*(x-200)/400))
def readcsv(p):
 with Path(p).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def writecsv(p,rows):
 with Path(p).open("w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def load(tag):
 rows=readcsv(OUT/f"recovered_uniform_{tag}.csv"); x=np.array([float(r["lambda_nm"]) for r in rows]);y=np.array([float(r["power_W_per_nm"]) for r in rows]);bp=np.array([float(r["power_bin_W"]) for r in rows]);valid=np.array([r["flags"]=="OK" for r in rows]);return rows,x,y,bp,valid
def main():
 intervals={int(r["order"]):(float(r["lambda_min_nm"]),float(r["lambda_max_nm"])) for r in readcsv(ORDER_CSV)}
 rowsf,xf,yf,bpf,vf=load("step0025");rowsc,xc,yc,bpc,vc=load("step005")
 if len(xf)!=40000 or not np.array_equal(xf,xc):raise RuntimeError("Output must use common 40,000 bins")
 # Full-band truth input is constant power density, with no lines.
 input_rows=[{"lambda_nm":float(x),"bin_lo_nm":float(x-.005),"bin_hi_nm":float(x+.005),"input_power_W_per_nm":S0,"input_power_bin_W":S0*.01,"line_count":0} for x in xf]
 writecsv(OUT/"input_spectrum_uniform.csv",input_rows)
 resid=yf-S0;rel=resid/S0;interior=(xf>200.1)&(xf<599.9)&vf
 total=float(np.sum(bpf));total_error=total/P_TOTAL-1.;rms=float(np.sqrt(np.mean(rel[interior]**2)));maxrel=float(np.max(np.abs(rel[interior])))
 order_rows=[]
 for m,(lo,hi) in sorted(intervals.items()):
  q=(xf>=lo)&(xf<hi)&vf
  rr=rel[q]
  order_rows.append({"order_m":m,"lambda_lo_nm":lo,"lambda_hi_nm":hi,"valid_bins":int(q.sum()),"relative_RMS":float(np.sqrt(np.mean(rr**2))) if rr.size else float("nan"),"max_abs_relative_error":float(np.max(np.abs(rr))) if rr.size else float("nan"),"mean_relative_error":float(np.mean(rr)) if rr.size else float("nan")})
 writecsv(OUT/"uniform_metrics_by_order.csv",order_rows)
 joins=[]
 by_wavelength=sorted([(m,lo,hi) for m,(lo,hi) in intervals.items()],key=lambda z:z[1])
 for prev,cur in zip(by_wavelength[:-1],by_wavelength[1:]):
  a,_,hi0=prev;b,lo1,_=cur;lam=.5*(hi0+lo1)
  q=(xf>=lam-.1)&(xf<=lam+.1)&vf; rr=rel[q]
  joins.append({"orders":[a,b],"join_nm":lam,"window_nm":[lam-.1,lam+.1],"valid_bins":int(q.sum()),"relative_RMS":float(np.sqrt(np.mean(rr**2))),"max_abs_relative_error":float(np.max(np.abs(rr))),"mean_relative_error":float(np.mean(rr))})
 writecsv(OUT/"uniform_fsr_edge_metrics.csv",joins)
 # Analytical expected photon/electron budget at detector before geometric clipping.
 optical_W=quad(lambda x:S0*ETA(x),200.,600.,epsabs=1e-24,epsrel=1e-12,limit=100)[0]
 electrons=quad(lambda x:S0*ETA(x)*(x*1e-9)/(H*C),200.,600.,epsabs=1e-8,epsrel=1e-12,limit=100)[0]*QE*T
 adu_expected=(electrons+NPIX*(T*DARK+BIAS*GAIN))/GAIN
 e_f=json.loads((OUT/"energy_budget_uniform_step0025.json").read_text(encoding="utf-8"));e_c=json.loads((OUT/"energy_budget_uniform_step005.json").read_text(encoding="utf-8"))
 fine=np.load(OUT/"science_ccd_uniform_step0025.npz")["pixel_power_W"];coarse=np.load(OUT/"science_ccd_uniform_step005.npz")["pixel_power_W"]
 image_l1=float(np.sum(np.abs(fine-coarse))/np.sum(np.abs(fine)));image_l2=float(np.linalg.norm(fine-coarse)/np.linalg.norm(fine))
 spectral_delta=(yf-yc)/S0
 summary={"task_id":"TASK_OPTILAND_UNIFORM_SPECTRUM_20261106_01","status":"PASS_UNIFORM_SPECTRUM_L2" if (vf.all() and abs(total_error)<.01 and rms<.02 and maxrel<.05) else "FAIL_OR_INCOMPLETE_UNIFORM_SPECTRUM_L2","scope":"Uniform spectral power-density recovery using a newly rendered geometric synthetic CCD and reused independent flat/calibration; not camera measurement or resolution test.","input":{"lambda_nm":[200.,600.],"S0_W_per_nm":S0,"total_power_W":P_TOTAL,"line_count":0,"line_count_verified_in_both_frames":e_f["line_count"]==0 and e_c["line_count"]==0,"definition":"Constant optical power per unit wavelength (not constant photon density)."},"coverage":{"bins":len(xf),"valid_bins":int(vf.sum()),"invalid_bins":int((~vf).sum()),"bin_width_nm":.01},"recovery":{"integrated_power_W":total,"relative_integrated_power_error":total_error,"interior_range_nm":[200.1,599.9],"interior_bins":int(interior.sum()),"relative_flatness_RMS":rms,"relative_flatness_max_abs":maxrel,"worst_order":max(order_rows,key=lambda z:z["relative_RMS"]),"fsr_join_windows":joins,"gates":{"all_40000_bins_valid":bool(vf.all()),"integrated_error_lt_1pct":abs(total_error)<.01,"interior_relative_RMS_lt_2pct":rms<.02,"interior_relative_max_lt_5pct":maxrel<.05}},"analytic_budget":{"input_power_W":P_TOTAL,"optical_power_before_geometric_clipping_W":optical_W,"expected_photoelectrons_before_geometric_clipping":electrons,"expected_total_ADU_including_bias_dark":adu_expected,"fine_frame_deposited_power_W":e_f["science_deposited_W"],"fine_frame_power_error_vs_analytic_optical_W":e_f["science_deposited_W"]-optical_W,"fine_frame_expected_electrons":e_f["deposited_expected_electrons"],"fine_frame_electron_error_vs_analytic":e_f["deposited_expected_electrons"]-electrons,"fine_frame_ADU_sum":e_f["expected_ADU_sum_including_bias_dark"],"fine_frame_ADU_error_vs_analytic":e_f["expected_ADU_sum_including_bias_dark"]-adu_expected,"energy_budget_residual_W":e_f["energy_residual_W"]},"sampling":{"coarse_max_step_nm":.005,"fine_max_step_nm":.0025,"coarse_samples":e_c["sample_count"],"fine_samples":e_f["sample_count"],"coarse_recovered_integrated_power_W":float(bpc.sum()),"fine_recovered_integrated_power_W":total,"coarse_integrated_relative_error":float(bpc.sum()/P_TOTAL-1.),"fine_integrated_relative_error":total_error,"spectral_change_relative_RMS_fine_grid":float(np.sqrt(np.mean(spectral_delta[interior]**2))),"spectral_change_relative_max_fine_grid":float(np.max(np.abs(spectral_delta[interior]))),"ccd_image_L1_relative_change":image_l1,"ccd_image_L2_relative_change":image_l2},"flat_calibration":{"flat_source_W_per_nm":1e-12,"flat_frame_tag":"phys_v2step002g64 (saved independent midpoint 0.005nm render)","flat_was_rescaled":False,"independent_science_forward_renders":["0.005nm","0.0025nm"],"same-grid_algebraic_cancellation_note":"A uniform science spectrum proportional to an identical flat on the same discrete wavelength grid cancels algebraically; this is only a normalization consistency control. The principal reported result uses a separately forward-rendered 0.0025nm science CCD against the frozen 0.005nm flat."},"limits":["Synthetic expected frames; not camera measurements.","Cached native Optiland geometric kernels reused; no optical retrace.","No diffraction PSF; featureless uniform source cannot qualify resolving power.","Ideal single-FSR routing and previously frozen geometry/order ownership.","No slit/pupil quadrature convergence claim beyond 7x7 slit by 4x24 pupil weights.","No random detector noise realization; uncertainty columns are theoretical independent-bin approximations."],"provenance":{"reused_extractor":"extract_spectrum_v7.py","old_closed_loop_manifest_sha256":"39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6","old_directory_unchanged_claim_to_be_verified_during_finalization":True}}
 (OUT/"uniform_validation_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
 residual_rows=[{"lambda_nm":float(x),"input_S0_W_per_nm":S0,"recovered_W_per_nm":float(y),"residual_W_per_nm":float(r),"relative_residual":float(rr),"power_bin_W":float(pb)} for x,y,r,rr,pb in zip(xf,yf,resid,rel,bpf)]
 writecsv(OUT/"uniform_residuals.csv",residual_rows)
 print(json.dumps({"status":summary["status"],"valid_bins":int(vf.sum()),"integrated_relative_error":total_error,"flatness_RMS":rms,"flatness_max":maxrel,"worst_order":summary["recovery"]["worst_order"],"fine_photons_electrons":electrons,"image_L1_change":image_l1,"gates":summary["recovery"]["gates"]},indent=2),flush=True)
if __name__=="__main__":main()
