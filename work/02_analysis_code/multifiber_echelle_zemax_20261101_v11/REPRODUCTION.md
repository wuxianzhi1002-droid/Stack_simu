# P1 direction seed search

Task/report: TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01 / REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.

`format_seed_search.py`: independent vector grating + fixed three-prism Snell seed search, using preserved HERAEUS SUPRASIL_1_2A within actual catalog validity. Actual two physical prism faces are fixed in all wavelengths; this step has no finite-body/image/PSF qualification. Same-sign and opposite-sign apex25–65deg, incidence offsets±15deg, signs listed in report; DE seed20261101, popsize12/maxiter100, local CPU only.

Run from repository root with existing `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe work/02_analysis_code/multifiber_echelle_zemax_20261101_v11/format_seed_search.py`. Dependencies numpy/scipy, and frozen local v8 material parser. Results in matching v11 result directory; existing final search output refuses overwrite. This chooses a prescription to build and test in native Zemax; it does not replace that native work. Source SHA and actual material catalog SHA are recorded. Compared with original seed, all three prism materials are UV-grade fused silica because local MISC CaF2 is out of range at 200nm.
