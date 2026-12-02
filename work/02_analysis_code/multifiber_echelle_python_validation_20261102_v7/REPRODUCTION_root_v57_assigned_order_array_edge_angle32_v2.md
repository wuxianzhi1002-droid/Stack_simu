# Reproduction: v57 assigned-order active-array edge root audit, 32 directions v2

- Script: `root_v57_assigned_order_array_edge_angle32_v2.py`
- Same ray model, core-node set, edge bracket and bisection method as v1; doubles azimuth from 8 to 16 at radial order 2 (16→32 directions), with the 16-direction set nested.
- Cases: m97 [226.9375,227.0] nm; m96 [229.25,229.3125] nm. Every sampled ray changing outside→inside is bisected to wavelength bracket ≤1e-8 nm; all 37×32 rays are checked at the max threshold ±1e-7 nm.
- Command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/root_v57_assigned_order_array_edge_angle32_v2.py`
- Output: `edge_root_audit_angle32.json` in the adaptive 0.0625 nm result directory.
- Limits: fixed 37 core nodes and nested 32-angle grid only; not continuous NA/core/wavelength, mechanical, diffraction, extraction, or resolution proof.
