"""Export deterministic optical transfer arrays and their reference-plane contract."""
from runtime_lock import bootstrap, OUT, write_json
bootstrap()

from stage_models import pb
from config_and_base import W18, K10_GRATING, K8_LASER, NA_LIST, ROI_CENTERS_MM, read_json
import numpy as np
import pandas as pd


def make_contract():
    trace = pd.read_csv(OUT/"m1_imaging_convergence.csv")
    trace = trace.query("variant == 'opt_v1' and n_rays == 60000 and not is_boundary_400")
    flux = pd.read_csv(OUT/"m2_polarization_flux.csv")
    flux = flux.query("mirror_coat == 'Ag' and bs_coat == 'Diel'")
    shape = (2, 2, 5, 18)
    arm_a = np.zeros(shape,complex)
    arm_b = np.zeros(shape,complex)
    pre_bs = pd.read_csv(OUT/"m2_efficiency_vs_prior.csv").query("mirror_coat == 'Ag'")
    illum_eta = np.zeros((len(NA_LIST),len(W18)))
    for ni,na in enumerate(NA_LIST):
        for mi,m in enumerate((1,24)):
            for wi,w in enumerate(W18):
                b = flux[(flux.NA==na)&(flux.M==m)&(flux.wavelength_nm==w)].sort_values("roi")
                p = trace[(trace.NA==na)&(trace.M==m)&(trace.wavelength_nm==w)].sort_values("roi")
                reference = float(pre_bs.loc[(pre_bs.NA==na)&(pre_bs.wavelength_nm==w),
                                               "eta_illum_kohler_pre_bs_diel"].iloc[0])
                # Unit-EQ99X source normalization, with the equivalent pre-BS power exported separately.
                arm_a[ni,mi,:,wi] = np.sqrt(b.A_unit_pW_per_nm.to_numpy())
                arm_b[ni,mi,:,wi] = np.sqrt(b.B_ref_pW_per_nm.to_numpy())*np.exp(2j*np.pi*p.opd_mean_nm.to_numpy()/w)
                assert reference>0
                illum_eta[ni,wi] = reference
    diff = read_json(OUT/"m4_diffraction_matrices_1024.json")
    pose_map = read_json(OUT/"m4_p95_poses.json")
    joint = read_json(OUT/"m4_joint_same_pose.json")
    waves=(406,659,898,905)
    tiers=("tight","medium","wide")
    key = lambda na,m,tier:f"NA{na:.4f}_M{m}_{tier}"
    m4 = np.array([[[[diff[f"NA{na:.4f}_w{w}_M{m}_{case}"] for w in waves]
                     for case in ("nominal","P95_tight","P95_medium","P95_wide")] for m in (1,24)] for na in NA_LIST])
    joint_m4 = np.array([[[joint[key(na,m,t)]["matrices"] for t in tiers] for m in (1,24)] for na in NA_LIST])
    joint_ids = np.array([[[joint[key(na,m,t)]["trial_idx"] for t in tiers] for m in (1,24)] for na in NA_LIST])
    p95_ids = np.array([[[[pose_map[f"NA{na:.4f}_w{w}_M{m}_{t}"]["trial_idx"] for w in waves]
                         for t in tiers] for m in (1,24)] for na in NA_LIST])
    with np.load(OUT/"spectrometer_response.npz",allow_pickle=False) as f:
        spec = {name:f[name] for name in f.files}
    lsf_defocus=spec.pop("lsf")
    lsf_grid_x=spec["centers_xy_mm"][1,:,:,0,None]+spec["dispersion_mm_per_nm"][1,:,:,1,None]*spec["offsets_nm"]
    lsf_density_x=lsf_defocus[1]/np.abs(spec["dispersion_mm_per_nm"][1,:,:,1,None])
    ghost = pd.read_csv(OUT/"m5_ghost_branches.csv",keep_default_na=False)
    ghost = ghost[(ghost["mode"]=="AR005")&(ghost.branch!="signal")]
    temp_wave=np.unique(np.r_[W18,[445.,447.,449.,812.]])
    from config_and_base import n_fs7980, dn_dt_fs7980_ppm_per_k
    g4=np.broadcast_to(154*np.arange(6),(10,6))
    g5=K8_LASER[:,None]*np.arange(4)/4
    from host_optiland_3d import layout_cube, E_B1
    hits=layout_cube(1)[2]+ROI_CENTERS_MM@E_B1.T
    pzt_steps = pd.read_csv(OUT/"m5_pzt_steps.csv")
    delta_grid=np.array([-.5,-.15,-.04,-.02,0.,.02,.04,.15,.5])
    temp=delta_grid[:,None]
    fs_base=n_fs7980(temp_wave)
    fs_warm=fs_base+dn_dt_fs7980_ppm_per_k(temp_wave)*1.e-6*temp
    rf_base=pb.glass_ii(temp_wave)
    rf_warm=rf_base+pb.glass_ii_dn_dt(temp_wave)*temp
    air_delta=6.e6*((fs_warm-1)*(1+.55e-6*temp)-(fs_base-1))
    etalon_delta=6.e6*(rf_warm*(1+.55e-6*temp)-rf_base)
    ghost_dedupe = np.isin(ghost.branch, ["RF_front","RF_rear"])
    np.savez_compressed(
        OUT/"optical_transfer_contract_405_905_v2.npz",
        W18_nm=W18,K10_nm=K10_GRATING,K8_nm=K8_LASER,NA=NA_LIST,magnification=[1,24],
        roi_centers_mm=ROI_CENTERS_MM,roi_to_core_map=np.arange(5),
        fiber_input_global_mm=hits,
        H_A=arm_a,H_B=arm_b, arm_power_A_pW_per_nm=abs(arm_a)**2,
        arm_power_B_pW_per_nm=abs(arm_b)**2,
        H_valid=np.ones(shape,bool), eta_equivalent_illumination_preBS_without_LP405=illum_eta,
        lsf_density_5x10x401=lsf_defocus[1],lsf_defocus_density=lsf_defocus,
        lsf_absolute_x_mm_5x10x401=lsf_grid_x,lsf_density_per_mm_5x10x401=lsf_density_x,
        **spec,
        lsf_valid=np.ones((5,10),bool),
        m4_waves_nm=waves,m4_nominal_and_p95=m4,m4_p95_trial_ids=p95_ids,m4_joint=joint_m4,
        m4_joint_trial_ids=joint_ids,m4_valid=np.ones(m4.shape[:-2],bool),
        m4_joint_valid=np.ones(joint_m4.shape[:-2],bool),order_valid=np.ones(spec["order_raw"].shape[:-2],bool),
        ghost_lookup=ghost[["branch","first_arm","second_arm"]].to_numpy(dtype="U40"),
        ghost_parameters=ghost[["wavelength_nm","M","angle_or_wedge_deg","geom_capture","ghost_power_ratio","coherent_mod_bound"]].to_numpy(float),
        ghost_exclude_from_adapter=ghost_dedupe,
        pzt_trace_scheme=pzt_steps["scheme"].to_numpy(dtype="U18"),pzt_trace_axis=pzt_steps["axis"].to_numpy(dtype="U1"),
        pzt_trace_values=pzt_steps[["NA","wavelength_nm","peak_tilt_urad","step","roi","nominal_opd_nm",
                                    "opd_nm","visibility","shear_um"]].to_numpy(float),
        pzt_grating_opd_nm=g4,pzt_laser_opd_nm=g5,
        pzt_grating_step_fraction=np.broadcast_to(np.arange(6)/5,(10,6)),
        pzt_laser_reset_step_fraction=np.broadcast_to(np.arange(4)/3,(8,4)),
        pzt_laser_shared_step_fraction=np.arange(32).reshape(8,4)/31,
        temperature_signed_K=delta_grid, temperature_air_opd_nm=air_delta,
        temperature_rf_etalon_opd_nm=etalon_delta, temperature_waves_nm=temp_wave, temperature_cte_per_k=.55e-6,
        temperature_fs_n=n_fs7980(temp_wave),temperature_fs_dn_dt=dn_dt_fs7980_ppm_per_k(temp_wave)*1e-6,
        temperature_rf_etalon_n=pb.glass_ii(temp_wave),temperature_rf_etalon_dn_dt=pb.glass_ii_dn_dt(temp_wave),
    )
    write_json(OUT/"optical_transfer_contract_405_905_v2.json",{
        "schema":"405-905/v2","axis_order":{"H_A,H_B":["NA","M","ROI","W18"],
            "lsf_density_5x10x401":["core","K10","offset"],
            "lsf_absolute_x_mm_5x10x401":["core","K10","wavelength lattice, may be decreasing in x"],"centers_xy_mm":["defocus_-0.5/0/+0.5","core","K10","x/y"],
            "dispersion_mm_per_nm":["defocus_-0.5/0/+0.5","core","K10","h=0.1/0.05 nm"],
            "m4_nominal_and_p95":["NA","M","nominal/tight/medium/wide","wavelength","emitter","receiver"],
            "m4_joint":["NA","M","tight/medium/wide","wavelength","emitter","receiver"],
            "order_raw,order_lp550":["long/short pair","blaze/0.25 eta1","emitter core","receiver core"]},
        "mapping":"Assumed ordered five-fiber harness; wafer center,-X,+X,-Y,+Y to slit core 0..4 from -1 to +1 mm. Global B1 input positions and local slit positions are numeric arrays.",
        "power_reference":"H amplitudes in sqrt(pW/nm) for the EQ99X unit-termination calculation from the source to B1 fiber entrance or B2 PD plane; the A film/microcavity response is excluded. Absolute H already includes common illumination and return losses. Stage B calibrated normalized modulation uses only phase after dividing H_A conj(H_B) by its nominal modulus. No second illumination/return loss multiplication.",
        "phase":"B minus A positive propagation phase is in H_B; sample-reference interference factor H_A conj(H_B). Coating phase and polarization-dependent scatter are uncalibrated.",
        "validity":"H at W18 and nominal NA/M only. LSF at K10 only. M4 at four wavelengths only. No extrapolation. Rows of spatial collection matrices need not sum to one. A valid zero may be no finite sample hit; unavailable items use explicit validity masks or absent coordinates.",
        "m4":"Per-wavelength and joint rank-95 estimates are deterministic points, not random trajectories. Joint matrices share one 24-component pose chosen by worst centroid over four wavelengths.",
        "orders":"Power relative to that receiver's first order in the common +/-2 by 24 pixel window, before/after segmented LP550. 812/406 is stress outside the K10 received channels.",
        "ghost":"Power ratio against unit-termination same-arm reference. RF_front uses Stage B external etalon; RF_rear merges into sample microcavity first reflection. Neither is added again. Other branch phases not calibrated. Zero capture is finite-sample zero.",
        "temperature":"Air-replacement OPD uses 2d(n-1); Stage B RF etalon uses 2dn and separate glass-II material coefficients. Positive difference is sample RF warmer.",
        "pzt_trace_values_columns":["NA","wavelength_nm","peak_tilt_urad","step","roi","nominal_opd_nm","opd_nm","visibility","shear_um"],
        "pzt":"Signed ramp scenarios use transverse lever x/y in object frame. One 32-step sequence uses shared ramp versus a fresh origin for each quartet.",
    })


if __name__=="__main__":
    make_contract()
