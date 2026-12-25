"""R1 fixed-candidate counterfactuals, etalon limits, and historical hash check."""
from common import *
from scipy.integrate import simpson
from scipy.optimize import least_squares
from solve import packed

G1 = np.array([102.3, .008, -.006, 36., 11.5, 44., 37.5, 2.5])


def stack_fields(w, p, width, change):
    changes = {"reference", "linear_inverse_lambda", "freeze_material_carrier", "freeze_material",
               "freeze_carrier", "freeze_PZT", "RF_on", "linear_freeze_material_PZT"}
    assert change in changes
    x = np.linspace(-1., 1., 4097)
    sigma = width / np.sqrt(8 * np.log(2))
    lam = w[:, None] + 9 * sigma * x
    flat = lam.ravel()
    m = optical(flat)
    if change in ("freeze_material_carrier", "linear_freeze_material_PZT", "freeze_material", "freeze_carrier"):
        mc = optical(w)
        if change != "freeze_carrier":
            m.n = np.repeat(mc.n, len(x), axis=1)
        if change != "freeze_material":
            m.transverse = np.repeat(mc.transverse, len(x))
            m.cos_cav = np.repeat(mc.cos_cav, len(x))
        adm = m.n[:2] / np.sqrt(1. - (m.transverse / m.n[:2])**2 + 0j)
        m.r0 = (adm[0] - adm[1]) / (adm[0] + adm[1])
        m.tt = 1. - m.r0**2
    inverse = 1./lam
    if change in ("linear_inverse_lambda", "linear_freeze_material_PZT"):
        inverse = (1./w)[:, None] - (lam-w[:, None])/(w[:, None]**2)
    m.wave = 1./inverse.ravel()
    m.q_ref = 4*np.pi*inverse.ravel()
    m.q = m.q_ref*m.cos_cav
    if change == "RF_on":
        z = m.evaluate_complex(p[:7]).reshape(5, *lam.shape)
        z = rf_fold(lam, z) * np.exp(-4j*np.pi*1000*p[-1]/lam)
    else:
        z = m.evaluate_complex(p).reshape(5,*lam.shape)
    delay = opd(w, "5a")
    if change in ("freeze_PZT", "linear_freeze_material_PZT"):
        pzt_inv = np.broadcast_to((1./w)[:, None], lam.shape)
    else:
        pzt_inv = 1./lam
    phase = np.exp(-2j*np.pi*pzt_inv[...,None]*delay[:,None,:])
    weight = np.exp(-.5*(9*x)**2)
    weight /= simpson(weight,x=x)
    frames = simpson((z[...,None]*phase).real*weight[None,None,:,None], x=x, axis=2)
    d = np.linalg.pinv(design_matrix(w, delay))
    return np.einsum("km,rkm->rk", d[:, 1] + 1j*d[:, 2], frames)


def propagation():
    designs = read_json(OLD_OUT / "m1_m3_designs.json")["designs"]
    rows, channels = [], []
    variants = ("reference", "linear_inverse_lambda", "freeze_material_carrier", "freeze_material",
                "freeze_carrier", "freeze_PZT", "RF_on", "linear_freeze_material_PZT")
    for name in ("VisNIR_400_900_0p20nm", "PureNIR_700_1650_0p50nm"):
        w = np.asarray(designs[name]["wavelengths_nm"])
        width = float(designs[name]["linewidth_fwhm_nm"][0])
        # One precomputed local tangent, same reference, weight and bounded local solver for every pair.
        z0 = stack_fields(w, G1, width, "reference")
        step = np.diag(SCALE*5e-5)
        j = np.stack([packed(stack_fields(w,G1+d,width,"reference")-stack_fields(w,G1-d,width,"reference"))/1e-4
                      for d in step], axis=-1)
        mc = optical(w)
        for variant in variants:
            z = stack_fields(w,G1,width,variant)
            dz = z-z0
            linear_fit = least_squares(lambda u:j @ u-packed(dz), np.zeros(8), jac=lambda u:j,
                                        bounds=((LO-G1)/SCALE, (HI-G1)/SCALE), max_nfev=100,
                                        ftol=1e-13, gtol=1e-13, xtol=1e-13)
            delta = linear_fit.x * SCALE
            tilt = 250000. * (np.tan(np.deg2rad(G1[1:3]+delta[1:3])) - np.tan(np.deg2rad(G1[1:3])))
            roi = delta[0]*1000 + (mc.centers/250000.) @ tilt
            rows.append(dict(design=name, change=variant, peak_complex=float(np.abs(dz).max()),
                             peak_lambda_nm=float(w[np.unravel_index(np.abs(dz).argmax(),dz.shape)[1]]),
                             rms_component=float(np.sqrt(np.mean(packed(dz)**2))),
                             post_linear_rms=float(np.sqrt(np.mean(linear_fit.fun**2))),
                             delta_L0_nm=delta[0]*1000, delta_x_edge_nm=tilt[0], delta_y_edge_nm=tilt[1],
                             delta_roi_peak_nm=np.abs(roi).max(), delta_arm_nm=delta[-1]*1000,
                             **{f"delta_{layer}_nm":val for layer,val in zip(("PMMA","PSS","SOC","TiO2"),delta[3:-1])},
                             status=linear_fit.status, nfev=linear_fit.nfev))
            for k, center in enumerate(w):
                channels.append(dict(design=name, change=variant, wavelength_nm=center,
                                     peak_complex=float(np.max(np.abs(dz[:,k])))))
        print(name, [(r["change"],r["peak_complex"]) for r in rows if r["design"] == name], flush=True)
    write_csv(OUT/"r1_error_propagation.csv", rows)
    write_csv(OUT/"r1_channel_counterfactual.csv", channels)


def etalon():
    rows = []
    for w in (898.,905.):
        wr = w
        for name, span in (("Gaussian", .85), ("Lorentzian", 40.), ("Flat", .10)):
            values = []
            for n in (32768,65536):
                x = np.linspace(-span,span,n+1)
                lam = wr+x
                phase = 4*np.pi*3e6*pb.glass_ii(lam)/lam
                phase -= 4*np.pi*3e6*pb.glass_ii(np.asarray(wr))/wr
                if name == "Gaussian":
                    s=.2/np.sqrt(8*np.log(2))
                    dens=np.exp(-.5*(x/s)**2)/(s*np.sqrt(2*np.pi))
                elif name == "Lorentzian":
                    dens=.1/(np.pi*(x**2+.1**2))
                else:
                    dens=np.full_like(x,5.)
                weight = dens*longpass(lam)
                integral = simpson(weight,x=x)
                a = simpson(weight*np.exp(1j*phase),x=x)/integral
                values.append(a)
            rows.append(dict(wavelength_nm=w, shape=name, FWHM_nm=.2, half_grid_nm=span,
                             retained_bare_power=simpson(dens,x=x), coherence=abs(values[-1]),
                             top_AR_field=np.sqrt(.005)/.995*abs(values[-1]),
                             complex_grid_diff=abs(values[-1]-values[0])))
    write_csv(OUT/"etalon_coherence.csv",rows)


def old_manifest():
    manifest = read_json(OLD_OUT / "manifest_sha256.json")["files"]
    mismatch = [k for k,v in manifest.items() if not (ROOT/k).is_file() or file_sha256(ROOT/k) != v]
    atomic_json(OUT / "old_manifest_recheck.json", dict(count=len(manifest), mismatch=mismatch))


if __name__ == "__main__":
    propagation()
    etalon()
    old_manifest()
