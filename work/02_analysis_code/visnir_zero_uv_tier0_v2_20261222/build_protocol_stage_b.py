"""Generate the frozen Stage B signoff protocol JSON (protocol_stage_b_frozen.json)."""
from public import *
import math


def wilson_ci_95(k: int, n: int, z: float = 1.959963984540054) -> dict:
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    lo = max(0.0, center - half)
    hi = min(1.0, center + half)
    return {
        "k": int(k),
        "n": int(n),
        "rate": float(p),
        "wilson_95_low": float(lo),
        "wilson_95_high": float(hi),
        "wilson_95_low_pct": round(100.0 * lo, 4),
        "wilson_95_high_pct": round(100.0 * hi, 4),
    }


def build_protocol() -> dict:
    # Verify exact Wilson values before writing
    w48_0fail = wilson_ci_95(0, 48)
    w48_44pass = wilson_ci_95(44, 48)
    w48_40pass = wilson_ci_95(40, 48)
    w96_0fail = wilson_ci_95(0, 96)
    w96_85pass = wilson_ci_95(85, 96)
    w96_77pass = wilson_ci_95(77, 96)
    w73_0fail = wilson_ci_95(0, 73)
    assert abs(w48_0fail["wilson_95_high_pct"] - 7.4052) < 0.02

    protocol = {
        "protocol_id": "visnir_stage_b_frozen_protocol_20261222_v2",
        "protocol_version": "2.0-signoff-ready",
        "status": "FROZEN_FOR_SASAGE_AND_REVIEW_SIGNOFF_NOT_EXECUTED",
        "execution_authorization": {
            "stage_b_mc_executed": False,
            "requires_explicit_signoff_before_tier1_tier2": True,
            "scope_tier": "L2_engineering_comparison_and_redline_screening_only",
            "hardware_L3_certification_claimed": False,
        },
        "band_stack_and_geometry": {
            "zero_uv_policy": {
                "route_4b_working_band_nm": [405.0, 900.0],
                "route_4b_primary_design": {
                    "label": "4b_K10",
                    "wavelengths_nm": [406.0, 409.0, 414.0, 464.0, 475.0, 659.0, 670.0, 890.0, 894.0, 898.0],
                },
                "route_5a_working_band_min_center_nm": 413.0,
                "route_5a_primary_design": {
                    "label": "5a_K8_margin",
                    "wavelengths_nm": [413.0, 445.0, 488.0, 515.0, 638.0, 685.0, 808.0, 905.0],
                    "supplier_catalog_min_pairwise_gap_nm": 17.0,
                    "rlt850_excluded": True,
                },
                "matched_wavelength_control": {
                    "label": "same8_diagnostic_control",
                    "wavelengths_nm": [413.0, 450.0, 515.0, 638.0, 660.0, 685.0, 808.0, 850.0],
                    "role": "algorithmic_control_only_not_5a_procurement_baseline",
                },
                "sample_plane_sub400_power_ratio_limit": 1.0e-4,
                "sample_plane_sub400_numerator_domain_nm": [200.0, 400.0],
                "sample_plane_sub400_denominator_domain_nm": [200.0, 1100.0],
                "reference_plane": "downstream_of_final_illumination_filter_and_combiner_upstream_of_sample",
                "minimum_unified_modeled_longpass_filter": {
                    "cutoff_edge_nm": 405,
                    "stopband_od": 4,
                    "recommended_margin_spec": {"cutoff_edge_nm": 405, "stopband_od": 5},
                    "requires_filter_bypass_baffle_ratio_below_per_incident": 3.7e-5,
                    "requires_L3_physical_measurement_and_LOD_verification": True,
                },
            },
            "film_stack": {
                "name": "4-layer_PMMA_PSS_SOC_TiO2_on_Cu",
                "barc_included": False,
                "n_parameters": 8,
                "parameter_names": [
                    "L0_um",
                    "beta_x_deg",
                    "beta_y_deg",
                    "PMMA_nm",
                    "PSS_nm",
                    "SOC_nm",
                    "TiO2_nm",
                    "dz_arm_um",
                ],
                "material_caliber": "Caliber_II",
                "material_sources": {
                    "PMMA": "Sultanova_dispersion_extrapolated_below_437nm",
                    "window_RF": "Corning_7980_proxy_3mm_C79_80",
                    "Cu": "Johnson_Christy",
                    "TiO2": "Siefke_ALD",
                    "PSS_SOC": "frozen_proxy_optical_constants",
                    "detector_responsivity": "Hamamatsu_S1337_16BQ",
                },
                "nominal_center_gap_um": 100.0,
                "public_search_box": {
                    "L0_um": [90.0, 110.0],
                    "beta_x_deg": [-0.0155, 0.0155],
                    "beta_y_deg": [-0.0155, 0.0155],
                    "PMMA_nm": [10.0, 95.0],
                    "PSS_nm": [1.0, 25.0],
                    "SOC_nm": [15.0, 80.0],
                    "TiO2_nm": [12.0, 85.0],
                    "dz_arm_um": [-10.0, 10.0],
                },
            },
            "roi_geometry": {
                "n_rois": 5,
                "roi_centers_um": [
                    [0.0, 0.0],
                    [-250.0, 0.0],
                    [250.0, 0.0],
                    [0.0, -250.0],
                    [0.0, 250.0],
                ],
                "roi_disk_radius_um": 100.0,
                "roi_disk_area_m2": float(math.pi * (100e-6) ** 2),
                "local_gap_formula": "L_i = L_0 + x_i * tan(beta_x) + y_i * tan(beta_y)",
            },
        },
        "dual_track_comparison_protocol": {
            "common_wall_clock_s": 1.0,
            "track_1_physical_irradiance_exposure_chain": {
                "purpose": "End-to-end hardware comparison under matched sample-plane time-averaged irradiance/radiant exposure within identical wall-clock time t_wall.",
                "reference_plane": "sample_incident_plane_after_final_filter_and_combiner",
                "spectral_integration_domain_nm": [200.0, 1100.0],
                "roi_geometry_and_effective_area": "5 circular ROIs, radius 100 um, area 3.141593e-8 m^2 each",
                "matched_quantity": "time_averaged_sample_plane_total_irradiance_W_per_m2_and_total_exposure_J_per_m2_over_t_wall",
                "matching_tolerance": {
                    "simulation_exact_normalization_rel": 1.0e-6,
                    "physical_or_sensitivity_audit_rel": 0.01,
                },
                "mismatch_disposition": "Any configuration exceeding +/-1.0% irradiance/exposure match is flagged irradiance_mismatch_disqualified, excluded from primary head-to-head claims, and retained in sensitivity appendix.",
                "route_4b_overhead_accounting": {
                    "acquisition_topology": "parallel_6step_common_PZT_spectrometer",
                    "opd_steps_nm": [0.0, 154.0, 308.0, 462.0, 616.0, 770.0],
                    "wall_time_equation": "t_wall = 6 * (t_exp_4b + t_pzt_settle_4b + t_readout_4b + t_overhead_4b)",
                    "required_hardware_parameters": [
                        "source_spectral_radiance_W_per_m2_sr_nm",
                        "entrance_and_sample_etendue_m2_sr",
                        "slit_width_um_and_grating_efficiency",
                        "pixel_LSF_and_dispersion_nm_per_pixel",
                        "pixel_full_well_capacity_e",
                        "conversion_gain_e_per_ADU",
                        "dark_current_e_per_s_and_read_noise_e_rms",
                        "frame_readout_time_s_and_pzt_settle_time_s",
                    ],
                    "saturation_rule": "max_pixel_electrons > full_well_capacity -> saturation_failure (retained in denominator)",
                },
                "route_5a_overhead_accounting": {
                    "acquisition_topology": "serial_per_line_4step_CW_dichroic_combiner",
                    "opd_steps_formula": "opd_km = m * lambda_k / 4 for m in {0, 1, 2, 3}",
                    "wall_time_equation": "t_wall = sum_{k=1..K} [t_switch_k + t_blank_k + 4 * (t_exp_5a_k + t_pzt_settle_5a + t_tia_adc_5a + t_overhead_5a)]",
                    "required_hardware_parameters": [
                        "per_line_rated_and_attenuated_CW_power_mW",
                        "dichroic_combiner_port_transmission_and_reflection_loss",
                        "channel_extinction_crosstalk_matrix",
                        "laser_switch_blanking_and_settle_time_s",
                        "pzt_step_settle_time_s",
                        "TIA_feedback_bandwidth_thermal_and_shot_noise",
                        "ADC_24bit_quantization_and_dynamic_range_clipping",
                    ],
                    "saturation_rule": "TIA_or_ADC_clipping -> saturation_failure (retained in denominator)",
                },
            },
            "track_2_modulated_electrons_covariance_algorithmic": {
                "purpose": "Equal-information algorithmic comparison isolating PZT demodulation and inverse-problem conditioning.",
                "reference_plane": "demodulated_complex_observation_plane_r_hat",
                "modulated_electron_estimator": "N_mod_ik = |C_ik| * R(lambda_k) * dt_k / q_e",
                "covariance_acceptance_metric": "Demodulated real/imag covariance Sigma_ik = (M_k^+ diag(var_frames_ik) (M_k^+)^T)_{[1:3,1:3]} / cal_e_ik^2",
                "matching_rules": {
                    "matched_wavelength_control_same8": {
                        "criterion": "Per-ROI, per-channel match on N_mod_ik and tr(Sigma_ik)",
                        "tolerance_rel": 0.005,
                    },
                    "heterogeneous_K_primary_4bK10_vs_5aK8margin": {
                        "criterion": "Matched total effective modulated electrons sum_k N_mod_ik per ROI (primary) and matched trace of inverse-variance budget sum_k tr(Sigma_ik^-1) (secondary sensitivity)",
                        "tolerance_rel": 0.01,
                    },
                },
                "mismatch_disposition": "Tolerance violation, demodulation cond(M_k) > 3.0, or missing channel is labeled track2_mismatch_or_missing_channel and retained in scheduled denominator.",
            },
        },
        "speckle_and_fiber_kernel_protocol": {
            "configurations": {
                "FS": "Free-space baseline without fiber delivery",
                "F1": "Single-mode / PM fiber delivery, static (no mode scrambling)",
                "F3": "Multimode fiber delivery with mechanical/piezo mode scrambler",
                "F4": "Multimode fiber delivery with high-speed intra-exposure scrambling + wavelength/polarization diversity",
            },
            "pre_run_freeze_items": [
                "wiring_and_label_mapping",
                "fiber_core_NA_and_length_spec",
                "optical_switch_and_mode_scrambler_schedule",
                "intra_exposure_averaging_and_calibration_sequence_hash",
            ],
            "physical_quantity_and_denominator": {
                "injection_domain": "normalized_complex_interference_field_multiplicative_factor_(1 + delta_s)",
                "residual_percentage_denominator": "speckle_free_channel_cross_term_amplitude_for_complex_RMS_and_mean_DC_intensity_for_intensity_contrast",
                "shot_noise_separation": "Speckle multiplicative covariance is modeled strictly separately from Poisson photon shot noise and detector read noise; no double-counting of static or frame/time terms.",
            },
            "four_dimensional_correlation_kernel": {
                "formula": "C^(f)_{ij}(k,l,m,n,t,t') = C^(f)_{static,ij}(k,l) + C^(f)_{ROI,ij} * C^(f)_lambda(k,l) * C^(f)_frame(m,n) * C^(f)_t(t,t')",
                "dimensions": ["ROI (i,j in 0..4)", "wavelength (k,l)", "PZT_frame (m,n)", "wall_time (t,t')"],
                "static_term_rule": "Shared across PZT frames within one specimen measurement of configuration f; does not average down over PZT steps.",
                "dynamic_term_rule": "Decays across independent scrambling realizations / frames / time according to calibrated effective independent mode count M_eff and correlation scales (rho_ROI, delta_lambda_c, rho_frame, tau_c).",
                "matrix_validation": {
                    "psd_check": "min_eig(C) >= -1e-12 required; negative modes below tolerance trigger protocol_invalid_kernel halt",
                    "separability_check": "Record Frobenius relative residual between empirical 4D calibration covariance and separable Kronecker fit",
                },
            },
            "descriptive_sensitivity_tiers_pct": [0.0, 1.0, 3.0],
        },
        "wavelength_drift_and_inherited_perturbations": {
            "wavelength_drift_model": {
                "formula": "delta_lambda_k(m,t) = a(t) + b(t)*(lambda_k - lambda_star) + c(t)*(lambda_k - lambda_star)^2 + eps_k(t) + eta_{k,m}",
                "pivot_wavelength_nm": 650.0,
                "scale_spec_reference_edge_nm": [405.0, 905.0],
                "scale_calibration_rule": "|b * (905 - 650)| = delta_spec_pm",
                "tiers_pm": [1.0, 2.0, 5.0],
                "first_order_center_gap_scale_at_100um_400nm_nm": [0.25, 0.50, 1.25],
                "modes": {
                    "additive_common": {
                        "description": "a drawn from symmetric +/-delta_spec or truncated N(0, (delta_spec/2)^2) on [-delta_spec, +delta_spec]; b=c=eps=0",
                    },
                    "axis_scale": {
                        "description": "a=0, b calibrated at pivot 650 nm so max edge excursion equals +/-delta_spec; optional quadratic curvature c archived separately",
                    },
                    "channel_independent_zero_mean": {
                        "description": "eps_k i.i.d. truncated N(0, (delta_spec/2)^2) on [-delta_spec, +delta_spec], centered with equal weights 1/K so sum_k eps_k = 0",
                        "centering_weights": "uniform_1_over_K",
                    },
                    "joint": {
                        "description": "Combined additive common + axis scale + centered channel-independent drift + intra-frame jitter eta_{k,m} with logged time trajectory",
                    },
                },
                "intra_and_inter_frame_tracks": {
                    "intra_frame_4b": "Common wavelength drift shared across all parallel channels within frame m; inter-frame drift evolves across m=0..5",
                    "intra_frame_5a": "Per-line drift evolves across serial line slots k=0..K-1 and PZT steps m=0..3",
                },
            },
            "inherited_physical_perturbations": {
                "code_reference": "work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4/blind_solver_v4.py:139-178 & stage2_noise_generator.py:34-46",
                "tiers_tuple_order": ["Tier1_typical", "Tier2_spec", "Tier3_stress"],
                "B1b_film_nk_rel_dn_and_abs_dk": [[0.005, 1.0e-4], [0.01, 3.0e-4], [0.05, 1.0e-3]],
                "E2_reflectance_dispersion_loss": [0.002, 0.005, 0.015],
                "B3_air_index_ppm": {"levels_ppm": [1.0, 3.0, 10.0], "modes": ["common_air", "cav_only", "independent"]},
                "D1_roi_center_shift_um_scale_rot_deg": [[1.0, 0.001, 0.1], [3.0, 0.003, 0.3], [10.0, 0.01, 1.0]],
                "B2_vibration_and_thermal_drift": {
                    "B2a_gap_drift_nm_and_vib_rms_nm": [[0.2, 0.1], [0.5, 0.3], [2.0, 1.0]],
                    "B2b_tilt_drift_deg_and_vib_rms_deg": [[2.0e-4, 1.0e-4], [5.0e-4, 3.0e-4], [2.0e-3, 1.0e-3]],
                },
                "RF_window_thermal_and_thickness": {
                    "delta_T_K_tiers": [0.05, 0.15, 0.50],
                    "delta_d_rf_nm_tiers": [5.0, 15.0, 50.0],
                },
                "PZT_trajectory_errors": {
                    "scale_err_rel_tiers": [0.001, 0.002, 0.005],
                    "jitter_nm_rms_tiers": [0.1, 0.2, 0.5],
                    "quadratic_hysteresis_rel_tiers": [0.0, 0.002, 0.005],
                    "logarithmic_creep_nm_tiers": [0.0, 0.2, 0.5],
                },
            },
            "named_independent_rng_substreams": [
                "process_specimen_geometry_and_films",
                "independent_prior_calibration_center",
                "B1b_film_nk",
                "E2_reflectance_loss",
                "B3_air_index",
                "D1_roi_alignment",
                "B2_vibration_and_drift",
                "RF_window_temperature",
                "wavelength_common_and_scale",
                "wavelength_channel_independent",
                "PZT_step_trajectory",
                "speckle_static_and_dynamic",
                "photon_shot_noise",
                "detector_readout_and_TIA_ADC",
                "solver_blind_initialization",
            ],
        },
        "hard_gates_and_failure_accounting": {
            "primary_geometry_gates": {
                "center_gap_abs_error_nm_lt": 1.0,
                "max_biaxial_tilt_abs_error_deg_lt": 0.002,
                "zero_film_bound_hit_margin_nm_gt": 0.05,
            },
            "five_roi_outer_hard_gate": {
                "max_5roi_err_nm_le": 2.5,
                "approved_by": "sasage",
                "roi_set": "all_5_ROIs_center_and_4_outer_250um_axes",
            },
            "joint_pass_definition": (
                "trf_accepted == True AND |delta_L0_nm| < 1.0 AND max(|delta_beta_x_deg|, |delta_beta_y_deg|) < 0.002 "
                "AND min_film_margin_to_box_nm > 0.05 AND max_5roi_err_nm <= 2.5 AND not critical_failure"
            ),
            "critical_failure_union_retained_in_denominator": [
                "fringe_order_jump (|delta_L0_nm| > 100.0)",
                "film_or_geometry_bound_hit (margin <= 0.05 nm for films)",
                "detector_or_ADC_saturation",
                "missing_or_dropped_channel",
                "solver_fallback_or_no_acceptable_solution",
                "invalid_calibration_or_psd_violation",
                "corrupted_data_or_track_mismatch",
            ],
            "denominator_rule": "All critical failures and non-convergent events are strictly retained in the pre-registered denominator n=48; never dropped or replaced.",
            "audit_separation_rule": "Report DE budget-exhaustion count separately from final TRF accepted-and-gate-passing count.",
        },
        "sample_size_pairing_and_statistics": {
            "approved_sample_tier": "engineering_screening_n48",
            "approved_by": "sasage",
            "independent_bottom_sample_count_n": 48,
            "stratified_sampling_plan": {
                "total_independent_specimens": 48,
                "strata": [
                    {"name": "nominal_interior", "count": 16, "description": "Interior L0 in [92, 108] um, interior films > 2 nm from bounds, moderate tilt"},
                    {"name": "near_gap_and_film_boundary", "count": 12, "description": "Near public gap ends (90.015-91.0 / 109.0-109.985 um) and/or films within 0.15-1.0 nm of box edges"},
                    {"name": "large_tilt_and_arm_stress", "count": 10, "description": "High biaxial tilt (0.010-0.015 deg) and large reference arm offset (+/-7 to +/-9.6 um)"},
                    {"name": "recipe_weak_and_strong_extremes", "count": 10, "description": "Conditioning-extreme 4-layer PMMA/PSS/SOC/TiO2 stacks drawn across RECIPES_4 neighborhoods"},
                ],
                "repeated_noise_seed_rule": "Multiple noise realizations per specimen ID are analyzed as within-specimen variance and NEVER inflate the independent denominator above n=48.",
            },
            "wilson_95_two_sided_benchmarks": {
                "n48_zero_failure": w48_0fail,
                "n48_pass_44_of_48_for_80pct_lower": w48_44pass,
                "n48_pass_40_of_48_for_70pct_lower": w48_40pass,
                "reference_n73_zero_failure_min_for_5pct_upper": w73_0fail,
                "reference_n96_zero_failure": w96_0fail,
                "reference_n96_pass_85_of_96_for_80pct_lower": w96_85pass,
                "reference_n96_pass_77_of_96_for_70pct_lower": w96_77pass,
            },
            "explicit_scope_disclaimer": (
                "Engineering screening tier n=48 has a two-sided 95% Wilson upper bound of 7.41% (7.405%) even at 0/48 failures. "
                "It is authorized ONLY for L2 dual-route engineering comparison and redline screening, and EXPLICITLY DOES NOT claim "
                "a <=5% critical-failure-rate upper bound (which requires at least n>=73 at 0 failures, or n=96 for 3.85% upper bound)."
            ),
            "pairing_and_inference": {
                "pairing_key": "independent_bottom_specimen_id (00..47)",
                "shared_across_routes": "Underlying 8-parameter physical specimen and environmental latent perturbation trajectories",
                "independent_across_routes": "Architecture-specific shot/readout/TIA/speckle observation noise realizations",
                "paired_metrics": [
                    "per_ID_win_loss_tie_contingency_and_exact_McNemar_test",
                    "paired_error_difference_median_and_Q95",
                    "stratified_bootstrap_paired_95pct_CI (B=10000 resamples within strata, fixed seed, unit=specimen_ID)",
                ],
                "multiplicity_control": {
                    "primary_confirmatory_family": [
                        "4b_K10 vs 5a_K8_margin joint hard-gate pass rate difference on Track 1 Tier-1 (typical)",
                        "4b_K10 vs 5a_K8_margin joint hard-gate pass rate difference on Track 1 Tier-2 (joint spec stress)",
                    ],
                    "primary_fwer_method": "Holm-Bonferroni at family-wise alpha=0.05",
                    "secondary_exploratory_endpoints": [
                        "Track 2 equal-modulated-electron comparisons",
                        "Single-factor drift (+/-1/+/-2/+/-5 pm) and speckle (0%/1%/3%) sweeps",
                        "same8 matched-wavelength algorithmic controls",
                        "MAP prior-assisted secondary protocol",
                    ],
                    "secondary_inference_rule": "Reported descriptively with unadjusted paired CIs and explicitly labeled exploratory.",
                },
            },
        },
        "three_role_isolation_and_prior_policy": {
            "roles": ["observer_subprocess", "blind_solver_subprocess", "independent_scorer_subprocess"],
            "observer_rules": [
                "Independent OBS_MASTER_SEED never accessible to solver",
                "Writes observations/*.npz strictly matching whitelist (wave_nm, r_hat, sigma_r, frames_e, opd_nom_nm, cross_cal_e) with opd_true_nm permanently excluded",
                "Commits private truth via truth_commitment_sha256 inside observation_seal.json before solver execution",
            ],
            "solver_rules": [
                "Independent SOLVER_MASTER_SEED",
                "Installs deny-by-default sys.addaudithook blocking scoring_only/, observer.py, scorer.py, and external process spawning",
                "Outputs isolation_probe.json bound into fit_seal.json",
                "Primary protocol is A01 (prior-free); any MAP prior protocol requires an independent pre-sealed calibration source and separate run_id",
            ],
            "scorer_rules": [
                "Verifies capsule_public.json, scientific_frozen_inputs.json, observation_seal.json, fit_seal.json, and all payload SHA-256 digests BEFORE opening scoring_only/truth_private.json",
                "Executes deterministic in-memory single-byte tamper rejection checks on observation, fit, truth, and plan payloads",
            ],
        },
    }

    out_path = OUT / "protocol_stage_b_frozen.json"
    atomic_json(out_path, protocol)
    print(f"Wrote {out_path} ({file_sha256(out_path)})", flush=True)
    return protocol


if __name__ == "__main__":
    build_protocol()
