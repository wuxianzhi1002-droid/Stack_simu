"""Reproduce spectral FFT and compare weighted native-q NUFFT, read-only inputs."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import finufft
from scipy.optimize import minimize_scalar
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "work/04_results_and_datasets/open_optics_tilt_relay_20261002_run01/smooth_paired_spectra.npz"
OUT = ROOT / "work/04_results_and_datasets/spectral_fft_nufft_20261008_run01"
COS = np.cos(np.deg2rad(.1))


def trap_weights(x):
    w = np.empty_like(x)
    w[0] = (x[1]-x[0])/2
    w[-1] = (x[-1]-x[-2])/2
    w[1:-1] = (x[2:]-x[:-2])/2
    return w


def detrend(q, y, weights):
    x = (q-q.mean())/np.ptp(q)
    design = np.column_stack([np.ones_like(x), x, x*x])
    coef = np.linalg.lstsq(design*np.sqrt(weights[:, None]),
                           y*np.sqrt(weights), rcond=None)[0]
    return y-design@coef


def native_transform(q, residual, lengths):
    window = .5*(1-np.cos(2*np.pi*(q-q[0])/np.ptp(q)))
    coeff = np.asarray(trap_weights(q)*window*residual, dtype=np.complex128)
    # Type 3: arbitrary source locations and arbitrary target frequencies.
    field = finufft.nufft1d3(np.ascontiguousarray(q-(q[0]+q[-1])/2),
                            coeff, np.ascontiguousarray(4*np.pi*COS*lengths),
                            isign=-1, eps=1e-12, nthreads=2)
    return field, coeff


def continuous_peak(q, coeff, guess):
    x = q-(q[0]+q[-1])/2
    def objective(length):
        return -abs(np.sum(coeff*np.exp(-4j*np.pi*COS*length*x)))
    fit = minimize_scalar(objective, bounds=(guess-.04, guess+.04),
                          method="bounded", options={"xatol":1e-11})
    return float(fit.x)


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    a = np.load(SOURCE)
    w = a["w_nm"]
    q = (1000/w)[::-1].copy()  # inverse micrometres, increasing
    qu = np.linspace(q[0], q[-1], len(q))
    dq = qu[1]-qu[0]
    nfft = 8*len(q)
    lfft = np.fft.rfftfreq(nfft, dq)/(2*COS)
    select = (lfft >= 95) & (lfft <= 105)
    fine = np.linspace(95., 105., 10001)
    broad = np.linspace(0., 330., 6601)
    rows = []
    nominal = None
    for name, spectrum in zip(a["case_names"], a["truth"]):
        y = spectrum[::-1]
        yu = np.interp(qu, q, y)
        # Exact reproduction of the preceding conversational FFT check.
        original = yu-np.polyval(np.polyfit(qu, yu, 2), qu)
        prior_fft = abs(np.fft.rfft(original*np.hanning(len(yu)), n=nfft))
        prior_peak = float(lfft[select][np.argmax(prior_fft[select])])
        residual = detrend(q, y, trap_weights(q))
        native, coeff = native_transform(q, residual, fine)
        grid_peak = float(fine[np.argmax(abs(native))])
        native_peak = continuous_peak(q, coeff, grid_peak)
        # Matching preprocessing: only interpolate residual, retain the same q-Hann.
        ru = np.interp(qu, q, residual)
        interp_fft = abs(np.fft.rfft(ru*np.hanning(len(ru)), n=nfft))*dq
        interp_peak = float(lfft[select][np.argmax(interp_fft[select])])
        cu = trap_weights(qu)*np.hanning(len(qu))*ru
        refined_interp = continuous_peak(qu, cu, interp_peak)
        rows.append({"case":str(name), "prior_fft_grid_peak_um":prior_peak,
                     "native_nufft_continuous_peak_um":native_peak,
                     "matched_interpolation_continuous_peak_um":refined_interp,
                     "interpolation_minus_native_nm":1000*(refined_interp-native_peak),
                     "native_minus_generating_origin_gap_nm":1000*(native_peak-100)})
        if str(name) == "nominal":
            check_l = np.array([95., 99., 100., 100.2, 100.214, 101., 103., 105.])
            got, _ = native_transform(q, residual, check_l)
            direct = np.array([np.sum(coeff*np.exp(-4j*np.pi*COS*l*(q-(q[0]+q[-1])/2)))
                               for l in check_l])
            error = float(np.max(abs(got-direct))/np.max(abs(direct)))
            broad_value, _ = native_transform(q, residual, broad)
            interp_on_fine = np.interp(fine, lfft, interp_fft)
            nominal = dict(y=spectrum, residual=residual, prior=prior_fft,
                           native=abs(native), interp=interp_on_fine,
                           broad=abs(broad_value), error=error)
    control_y = np.cos(4*np.pi*COS*100*q+.37)
    ctrl, cc = native_transform(q, control_y, fine)
    control_peak = continuous_peak(q, cc, fine[np.argmax(abs(ctrl))])
    report = {
        "source":str(SOURCE.relative_to(ROOT)),
        "source_sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "scope":"Existing noiseless smooth-illumination synthetic spectra; no new forward or inversion. Search bounds 95-105 um.",
        "axis":{"wavelength_nm":[float(w[0]),float(w[-1])],"samples":len(w),
                "output_step_nm":float(w[1]-w[0]),"q_units":"1/um",
                "nominal_gap_um":100,"gap_angle_deg":.1,
                "unwindowed_length_scale_um":float(1/(2*COS*np.ptp(q)))},
        "methods":{"prior_fft":"linear q resampling, quadratic detrend, q Hann, 8x zero padding, max grid peak",
                   "native":"original nonuniform q, trapezoidal dq weights, weighted quadratic detrend, analytic q Hann, FINUFFT type3 eps1e-12, direct-sum continuous peak refinement",
                   "matched_interp":"same native residual, linear interpolation to uniform q, q Hann and Fourier sum continuous refinement"},
        "cases":rows,
        "nufft_vs_direct_relative_error":nominal["error"],
        "constant_phase_cosine_control_peak_um":control_peak,
        "limitations":["No noise/bounds ensemble or guaranteed interval coverage.",
                       "Native q has no interpolation error but retains finite bandwidth, quadrature, wavelength/ILS, film phase and preprocessing effects.",
                       "Film contribution inferred from physics; this comparison does not isolate all physical contributors to peak bias."]
    }
    (OUT/"summary.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    np.savez_compressed(OUT/"frequency_comparison.npz",w_nm=w,
                        nominal_spectrum=nominal["y"],l_fft_um=lfft,
                        prior_fft_amplitude=nominal["prior"],l_native_um=fine,
                        native_amplitude=nominal["native"],
                        matched_interp_amplitude=nominal["interp"],
                        l_broad_um=broad,broad_native_amplitude=nominal["broad"])
    plt.rcParams.update({"font.size":10, "axes.grid":True, "grid.alpha":.25})
    fig, ax = plt.subplots(2,2,figsize=(12,8),layout="constrained")
    ax[0,0].plot(w,nominal["y"],lw=.7,color="#2467a6")
    ax[0,0].set(xlim=(398,402),xlabel="Wavelength (nm)",ylabel="Normalized spectrum",
                title="A. Existing synthetic spectrum (400 nm detail)")
    ax[0,1].plot(broad,nominal["broad"]/max(nominal["broad"]),color="#2467a6")
    ax[0,1].axvspan(95,105,color="#e8a838",alpha=.3,label="Existing gap bounds")
    ax[0,1].set(xlim=(0,330),xlabel="Apparent cavity length (um)",
                ylabel="Normalized Fourier amplitude",title="B. Native-q weighted NUFFT")
    ax[0,1].legend()
    ax[1,0].plot(fine,nominal["native"]/max(nominal["native"]),label="Native-q NUFFT")
    ax[1,0].plot(fine,nominal["interp"]/max(nominal["interp"]),"--",
                 label="Linear resampling FFT",color="#d67b1d")
    ax[1,0].axvline(100,color="black",ls=":",label="Generating origin gap: 100 um")
    r = next(row for row in rows if row["case"]=="nominal")
    ax[1,0].axvline(r["native_nufft_continuous_peak_um"],color="#ac3372",ls=":")
    ax[1,0].set(xlim=(99.5,101),xlabel="Apparent cavity length (um)",
                ylabel="Normalized amplitude",title="C. Main peak: FFT and NUFFT")
    ax[1,0].legend(fontsize=9)
    # Evaluate FFT-grid points by native NUFFT to compare actual transforms, not display interpolation.
    residual = nominal["residual"]
    native_grid,_ = native_transform(q,residual,lfft[select])
    ru = np.interp(qu,q,residual)
    af = abs(np.fft.rfft(ru*np.hanning(len(ru)),n=nfft))*dq
    difference = (af[select]-abs(native_grid))/max(abs(native_grid))
    ax[1,1].plot(lfft[select],difference,color="#ac3372")
    ax[1,1].set(xlim=(99.5,101),xlabel="Apparent cavity length (um)",
                ylabel="Amplitude difference / native peak",
                title="D. Matched preprocessing: interpolation effect")
    fig.suptitle("200-600 nm, 0.02 nm samples: coarse cavity localization\n"
                 "Existing smooth-beam noiseless data; not absolute-height accuracy",fontsize=13)
    fig.savefig(OUT/"fft_nufft_comparison.png",dpi=180)
    fig.savefig(OUT/"fft_nufft_comparison.svg")
    plt.close(fig)
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
