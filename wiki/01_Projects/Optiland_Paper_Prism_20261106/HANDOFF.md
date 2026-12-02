# Cross-disperser handoff

Task: TASK_OPTILAND_PAPER_PRISM_20261106_01.
Source thread: 01a1a780-3304-7523-92d7-697e2a9909bb.
Target thread: local / 01a1a760-57c7-7fd3-9af7-a5c64904f62b; read live before dispatch, idle.

User authorizes the target Optiland chat to add the cross-dispersing prism using this chat's system parameters, simulate whether orders separate, and the source chat to independently review results. Local small native traces and new isolated files are within scope. No remote run or whole-instrument PSF qualification.

## Frozen sources

- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json
- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/material_caf2_2014.json
- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/design_model_v3.py
- work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/ (accepted existing Step1; preserve)
- wiki/01_Projects/Optiland_Paper_Parameters_Step1_20261105/ORDER_OVERLAP_DIAGNOSIS_20261106.md

## Parameters

Band200–600nm; 25mm collimated circular pupil;54.49lines/mm;alpha46deg;gamma7.5deg;grating clear50x40mm;selected work orders44–131 each assigned its own interval.
CaF2 Corning Code9575,2014 coefficients from frozen material JSON; n relative to N2 at20C, ambient n=1 boundary approximation. Apex55deg; reference400nm; nominal reference incidence41.7416851104deg.
Forward surface normals in source/design coordinates:
h1=[0.46963514891672226,0.7574702464757731,0.4535213915637272]
h2=[0.7157099888756027,-0.10033245257675813,0.6911531022744651]
Place entrance center at80mm along reference grating-out=[0.7131857486274185,0.13052619222005157,0.6887154718018775]; nominal internal reference propagation45mm; face clear50x40mm. Need verify native actual intersections and finite face clipping. Nominal dimensions are candidate geometry, not assumed passes.

## Implementation and review

Target is sole writer for new model directory work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/ (or explicit noncolliding increment). Source writes only this review wiki directory. Do not both write the same state/source/log.
Retain explicit Step1 project-local grating interaction; native Optiland planar geometry/material dispersion and refraction for both prism faces; independent vector Snell is reviewer benchmark, not whole custom propagation mislabeled native. Do not modify site-packages. No imaging lens, detector, fibers or slit model this stage.

Acceptance distinguishes:
1. Previously coincident wavelength-order pairs acquire a wavelength-dependent cross-angular separation.
2. Spatial envelopes of finite25mm collimated beams on a clearly named common reference plane may still overlap; report gaps and overlaps, not center distance alone.
3. Ideal f=300mm directional projection may illustrate later focal format but must be labeled analytical equivalent, not native camera/detector or actual spectral-line resolution.

Use no-prism and constant-index prism controls, not only same-wavelength different orders. For adjacent order m,m+1, sample common products q=m*lambda across intersection of both assigned product intervals; compare lambda1=q/m and lambda2=q/(m+1). Include endpoints/interior across all87 adjacent pairs; never compare at dissimilar main dispersion and call that cross-separation. Check after-prism local main/cross bases and projected common-main coordinate/interpolated nearest approaches if evaluating full traces.
Quantify87-pair minimum angular/cross slope gaps and worst wavelengths/orders, positive/negative signs, f300 equivalent, input/output full beam footprints and overlap. Trace at least every work-order band edge/center with25pupil points, increase in-band wavelength sampling and pupil convergence only as needed. Preserve per-face positions/directions, index values, valid/clip/TIR counts, full model poses/normals, source/code/output hashes, native vs independent residuals, material benchmarks, static figure, offline HTML and reproduce instructions.

## Verified source hashes

- results_v3/system_parameters_v3.json : 7881efc569cdd46e239445ed59cf6804202060df555d8c54ef44bb01811dcb95
- material_caf2_2014.json : 82918a1f7711f9b187d0d85111d8b5a41baaecc93b6697d9fe10a242e9567fe6
- design_model_v3.py : 2dafb9e298217b373f72bcfb9f30615790f7636e4385e57cd8498c260e0c7555
