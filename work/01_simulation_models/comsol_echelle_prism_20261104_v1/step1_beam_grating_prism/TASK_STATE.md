# Task state: 60-degree prism 200–600 nm sampled sweep

Goal: run the current 100 um beam, 60-degree N-BK7, grating/prism model across orders needed for 200–600 nm within 2 hours.
Status: 120-order geometric ray sweep and chief-ray n=1 control completed. Detailed inputs, scripts, commands, runtimes and results: `FULLBAND_REPRODUCE_V1.md`.
Outputs: `prism60_100um_fullband_visual_v1.mph`, `prism_fullband_samples_v1.csv`, `prism_fullband_summary_v1.json`, `prism_fullband_control_comparison_v1.csv`, `prism_fullband_summary_v1.png`.
Validation: L1 execution, finite 32760 extracted ray records and 360 chief-ray controls. Continuous coverage, full-ray surface events, UV transmission, diffraction and resolution unverified. Do not infer physical 200–600 nm acceptance from this model. The model uses wavelength samples and does not include UV absorption or detector. Next task, if requested: select UV-transmitting disperser with sourced optical constants/transmission, then model physical collection, imaging, diffraction and detection.
