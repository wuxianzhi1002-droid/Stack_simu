# B4a attempt record

- `run_b4a_reference_camera_v1.py` and its v1 summaries are superseded due to inconsistent coordinate mapping. Retained for history.
- Earlier v2 summary attempts are superseded; retain them, do not cite them.
- `raw/*_v2.npz` are the authoritative 39 main-branch camera-mapped ray arrays. Parent audit `review/B4a_main_world_geometry_audit_v1.json` reports 39/39 passed coordinate, validity, aperture and declared-body checks.
- Final v3 summaries were rebuilt from those raw arrays; no main or q optical trace was rerun.
- q summary v3 reuses the parent independent 173-branch finite camera reachability audit; non-q=-1 CCD hits are zero only for that finite pilot.
