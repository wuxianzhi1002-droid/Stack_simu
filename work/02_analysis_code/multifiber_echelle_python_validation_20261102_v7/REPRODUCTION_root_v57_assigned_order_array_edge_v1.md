# Reproduction: v57 assigned-order active-array edge root audit v1

- Script: `root_v57_assigned_order_array_edge_v1.py`
- Runtime: repository Python with NumPy and the frozen v57 ray model.
- Inputs: the v4 candidate pilot's trace function, wavefront ray model, and v60 source-node table.
- Cases: fiber1/m97 in [226.9375, 227.0] nm and fiber1/m96 in [229.25, 229.3125] nm.
- Method: for each of 37 core nodes x 16 NA directions that changes from `outside_array` to `in_array` across the coarse interval, bisect the active-array edge crossing until the wavelength bracket is ≤1e-8 nm. Then independently retrace all 592 rays 1e-7 nm before/after the latest sampled crossing.
- Command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/root_v57_assigned_order_array_edge_v1.py`
- Output: `edge_root_audit.json` in the adaptive 0.0625 nm result directory.
- Limits: root brackets apply only to the fixed sampled core/NA grid and geometric model; they do not bound continuous source/angle/wavelength domains or physical/LSF behavior.
