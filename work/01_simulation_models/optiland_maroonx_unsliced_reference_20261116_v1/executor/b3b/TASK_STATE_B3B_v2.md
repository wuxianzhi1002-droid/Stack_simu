# TASK_STATE_B3B

- Task: `TASK_OPTILAND_MAROONX_UNSLICED_20261116_01`, stage `B3b_ONLY`.
- Status: `B3B_READY_FOR_PARENT_REVIEW`; stop at B3b.
- Scope: fixed ideal selective splitter plus two fixed CaF2 grisms; no camera/CCD/B4/C.
- Frozen sources: `dispatch/stage_B3_fixed_routing_candidate_v1.json`, `executor/b2/case_list_v1.json`, `review/B3b_q_expected_enumeration_v1.json`; hashes are recorded in `B3b_delivery_manifest_v1.json`.
- Main q=-1: 39 case-arm native traces; 23,445 ray records each; full source denominator retained. Parent independent audit `review/B3b_selected_new_native_audit_v1.json` passed all 39.
- q diagnostic: 173 unique `(arm, case_id, q)` branches, q=-5…0. Reconciliation `results/B3b_unique_q_branch_reconciliation_v1.json`: 39 master q=-1 reused, 4 parent-reviewed q=0 reused, 130 new Optiland native exit increments; 3,047,850 new surface interactions. Old checkpoint lists 182 registration records because 9 are duplicate metadata rows; do not interpret as 182 unique branches.
- Parent full q audit: `review/B3b_all173_native_audit_v1.json`, passed 173/173, `bad=[]`; catalog `review/B3b_final_case_q_catalog_v1.json`.
- Metadata interpretation: `propagating_from_entry` stores the grism-entry active mask (`valid[:,2]`); exit propagation is `valid[:,3]` / `exit_native_active`. q branches are diagnostic and their weights are not additive physical efficiency.
- Main fiber source weights: 1.0 per fiber; B2 accepted branch 0.4 per fiber; no splitter/grism geometric loss in the 39 selected conditions. This is conditional geometric routing, not absolute efficiency.
- Footprints and figure are finite sampled diagnostics; no continuous wavelength convergence or CCD result is claimed.
- Reproduction: `REPRODUCE_B3b.md`; deliverables and hashes: `B3b_delivery_manifest_v1.json` and `.sha256`.

- Parent-reviewed geometry figure: `review/B3b_native_layout_v1.png`; local supplementary figure: `figures/B3b_native_geometry_350nm_overlap_v2.png`.
