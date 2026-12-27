"""Paired-ray dispersion, per-core detector response, and segmented order sorting."""
from config_and_base import K10_GRATING, OUT_DIR, load_filter_405nm, load_hardware_4b, load_sources_4b, mirror_reflectance_ag, write_json
import numpy as np
import pandas as pd
from spectrometer_3d import (
    PIXEL_PITCH_MM as PX, CORE_SLIT_Y_MM, build_spectrometer_geometry,
    launch_slit_rays, trace_spectrometer_rays, grating_m2_efficiency_model,
    lp550_order_filter_transmittance, slit_geometric_coupling,
)

OFFSETS = np.linspace(-1, 1, 401)
PAIRS = np.array([[812., 406.], [890., 445.], [894., 447.], [898., 449.]])
N = 4096
HEIGHT = 12 * PX


def propagate(geom, core, wave, order=-1, shift=0):
    return trace_spectrometer_rays(
        launch_slit_rays(wave, core, n_rays=N), geom, grating_order=order,
        det_dist_mm=geom["det_dist_mm"]+shift, return_aoi=True)


def line_shape(x, center, slope):
    wavelengths = (x-center)/slope
    # Integrate uniform pixel response to analytic box boundaries before sampling its density.
    endpoints = np.sort(wavelengths)
    half = PX/(2*abs(slope))
    count = np.searchsorted(endpoints, OFFSETS+half) - np.searchsorted(endpoints, OFFSETS-half)
    density = count/(2*half*len(endpoints))
    captured = np.trapz(density, OFFSETS)
    density /= captured
    above = np.flatnonzero(density >= 0.5*density.max())
    left, right = above[0], above[-1]
    half_max = density.max()/2
    edges = [
        np.interp(half_max, density[left-1:left+1], OFFSETS[left-1:left+1]),
        np.interp(half_max, density[right:right+2][::-1], OFFSETS[right:right+2][::-1]),
    ]
    return density, edges[1]-edges[0], captured


def run_spectrometer_audit():
    geom = build_spectrometer_geometry()
    poses = (-0.5, 0.0, 0.5)
    rows = []
    shape = (3, 5, 10)
    lsf = np.zeros((*shape, 401))
    centers = np.zeros((*shape, 2))
    disp = np.zeros((*shape, 2))
    captures = np.zeros((10, 5, 5))
    filter_bounds = []
    for k, wave in enumerate(K10_GRATING):
        nominal = []
        for core in range(5):
            for j, pose in enumerate(poses):
                x, y, alive, theta = propagate(geom, core, wave, shift=pose)
                slopes = []
                for step in (.1, .05):
                    plus = propagate(geom, core, wave+step, shift=pose)
                    minus = propagate(geom, core, wave-step, shift=pose)
                    common = plus[2] & minus[2] & alive
                    if common.sum() < 512:
                        raise ValueError("Too few common incident rays")
                    slopes.append(np.mean(plus[0][common]-minus[0][common])/(2*step))
                disp[j, core, k] = slopes
                cx, cy = x[alive].mean(), y[alive].mean()
                centers[j, core, k] = cx, cy
                d, fwhm, capture = line_shape(x[alive], cx, slopes[1])
                lsf[j, core, k] = d
                rows.append(dict(wavelength_nm=wave, core_idx=core, defocus_mm=pose,
                                 absolute_x_mm=cx, absolute_y_mm=cy, alive=int(alive.sum()),
                                 dispersion_mm_per_nm=slopes[1], dispersion_h01_mm_per_nm=slopes[0],
                                 pixel_nm=PX/abs(slopes[1]), fwhm_nm=fwhm,
                                 mode_offset_nm=OFFSETS[d.argmax()], window_mass=capture,
                                 wing_positive=np.trapz(d[OFFSETS>=.2], OFFSETS[OFFSETS>=.2]),
                                 wing_negative=np.trapz(d[OFFSETS<=-.2], OFFSETS[OFFSETS<=-.2]),
                                 aoi_p95_deg=np.quantile(theta[alive], .95)))
                if pose == 0:
                    nominal.append((y, alive))
                    f = propagate(geom, core, wave, shift=-1)
                    filter_bounds.append(dict(core=core, wave=wave,
                                              xmin=f[0][f[2]].min(), xmax=f[0][f[2]].max(),
                                              ymin=f[1][f[2]].min(), ymax=f[1][f[2]].max()))
        for source, (y, alive) in enumerate(nominal):
            captures[k, source] = [np.mean(alive & (abs(y-cy)<=HEIGHT)) for cy in centers[1,:,k,1]]

    # The filter mount plane is translated 1 mm upstream along the chief axis,
    # using its own origin and the same orientation as the focal plane.
    blue = [row for row in filter_bounds if row["wave"] < 550]
    red = [row for row in filter_bounds if row["wave"] > 550]
    blue_mid = np.mean([r["xmin"]+r["xmax"] for r in blue])/2
    red_mid = np.mean([r["xmin"]+r["xmax"] for r in red])/2
    sign = int(np.sign(red_mid-blue_mid))
    short = max(max(sign*r["xmin"],sign*r["xmax"]) for r in blue)
    long = min(min(sign*r["xmin"],sign*r["xmax"]) for r in red)
    edge = (short+long)/2
    assert short < edge < long

    src, lp = load_sources_4b(), load_filter_405nm()
    hw = load_hardware_4b()
    eta_table = dict(zip(hw["wavelengths_nm"], hw["grating_efficiency_at_4b"]))
    orders = []
    raw = np.zeros((4, 2, 5, 5))
    filtered = np.zeros_like(raw)
    for i, (w1,w2) in enumerate(PAIRS):
        eta = float(eta_table.get(w1, .52))
        bulk = []
        for w in (w1,w2):
            bulk.append(np.interp(w,src.wavelength_nm,src.EQ99X_LDLS_W_m2_sr_nm)
                        * np.interp(w,lp.wavelength_nm,lp.transmittance)*mirror_reflectance_ag(w)**10)
        base = .5*bulk[1]/bulk[0]*np.array([grating_m2_efficiency_model(w2)/eta,.25])
        f1 = [propagate(geom,c,w1) for c in range(5)]
        for c in range(5):
            x,y,a,theta = f1[c]
            u,v,b,_ = propagate(geom,c,w2,order=-2)
            assert np.array_equal(a,b)
            assert np.max(np.abs(np.r_[x[a]-u[a], y[a]-v[a]])) < 1e-10
            at_filter = propagate(geom,c,w1,shift=-1)
            covered = at_filter[2] & (sign*at_filter[0]>=edge)
            scale = np.sqrt(1-(np.sin(np.deg2rad(theta))/1.65)**2)
            t1 = np.where(covered,lp550_order_filter_transmittance(w1/scale),1.)
            t2 = np.where(covered,lp550_order_filter_transmittance(w2/scale),1.)
            for port,(px,py,pa,_) in enumerate(f1):
                cx,cy = px[pa].mean(),py[pa].mean()
                long_hit = a & (abs(x-cx)<=2*PX) & (abs(y-cy)<=HEIGHT)
                blue_hit = b & (abs(u-cx)<=2*PX) & (abs(v-cy)<=HEIGHT)
                reference = pa & (abs(px-cx)<=2*PX) & (abs(py-cy)<=HEIGHT)
                raw[i,:,c,port] = base*blue_hit.sum()/reference.sum()
                ref_filter = propagate(geom,port,w1,shift=-1)
                ref_cov = ref_filter[2] & (sign*ref_filter[0]>=edge)
                ref_scale = np.sqrt(1-(np.sin(np.deg2rad(f1[port][3]))/1.65)**2)
                ref_t = np.where(ref_cov,lp550_order_filter_transmittance(w1/ref_scale),1.)
                filtered[i,:,c,port] = base*t2[blue_hit].sum()/ref_t[reference].sum()
                if port == c:
                    orders.append(dict(lambda_m1_nm=w1,lambda_m2_nm=w2,core_idx=c,
                                       same_window_m1=int(long_hit.sum()),same_window_m2=int(blue_hit.sum()),
                                       aoi_p95_deg=np.quantile(theta[long_hit],.95),
                                       aoi_max_deg=theta[long_hit].max(),
                                       filter_coverage=np.mean(covered[long_hit]),
                                       lp550_t_m1=t1[long_hit].mean(), lp550_t_m2=t2[blue_hit].mean(),
                                       raw_power_ratio_blaze=raw[i,0,c,c],
                                       raw_power_ratio_conservative=raw[i,1,c,c],
                                       lp550_suppressed_ratio_blaze=filtered[i,0,c,c],
                                       lp550_suppressed_ratio_conservative=filtered[i,1,c,c]))
    pd.DataFrame(rows).to_csv(OUT_DIR/"m2_spectrometer_channels.csv",index=False)
    pd.DataFrame(orders).to_csv(OUT_DIR/"m2_spectrometer_second_order.csv",index=False)
    np.savez_compressed(OUT_DIR/"spectrometer_response.npz", lsf=lsf, offsets_nm=OFFSETS,
                        centers_xy_mm=centers, dispersion_mm_per_nm=disp,
                        spatial_10x5x5=captures, order_pairs_nm=PAIRS,
                        order_raw=raw, order_lp550=filtered, slit_core_y_mm=CORE_SLIT_Y_MM)
    summary = dict(n_rays_per_core=N, pixel_mm=PX, spatial_window_px=24,
                   detector_dist_mm=geom["det_dist_mm"], detector_tilt_deg=geom["det_tilt_deg"],
                   dispersion_898_center=abs(disp[1,2,-1,1]),
                   max_diff_fd=np.max(abs(disp[...,0]-disp[...,1])),
                   short_long_filter_edge=dict(signed_x=edge, sign=sign, short_clearance_mm=edge-short,
                                               long_clearance_mm=long-edge, trace_bounds=filter_bounds),
                   geometric_slit_ar_200=slit_geometric_coupling()*.995**2,
                   geometric_slit_ar_50=slit_geometric_coupling(core_d_mm=.05)*.995**2)
    write_json(OUT_DIR/"m2_spectrometer_summary.json",summary)
    print(summary["dispersion_898_center"], summary["max_diff_fd"], flush=True)
    return summary


if __name__ == "__main__":
    run_spectrometer_audit()
