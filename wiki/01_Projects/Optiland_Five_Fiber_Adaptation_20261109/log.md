# Execution log

## 2026-11-09

- Read and SHA256-verified the formal stage prompt; checked for nested AGENTS.md rules and verified the frozen baseline/dependency hashes.
- Created the isolated execution directory only. Source camera, prism, grating, order, and material files remained read-only.
- Central core scan completed: 88 orders x 9 nodes x 96 core x 96 pupil samples = 7,299,072 rays. All sampled rays stayed inside the CCD and passed modeled surfaces.
- Local order 45/46 overlap was confirmed by direct CCD pixel hits: 113 common pixels at 4x24, 123 at 8x64, and 128 at 10x96. A 17-node/order scan found cross-order same-pixel hits in 17 wavelength-pair combinations. Width changes at the final local levels stayed below 2%; minimum pixel-support spacing is zero because supports overlap.
- Boundary azimuth refinement from 96 to 128 saved.
- Since the center fiber fails, did not search fiber pitch. Completed p=400 um five-fiber preview: 36,495,360 rays, all sampled hits inside the CCD. Same-pixel support overlap appears in 204,897 pixels across 779 fiber/order group pairs; after one-pixel dilation, 333,841 pixels overlap.
- Worst sampled local p=400 collision is Fiber 2/order 123 at 212.822681 nm versus Fiber 5/order 124 at 211.531930 nm, sharing 236 pixels. This is geometric overlap, not measured crosstalk.
- The first five-fiber trace pass reached all 88 orders; the initial combined postprocessing loop was stopped after it became inefficient. Saved raw ray arrays were retained and successfully summarized by the standalone postprocessor.
- Final scope classification: current structure has no feasible candidate within the tested scope. No downstream stage was run.


## 2026-11-09 review metadata repair

- Created 90 v2 and 90 v3 source-index sidecars, each parent-hash-bound. V3 is current and also binds exact wavelengths plus local/array fiber identities.
- Checked row-wise core-index/source-direction association against preserved `source_lmn`; max component residual 2.84e-8. No optical surfaces traced.
- Clarified SAT convergence: same-pixel overlap remains at 4x24/8x64/10x96, and width changes are below 2%, but signed SAT gap changes by 0.1264 pixel, above the unchanged 0.1-pixel threshold. No full geometry-convergence claim.
- Original scientific NPZs and original run manifest remain unchanged.


## Review correction v3

- Preserved v2 and added 90 v3 sidecars. Central float64 wavelengths were reconstructed from frozen FSR intervals; direct wavelength scalars remain float64. The isolated center is explicitly mapped to array Fiber 3.
- Source-index rows were checked against native `source_lmn` with maximum component residual 2.84e-8; no optical surfaces were traced.
- Signed SAT gap change is 0.1263688 pixel, above 0.1 pixel. The overlap decision remains robust, width variation is below 2%, and full signed-gap convergence is not claimed.
- Original parent NPZs and original manifest remain unchanged.
