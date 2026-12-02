# Reproduction: completed-pair coverage snapshot audit

Run from repository root after or during the v57 2 nm all-order scan:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_completed_pairs_v1.py
```

The script reads the current JSONL and checkpoint without modifying them, verifies the V60 37-node area weights sum to one, groups only fiber/wavelength cells containing exactly orders m=37..111, unions the 16 accepted-direction masks across orders, and computes `sum(area_weight*accepted_count)/(sum(area_weight)*16)`. It writes a timestamped JSON snapshot in the scan result directory. It checks whether the source changed during the read and whether a full completion/hash gate passed. Partial snapshots are diagnostic only; they do not bound wavelength or NA between samples and do not include physical bodies, order efficiency, diffraction, or fixed extraction.
