"""Score the sealed joint solution and generate a diagnostic figure."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from fit_gap_v1 import CONFIG, hash_file, load

def tilt(beta):
    return float(np.rad2deg(np.arctan(np.linalg.norm(np.tan(np.deg2rad(beta))))))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    d = args.directory
    if any((d/f).exists() for f in ("score.json","fit.png")):
        raise FileExistsError("The scoring outputs already exist")
    sealed = (d/"fit.sha256").read_text().split()[0]
    if sealed != hash_file(d/"fit.json"):
        raise ValueError("Sealed fit checksum mismatch")
    report = load(d/"fit.json")
    x = load(CONFIG)["case"]
    truth = [x["gap_um"], x["beta_x_deg"], x["beta_y_deg"], *x["film_nm"]]
    score = {"sealed_fit_sha256": sealed, "generation_config_sha256": hash_file(CONFIG),
             "columns": report["parameters"], "generated": truth, "bands": {}}
    cases = report["finite_scan_8x"]
    for label, fit in cases.items():
        result = fit["parameters"]
        difference = np.asarray(result)-truth
        score["bands"][label] = {"fitted": result, "fitted_minus_generated": difference.tolist(),
                                 "gap_error_nm": float(1000*difference[0]),
                                 "combined_tilt_deg": tilt(result[1:3]),
                                 "combined_tilt_error_deg": tilt(result[1:3])-tilt(truth[1:3])}
    (d/"score.json").write_text(json.dumps(score, indent=2)+"\n")
    with np.load(d/"fit_arrays.npz", allow_pickle=False) as z:
        wave, observed, modeled = z["wavelength_nm"], z["observed"], z["full_fit"]
    with np.load(d/"search.npz", allow_pickle=False) as z:
        grid, traces = z["cavity_um"], z["rms"]
    fig, axs=plt.subplots(2,2,figsize=(12.4,7.2),constrained_layout=True)
    for i, trace in enumerate(traces):
        axs[0,0].plot(grid, trace, alpha=.78, label=f"Template {i+1}")
    axs[0,0].set(title="Cavity search with three starting templates",
                 xlabel="Air gap (μm)",ylabel="Coarse ratio RMS")
    axs[0,0].legend(frameon=False, fontsize=9)
    detail = (wave>=399)&(wave<=401)
    for channel in (0, 2):
        axs[0,1].plot(wave[detail], observed[channel,detail], label=f"ROI {channel} simulated")
        axs[0,1].plot(wave[detail], modeled[channel,detail], ls="--", lw=1, color="#141924",
                      label="7-parameter fit" if channel==0 else None)
    axs[0,1].set(title="Full-band joint fit near 400 nm",xlabel="Wavelength (nm)",ylabel="Sample / PEC")
    axs[0,1].legend(frameon=False)
    bins = np.linspace(wave.min(), wave.max(), 241)
    idx = np.minimum(np.searchsorted(bins,wave,side="right")-1, len(bins)-2)
    count = np.bincount(idx,minlength=len(bins)-1)
    for channel, y in enumerate(modeled-observed):
        mean = np.bincount(idx,weights=y*y,minlength=len(count))/count
        axs[1,0].semilogy((bins[:-1]+bins[1:])/2,np.sqrt(mean),label=f"ROI {channel}")
    axs[1,0].set(title="Full-band model residuals",xlabel="Wavelength (nm)",ylabel="Ratio RMS per bin")
    axs[1,0].legend(frameon=False,ncol=2)
    for label, name in (("full","200–600 nm"),("trim","220–598 nm")):
        rms = [i["rmse"] for i in cases[label]["trajectory"]]
        axs[1,1].plot(range(len(rms)),np.array(rms)*1000,marker="o",label=name)
    axs[1,1].set(title="Finite-scan joint refinement",xlabel="Iteration",ylabel="Ratio RMS × 1000")
    axs[1,1].legend(frameon=False)
    for ax in axs.flat:
        ax.grid(alpha=.23)
    fig.savefig(d/"fit.png",dpi=170)
    plt.close(fig)
    print(json.dumps(score))

if __name__=="__main__":
    main()
