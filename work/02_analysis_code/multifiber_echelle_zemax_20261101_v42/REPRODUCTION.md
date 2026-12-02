# v42 Biconic native physics/dispersion

Exact task TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01 and report REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01. Run from repository root with existing `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe work/02_analysis_code/multifiber_echelle_zemax_20261101_v42/audit_native_biconic.py`.

Input: SHA-locked v41 model and report/surface table, v41 source config; dependencies: existing numpy/scipy/pythonnet/ZOS-API, v41 replay helpers, v38 exact native-tested Biconic sag and normal, v17 material index. No random sampling/seed. All files preserved; completed output refuses overwrite; only owned native application closes.

Function: native traces full 400um disk37 area x61 angular samples x5 at200/400/600nm through every physical surface; independently audits sag-normal reflection/grating/Snell/positive segments and first obstruction from finite mirrors/prism volumes. Saves raw bundle NPZ, weighted first-loss CSV, law summaries. Separately traces fixed-order chief wavelength perturbations ±.01/±.005nm for local detector dispersion and tangent, without changing physical surfaces. Outputs same version in work/04_results_and_datasets. Finite representatives are not fullband or linewidth qualification. Actual execution status resides in result JSON.
