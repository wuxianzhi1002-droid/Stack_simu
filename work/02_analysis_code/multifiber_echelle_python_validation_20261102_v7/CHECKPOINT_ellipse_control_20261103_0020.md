# v7 ellipse control checkpoint, 2026-11-03

## Completed
Direct RS versus the continuous analytic ellipse Airy reference was computed at 4096, 16384 and 32768 deterministic polar cells, with the same 400 nm/order 56/fiber 1/node 21 matched ellipse and the fixed 21x21 9 um detector patch. Every JSON stores both raw 21x21 pixel arrays. At 16k→32k, dispersion FWHM changed <1e-11 um, cross-dispersion <1e-9 um; on the v57 local calibration (3571.01 um/nm), the change is far below 0.001 nm. The direct RS edge pixel fraction is 1.1220687%, unchanged from 16k and above the 1% criterion; Airy edge fraction is 0.0666609%. Thus the *pixelated image and FWHM* are stable for this control while the requested edge-energy criterion does not pass. This ideal-ellipse control is not a v57 optical performance conclusion.

## Files and SHA-256
- Code `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/direct_rs_vs_ellipse_airy_control_32768.py`: `A07BD223306C7AEDFB3D88AD296A54C3C9615E35FBA5A6BD31EC9D07084B01B1`
- Result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/direct_rs_vs_ellipse_airy_control_32768.json`: `FC208A9D70E7C77C8276922D039D2AAB1AC5B9478037FB95E23AD34863022132`
- Figure `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/ellipse_rs_16384_32768_convergence.png`: `F2D3D23927A4C777C2AEAE0510FDB28639425C434E7F72E7994AD81EDEF8405A`

## Next
Proceed sequentially to real v57 single-source FFT cross-check (same fixed 400 nm/order 56/fiber 1/node 21): zero-OPD and actual OPD, against 16,384-ray direct RS, and compare actual OPD against the saved sparse native Huygens anchor. No OpticStudio process is used. After the single-point model passes its local image comparison, extend to independent source-position holdout, then full-core and spectral/ordinal refinement.
