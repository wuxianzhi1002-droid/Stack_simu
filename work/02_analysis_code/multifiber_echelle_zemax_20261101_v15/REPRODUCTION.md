# v15 fixed clear-path layout candidate

TASK_ID=TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01; REPORT_ID=REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.

Run existing POP_V2 Python on `work/02_analysis_code/multifiber_echelle_zemax_20261101_v15/run_native_p1.py` from repository root. The entire native builder/trace loop is preserved as a SHA-frozen local v13 dependency, whose own helper chain is local v8/v9/v10. No remote/installation; source/config saved before trace. Existing final report refuses overwrite, preexisting native process causes refusal, closes owned instance only.

`run_native_p1.py`: fixed geometry repair wrapper. C remains f500/R-1000/K-1 but its finite OAP segment shifts from50 to150mm offaxis; whole spectrograph is rotated so the actual relay chief reaches that segment, separating incoming focus cone from reflected collimated beam. The grating/prisms/camera/detector move as one fixed physical block, identically across all wavelength/order configurations. Camera-to-P3 chief distance increases240→600mm so its f350 return focus lies downstream of P3. Camera clear radius85→220mm and parent semi-diameter400mm are explicit finite geometry changes. One common detector shift from independent v13 calibration is frozen. Prism400mm face/200mm edge body vertices are rigidly transformed and recorded. No source core/NA/pixel/wavelength/FWHM criteria change.

`config_p1.json`: all input changes and fixed task/report/version namespace. Outputs/models share v15 namespace. This is a representative native candidate run; physical collision/positive propagation checks and subsequent fullband finite source geometry/PSF remain required. A representative chief inside the detector is not a final pass.
