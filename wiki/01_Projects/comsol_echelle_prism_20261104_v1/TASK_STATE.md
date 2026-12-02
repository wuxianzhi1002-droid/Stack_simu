# COMSOL echelle and prism prototype task state

Goal: create a runnable conventional echelle + cross-dispersion prism spectrometer based on the COMSOL 6.3 example.

Status: v6 model solved and independently reopened. At 15 sample wavelengths across three nonadjacent orders, each group has 331 frozen rays on the detector. N-BK7 versus n=1 prism control changes detector positions. Ray counts and geometric separation are execution/diagnostic evidence, not numerical convergence or optical qualification.

Key path: `work/01_simulation_models/comsol_echelle_prism_20261104_v1/`; solved model `prism_candidate_v6_solved.mph`; source and reproduction `BuildPrismV6.java`, `REPRODUCE.md`; detailed checks `measure_spot_v6_stdout.log`, `count_air_v6_stdout.log`; figure `prism_v6_centroids.png`.

Assumptions: 1.5 mm collimated beam, point source, one N-BK7 approximately 2-degree prism, baseline camera and 25 mm model detector. Parameters from COMSOL official baseline and prototype changes in BuildPrismV6.java.

Remaining: adjacent-order separation, realistic finite fiber, diffraction PSF, pixel integration, spectral coverage, convergence, and 0.020 nm resolution have not been assessed. If pursuing those, define wavelength range and detector/source parameters, and validate separately.

## Step 1 simplification — 2026-11-05

User requested only beam, echelle and cross-dispersion prism. Delivered `work/01_simulation_models/comsol_echelle_prism_20261104_v1/step1_beam_grating_prism/beam_echelle_prism_step1_zh.mph`. It has no lens or detector and uses an ordinary Grating physics feature. 273 geometrical rays at 523, 526, 529 nm solved; material-control trace comparison establishes prism influence after the grating for these sampled rays. V1/V2 had incident-beam prism overlap and were superseded by V3. Earlier v6 image-plane results did not verify traversal ordering; do not treat them as validation of this simplified configuration. Further stages await the user.

## Three-order check — 2026-11-05

Three adjacent orders 67, 68, 69 solved with three wavelengths each using the existing step1 model. Files and reproduction are under `work/01_simulation_models/comsol_echelle_prism_20261104_v1/step1_beam_grating_prism/`; final `echelle_prism_three_orders_visual_v1.mph`, comparison `three_orders_virtual_plane_v1.png`, details `THREE_ORDERS_README.md`. On a common virtual plane the center-ray order gaps are about 1.65 and 1.67 micrometers but the 1.5 mm beams overlap strongly; the separated rows are visible only in the magnified chief-ray visualization. No camera or detector was added. n=1 control and all 819 ray positions saved.
