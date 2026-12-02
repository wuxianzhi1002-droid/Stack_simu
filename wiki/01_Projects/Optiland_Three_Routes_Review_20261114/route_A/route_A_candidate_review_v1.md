# Route A review - reflective cross-disperser candidate

Task: `TASK_OPTILAND_THREE_ROUTES_20261114_01_A`  
Status: candidate-level geometry study delivered for independent parent review. This is not a qualified spectrograph design.

## Frozen input and model

Five simultaneous fibers; each uses the complete 200 um core, 400 um cladding diameter, NA 0.22 and uniform radiance. Band: 200-600 nm, echelle orders 44-131, 17 nodes per half-open FSR interval. Route A adds a reflective cross grating after the fixed CaF2 prism, then a relocated native camera OAP and CCD. Candidate q branches are separate native geometry calculations; branch weights are not simultaneous diffraction power.

Main candidate d=25 lines/mm has a 140 x 140 mm clear cross grating, 148 mm clear camera OAP and 139.968 x 139.968 mm detector. The design files are under `executor/models/`. Geometric input acceptance from full-NA source is 0.5343-0.5376 per fiber (53.43-53.76%), above the 40% entrance target. This does not include grating/prism coating losses or QE.

## Formal native scan and power bookkeeping

| Branch | Native conditions | SHA checks | Conditions with any CCD receipt | Full-NA band-average CCD fraction by fiber |
|---|---:|---:|---:|---|
| d25_q+0 | 1496 | 1496/1496 | 1496/1496 | F1 0.3859, F2 0.3758, F3 0.3854, F4 0.4263, F5 0.4734 |
| d25_q+1 | 1496 | 1496/1496 | 1496/1496 | F1 0.3946, F2 0.4093, F3 0.4349, F4 0.4643, F5 0.4843 |
| d25_q+2 | 1496 | 1496/1496 | 1496/1496 | F1 0.3957, F2 0.4177, F3 0.4468, F4 0.4720, F5 0.4861 |
| d50_q+1 | 1496 | 1496/1496 | 1496/1496 | F1 0.3510, F2 0.3562, F3 0.3632, F4 0.4083, F5 0.4613 |

The formal set contains 5,984 condition files and 45,957,120 ray-condition histories across d25 q=0,+1,+2 and d50 q=+1. All raw files and checkpoint-linked SHA checks passed. At d25, each of the five fibers had positive CCD weight at all 1,496 sampled wavelength/order conditions for each q branch. At d50 q=+1 the same sampled condition coverage holds. These are discrete-node receipt statements, not a continuous-band proof.

Per-fiber full-NA source weights are 0.5343-0.5376. The geometry ledger preserves that denominator and then applies finite cross-grating/camera/CCD clipping. No branch was renormalized after loss. For d25 q=+1, the average CCD fractions are F1 0.3946, F2 0.4093, F3 0.4349, F4 0.4643, F5 0.4843. These are geometry-only candidate branch fractions, not absolute optical throughput.

## A1-A7 disposition

| Gate | Status | Evidence and limit |
|---|---|---|
| A1 Adjacent/cross-order separation >=27 um | **FAIL** for d25 candidate | Independent audit finds order44/F2 at 591.181300 nm and order45/F1 at 575.313344 nm on the same CCD pixel [4911,2519], with ray-point separation 1.905 um. Separate q0/q1 and q2/q1 same-pixel witnesses are also present. d50 q=+1 has a same-pixel order44/45 witness with 8.532 um point separation. Selected d100 probes clear these witnesses only; they do not qualify the full candidate. |
| A2 Same-order five-fiber net clearance >=27 um | **NOT VERIFIED (fail gate)** | Native d25 q=+1 sampled positive-ray point clouds show no same-pixel condition pairs. Minimum nearest inter-fiber sample-point distance is 2.779 mm (F4/F5), far above 27 um, but sampled point clouds do not bound complete continuous ray envelopes, PSF tails or unsampled field. |
| A3 Continuous 200-600 nm receipt | **NOT VERIFIED (fail gate)** | 17 native nodes/order cover the 400 nm band by assigned half-open echelle intervals, and every sampled condition has some q-branch CCD receipt. Only q=0,+1,+2 were formally swept at d25; allowed q integers at the d25 grating span -6 through +394 for rays incident in the sampled population. Other cross orders are not fully traced or geometrically excluded. |
| A4 Resolution <=0.04 nm | **FAIL / not evaluated** | No wavefront, diffraction PSF or pixel-area integrated line-spread computation was performed. Geometric ray maps cannot certify the required resolution. |
| A5 Each physical optic <=150 mm | **NOT VERIFIED (fail gate)** | Candidate clear dimensions are 140 x 140 mm cross grating, 148 mm camera OAP clear diameter, and 139.968 mm square CCD. Entrance OAP is 25 mm; prism face clear size 50 x 40 mm. Clear aperture is not the physical blank, mount or housing dimension; those are unspecified. |
| A6 Efficiency with real optical data | **FAIL / unverified** | Native weights are geometric. No qualified grating groove/profile efficiency by q, polarization/AOI coating curves, CaF2 coating/transmission for the actual grade/path, or CCD QE was supplied. No default 100% is asserted. |
| A7 Manufacturing risk | **NOT VERIFIED (fail gate)** | 140 mm reflective cross grating and 148 mm off-axis camera optic require supplier/blank/coating/mount evidence; no manufacturing quotations or tolerance stack were included. |

### Aliasing facts and interpretation

The d25 q=+1 adjacent-order witness is a direct positive-weight geometric collision; it disproves A1 for this candidate at the sampled point. The reviewer audit also finds q0 m44 at 591.181300 nm overlapping q1 m87 at 299.162939 nm, and q2 m65 at 405.841196 nm overlapping q1 m44 at 594.120867 nm on sampled pixels. Geometric overlap does not determine contamination amplitude because actual q efficiencies are unknown.

The d25 sampled incident-ray grating equation admits integer cross orders from -6 to +394. Only q=0,+1,+2 have full-band formal scans. Pilot checks at d75 and d100 investigate a few selected witnesses; they are not full-band or all-q acceptance runs. Do not treat those pilots as a pass or as evidence that all possible designs fail.

## Candidate dimensions and limits

| Element | Candidate clear dimension | Physical size conclusion |
|---|---:|---|
| Entrance OAP | 25 mm diameter | Physical blank/mount not measured |
| Echelle | 50 x 40 mm clear | Physical body unknown |
| CaF2 prism faces | 50 x 40 mm clear each | Glass body/mount unknown |
| Reflective cross grating | 140 x 140 mm clear | Body/mount unknown; aperture is already near 150 mm limit |
| Camera OAP | 148 mm clear diameter | Body/mount unknown; little room remains under 150 mm physical cap |
| CCD | 139.968 x 139.968 mm active | Package/mount unknown |

The layout path and all element centers are stored in the candidate JSON and native raw intersection arrays. Physical housings, support frames and non-interference tolerances are not certified from optical clear apertures alone.

## Figures

- `executor/figures/routeA_d25_qplus1_sparse_CCD_five_fibers_v1.png`: full d25 q=+1 native sparse geometric deposition, shown in 0.1 mm view bins on common log scale; not a pixel image or PSF.
- `executor/figures/routeA_native_ray_paths_m65_400nm_interactive_v1.html`: interactive 3D actual native ray intersection paths for a selected subset at order65/400nm; not a full beam envelope or a CAD body rendering.

## Validation and handoff

Validation level: L1 code execution and output/hash audit, plus bounded L2 geometry cross-checks (selected exact alias pairs and density pilots). This does not reach L3 scientific qualification. No task acceptance is claimed. Parent review should treat the current d25 candidate as A1-failed and other gates as unverified/fail until the missing physics and complete order population are addressed.

Full input and output hashes, commands, environment and known CLI mistake are recorded in `executor/REPRODUCE.md` and `executor/results/routeA_manifest_v1.json`.
