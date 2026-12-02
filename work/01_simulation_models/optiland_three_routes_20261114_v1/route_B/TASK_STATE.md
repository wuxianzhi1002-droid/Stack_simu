# Route B task state — final executor handoff

Task identity: `TASK_OPTILAND_THREE_ROUTES_20261114_01_B` — simultaneous dichroic split bands. Scope remained route_B only; route A/C files were not read or modified. No native full-band retrace was repeated because the frozen v3 run and all inputs were unchanged.

## Completed execution

- Reused the native Optiland wide-layout sweep: orders 44–131 (88 total), 17 wavelength nodes/order, 7,680 source/core/pupil histories/node, 1,628 raw conditions, 12,503,040 ray-condition histories; saved checkpoint runtime 381.862 s.
- Reused corrected global-path audit v2 and independent verifier v3. The audit tested 81,089,286 alive segments and excluded 111,354 dead/nonfinite segment coordinates. First-loss ray-condition histories by stage 0/1/2/5: 3,348,800 / 7,074,188 / 1,873,482 / 203,162. Corrected overlay leaves zero weighted CCD output for all fibers in all three channels.
- Positive controls: known entrance OAP hits 7,680/7,680; native echelle forward hit 7,680/7,680; reverse negative control 0. Verifier confirms 1,628 raw/overlay links, masks and weight identities.
- Completed bounded translation/roll screens already present, then three fixed fold-axis pilots (`ai`, `ci`, `minus_ci`), 12 native channel/wavelength conditions each. RED still has strong fold re-hits on downstream return segments; no full alternative layout was run.
- Generated final A1–A7 table, sparse pre-overlay detector projections and centroid CSV, interactive 3D HTML, report, reproduction instructions and manifest. Figure v2 uses separate detector axes; the earlier v1 plot is retained as superseded due a shared-axis plotting defect. Figures explicitly identify pre-overlay data and non-CAD visualization bounds.

## Result and remaining limits

Current three-channel wide arrangement: FAIL after corrected global obstruction masks. This is a result for the fixed candidate, not a universal impossibility claim. Ideal splitter fractions/order intervals tile the band nominally, but actual optical output is zero. A1–A3 fail for this route candidate; A4–A7 fail or remain unverified as detailed in the final report. No PSF/ILS, measured coating response, complete mechanical entity envelope, fabrication tolerance, or L3 system qualification was produced.

## Primary artifacts

- Final report: `results/ROUTE_B_FINAL_REPORT_v1.md`
- Summary: `results/routeB_final_summary_v1.json`
- A1–A7 table: `results/routeB_A1_A7_gate_table_v1.csv`
- Interactive layout: `figures/routeB_interactive_3d_native_layout_v1.html`
- Sparse pre-overlay tracks: `figures/routeB_sparse_CCD_tracks_pre_overlay_v2.png`
- Audit + verifier: `results/global_path_audit_summary_v2.json`, `results/global_path_audit_verification_v3.json`
- Weighted ledger: `results/surface_power_global_audit_v2.csv`
- Fold pilots: `results/fold_screen_summary_fold_ai_r0_v2.json`, `fold_screen_summary_fold_ci_r0_v2.json`, `fold_screen_summary_fold_minus_ci_r0_v2.json`
- Reproduction: `REPRODUCE.md`; checksums: `results/manifest_routeB_v1.json`
- Route-specific wiki summary: `wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_B/Route_B_Final_Review_20261116.md`

## Validation and stop

L1 execution is recorded for the full native sweep and postprocessing. Bounded L2 mask/geometry checks and controls pass; optical system acceptance and L3 are not established. Route B executor work is complete and awaits parent review; no structural optimization or additional simulation is scheduled by this handoff.
