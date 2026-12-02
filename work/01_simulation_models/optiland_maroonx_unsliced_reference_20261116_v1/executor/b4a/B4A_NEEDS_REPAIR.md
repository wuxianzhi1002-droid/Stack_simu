# B4a disposition: NEEDS_REPAIR

## Fixed geometry and sampled result

The nominal reference camera remained at `f=252.586606 mm`, with the frozen lens stations, detector stations, roll and translation. No optical geometry was changed and no new native trace was run during finalization. Parent review independently accepted all 39 saved main-branch v2 mapped ray sets and separately calculated reachability for all 173 selected q branches.

| Arm | Main conditions | Finite lens diameter used | Sampled max pupil Feret | Minimum sampled working F | F/2 gate | Fixed CCD | Sampled CCD span |
|---|---:|---:|---:|---:|---|---|---:|
| Blue | 19 | 251.118 mm | 130.610 mm | F/1.934 | **Fail** | 4096×8192, 15 µm | 34.823×98.931 mm |
| Red | 20 | 362.369 mm | 133.241 mm | F/1.896 | **Fail** | 4096×6144, 15 µm | 55.053×82.579 mm |

At the frozen focal length, F/2 permits pupil diameter `f/2 = 126.293 mm`; sampled maxima exceed it. The corresponding focal-length thresholds are 261.220 mm blue and 266.482 mm red. These are budget thresholds only; no new focal length was traced. The estimated lens diameters above are fixed-center sampled union sizes with 5% radial margin, not a physical lens prescription or a verified exact minimum.

The parent finite-camera screen reports each sampled CCD envelope fits its nominal active rectangle. The local order screen tested two adjacent pairs per arm (four arm-pairs total), not all adjacent pairs. Blue tested pairs have a positive conservative local-union gap down to 1.058 px. Red same-lambda m41 fiber 4/5 hull gaps at 591.892, 595.946 and 600 nm are 3.212, 6.032 and 7.114 px. These local results do not certify continuous spectrum separation.

The 173 q-branch pilot contains q offsets -5 through 0 for 33 already selected Echelle cases. No q other than -1 hit the nominal finite CCD in these sampled cases. q-branch values are not efficiency-weighted power and cannot establish global absence of stray orders. Adjacent Echelle orders m±1 outside a selected FSR have not been comprehensively traced; FSR boundaries are not physical filters.

## Status

**NEEDS_REPAIR.** The fixed nominal camera misses the sampled F/2 pupil gate. Although sampled CCD geometry fits, complete 53 blue and 30 red adjacent-order checks, out-of-FSR Echelle orders, continuous wavelength coverage, real camera prescription/PSF and physical throughput remain unverified. No 0.04 nm resolution claim is made.

Validation: L1 data-binding and independent coordinate audit; finite-sample geometry only. Not a continuous-band or physical camera qualification.
