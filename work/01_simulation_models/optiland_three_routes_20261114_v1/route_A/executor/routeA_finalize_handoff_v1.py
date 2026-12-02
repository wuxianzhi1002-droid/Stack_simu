from pathlib import Path
import json, hashlib, csv, sys, platform, datetime
HERE=Path(__file__).resolve().parent; EX=HERE; ROOT=HERE.parents[4]
TASK=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1'; WIKI=ROOT/'wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_A'; WIKI.mkdir(parents=True,exist_ok=True)
RES=EX/'results'; RESULTS=json.loads((RES/'routeA_native_postprocess_v2.json').read_text(encoding='utf-8'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def w(path,text): path.write_text(text,encoding='utf-8')
branches=RESULTS['branch_counts']; spacing=RESULTS['same_order_cross_fiber_spacing']; minpair=min(spacing,key=lambda x:x['min_same_order_positive_point_distance_mm'])
rows=list(csv.DictReader((RES/'routeA_band_power_ledger_v2.csv').open(encoding='utf-8')))
ledger={}
for r in rows:
 if r['stage']=='at_CCD': ledger.setdefault((r['density_lines_mm'],r['cross_order']),[]).append((int(r['fiber']),float(r['band_average_fraction_of_full_NA_source'])))
ledgerlines=[]
for (d,q),vals in sorted(ledger.items()): ledgerlines.append(f"| {d} | {q} | "+" / ".join(f"F{f}: {v:.4f}" for f,v in vals)+" |")
report='''# Route A review - reflective cross-disperser candidate

Task: `TASK_OPTILAND_THREE_ROUTES_20261114_01_A`  
Status: candidate-level geometry study delivered for independent parent review. This is not a qualified spectrograph design.

## Frozen input and model

Five simultaneous fibers; each uses the complete 200 um core, 400 um cladding diameter, NA 0.22 and uniform radiance. Band: 200-600 nm, echelle orders 44-131, 17 nodes per half-open FSR interval. Route A adds a reflective cross grating after the fixed CaF2 prism, then a relocated native camera OAP and CCD. Candidate q branches are separate native geometry calculations; branch weights are not simultaneous diffraction power.

Main candidate d=25 lines/mm has a 140 x 140 mm clear cross grating, 148 mm clear camera OAP and 139.968 x 139.968 mm detector. The design files are under `executor/models/`. Geometric input acceptance from full-NA source is 0.5343-0.5376 per fiber (53.43-53.76%), above the 40% entrance target. This does not include grating/prism coating losses or QE.

## Formal native scan and power bookkeeping

| Branch | Native conditions | SHA checks | Conditions with any CCD receipt | Full-NA band-average CCD fraction by fiber |
|---|---:|---:|---:|---|
'''+"\n".join(f"| {tag} | {d['raw_count']} | {d['hash_checks_passed']}/{d['raw_count']} | {RESULTS['node_counts'][tag]['conditions_with_any_fiber_CCD_receipt']}/{RESULTS['node_counts'][tag]['conditions_total']} | {', '.join(f'F{f} {v:.4f}' for f,v in ledger[(tag.split('_')[0][1:],str(int(tag.split('_q')[1])))])} |" for tag,d in branches.items())+'''\n\nThe formal set contains 5,984 condition files and 45,957,120 ray-condition histories across d25 q=0,+1,+2 and d50 q=+1. All raw files and checkpoint-linked SHA checks passed. At d25, each of the five fibers had positive CCD weight at all 1,496 sampled wavelength/order conditions for each q branch. At d50 q=+1 the same sampled condition coverage holds. These are discrete-node receipt statements, not a continuous-band proof.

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
'''
w(WIKI/'route_A_candidate_review_v1.md',report)
repro='''# Route A reproduction notes

## Scope

Reproduce post-processing and figures from preserved native raw/checkpoint outputs for `TASK_OPTILAND_THREE_ROUTES_20261114_01_A`. No trace is needed to regenerate the report metrics or plots. Formal outputs are retained under this executor.

## Environment

- Windows PowerShell; Python 3.12.4 (Anaconda)
- numpy 1.26.4; scipy 1.13.1; threadpoolctl used by native scripts; matplotlib 3.8.4; plotly 5.22.0
- Existing Optiland dependency was used for v6 native formal traces; the current standalone Python environment does not import Optiland. No dependency was installed in this continuation.
- CPU only; route trace scripts were designed for one BLAS thread. No remote machine used.

## Rebuild from existing raw files

From repository root:

```powershell
python work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/routeA_postprocess_native_v2.py
python work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/routeA_create_figures_v1.py
```

The postprocessor SHA-checks every raw file against its summary and checkpoint before writing `routeA_native_postprocess_v2.json`, the per-fiber band power ledger CSV, and same-order sampled point-spacing CSV. The figure script reads the existing d25 q=+1 full summary/raws and creates the sparse CCD PNG and interactive ray-path HTML.

## Original native formal commands

The original `route_A_native_v6.py` CLI accepts `--full-density` and `--full-q`; the formal branches were d25 q=0,+1,+2 and d50 q=+1. Each branch has 88 orders x17 FSR nodes and 7,680 histories per condition. The original CPU runs and logs are retained in `logs/` and raw/checkpoints are retained. A rerun is unnecessary for this handoff.

One earlier invocation mistakenly combined `--pilot` with `--full-density 50`; the v6 CLI independently runs both requested pilot anchors and the formal branch when `--full-density` is set. Thus d50 q=+1 was fully traced, but d50 q=0/+2 were not. This branch is explicitly a sensitivity case, not a complete d50 system.

## Inputs and key hashes

- Candidate model: `models/routeA_candidate_d25_v6.json` (SHA-256: `'''+sha(EX/'models'/'routeA_candidate_d25_v6.json')+'''`)
- Native postprocess script: `routeA_postprocess_native_v2.py` (SHA-256: `'''+sha(EX/'routeA_postprocess_native_v2.py')+'''`)
- Figure script: `routeA_create_figures_v1.py` (SHA-256: `'''+sha(EX/'routeA_create_figures_v1.py')+'''`)
- Full raw/checkpoint SHA results: `results/routeA_native_postprocess_v2.json` and manifest.

## Validation state

The report is geometry-only for efficiency and resolution. The 17-node/order grid is not a continuous spectral convergence proof. No PSF, pixel-area line-spread, real coating/grating efficiency or detector QE qualification was performed. A1 has positive same-pixel counterexamples. Preserve all failure and pilot outputs; do not use geometry weights as measured spectral power.
'''
w(EX/'REPRODUCE.md',repro)
state='''# TASK_STATE - Route A

Task ID: TASK_OPTILAND_THREE_ROUTES_20261114_01_A  
Updated: 2026-11-16 Asia/Shanghai  
Status: executor handoff complete; waiting for parent independent review. No active route_A computation expected.

## Scope and write boundary

Wrote only `work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/` and matching `wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_A/`. Shared dispatch, mother executor, review and sibling route directories were read-only. No remote execution, installs or design optimization.

## Completed

- Verified 1,496 raw/checkpoint pairs each for d25 q=0,+1,+2 and d50 q=+1; all hash checks passed (5,984 conditions; 45,957,120 ray-condition histories).
- Reused existing full scans; no unchanged formal scan was rerun.
- Postprocessed full-NA-denominator per-fiber stage weights, CCD condition receipt, same-order sample spacing and incident cross-order bounds; outputs under `executor/results/`.
- Added exact selected d25/d50 adjacent-order comparisons and d75/d100 pilots retained as sensitivity probes; pilots do not certify full-band behavior.
- Created sparse full-band CCD geometry PNG and interactive 3D native intersection ray HTML from existing raw files.
- Wrote A1-A7 report and reproduction notes; created SHA manifest.

## Main results

- d25 q=+1 has positive-weight same-pixel overlap: order44 F2, 591.181300 nm vs order45 F1, 575.313344 nm; point separation 1.905 um. Cross branches q0/q1 and q2/q1 have additional same-pixel witnesses. A1 fails for this candidate.
- d50 q=+1 has an adjacent-order same-pixel witness with 8.532 um separation; remains sensitivity only, not a complete d50 design.
- d25 q=+1 minimum sampled same-order inter-fiber positive-ray distance is 2.779 mm, with zero sampled same-pixel condition pairs. This does not bound continuous full envelopes; A2 is unverified.
- Every sampled order/wavelength condition in formal branches has positive receipt from some fiber; each fiber is positive at all sampled conditions. Discrete nodes do not prove continuous A3. d25 incident rays allow q integers -6 through +394; only q=0,+1,+2 formally swept.
- Full-NA entrance acceptance is 53.43-53.76% per fiber. Native geometry-only CCD band-average fractions for d25 q=+1 are F1 39.46%, F2 40.93%, F3 43.49%, F4 46.43%, F5 48.43% of full-NA source. These are not absolute optical efficiencies.
- A4 lacks diffraction/PSF/pixel-area line-spread validation. A5 physical blank/housing sizes are unknown despite nominal clear dimensions <=150 mm. A6 real efficiency inputs missing. A7 supplier/tolerance validation missing.

## Key paths

- Report: `wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_A/route_A_candidate_review_v1.md`
- Reproduction: `executor/REPRODUCE.md`
- Raw audit: `executor/results/routeA_native_postprocess_v2.json`
- Power and spacing CSV: `executor/results/routeA_band_power_ledger_v2.csv`, `executor/results/routeA_same_order_fiber_spacing_v2.csv`
- Figure code/output: `executor/routeA_create_figures_v1.py`, `executor/figures/`
- Manifest: `executor/results/routeA_manifest_v1.json`

## Validation

L1: postprocessing and figure script executed; 5,984 raw/checkpoint SHA checks pass; new file manifest self-check recorded. Bounded L2: selected alias pair, full sampled same-order distance scan, and pilot density comparisons. L3 is not established. No PASS is claimed for the full route.

## Parent review required

Review branch accounting and evidence, then decide whether a revised candidate should be dispatched. Do not automatically continue optimization or launch further formal scans from this completed route handoff.
'''
w(HERE/'TASK_STATE.md',state)
# Wiki provenance and append-only log
sources='''# Route A sources

- `work/01_simulation_models/optiland_three_routes_20261114_v1/dispatch/COMMON_CONTRACT_v1.md` and `dispatch/ROUTE_A_v1.md`: frozen gates and Route A scope.
- `work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/results/routeA_native_postprocess_v2.json`: actual raw/checkpoint SHA audit, full-NA power ledger source, sampled CCD receipt, A2 point-spacing and possible q interval.
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_adjacent_order_alias_audit_v2.json`: independent adjacent-order same-pixel witness for d25 q=+1.
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_cross_branch_alias_audit_v1.json`: independent q0/q1 and q2/q1 positive geometric overlap witnesses.
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_d50_adjacent_order_alias_audit_v1.json`: d50 q=+1 adjacent-order witness.
- Native model/code/raws/checkpoints/logs and reproduced artifacts: `work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/`.
- Vendor context for any future efficiency estimate: Corning CaF2 Code 9575 datasheet, https://www.corning.com/media/worldwide/csm/documents/DE05B274-7588-4CB0-83AB-99CE391DDE31.pdf ; Plymouth Grating Laboratory diffraction-efficiency note, https://www.plymouthgrating.com/guidance/technical-notes/fundamentals/diffraction-efficiency/ . These sources do not specify the actual candidate coating, CaF2 grade/path, groove profile or detector QE, so no absolute throughput is inferred.
'''
w(WIKI/'sources.md',sources)
log='''# Route A log

## 2026-11-16

Resumed from existing raw/checkpoints; no unchanged formal native scan repeated. SHA-verified d25 q=0,+1,+2 and d50 q=+1 (1,496 conditions per branch; 5,984 total). Completed d25 q=+1 full-band stage-power postprocessing and same-order sampled point-spacing; retained cross-order propagation bound. Confirmed A1 failure from independent same-pixel adjacent-order and cross-q witnesses. d50 q=+1 is sensitivity only and has its own alias witness. d75/d100 tests are selected pilots, not qualification. Created a sparse five-fiber native CCD geometry map and interactive representative native ray path. Wrote A1-A7 report, reproduction steps, state and manifest. Resolution, continuous full-band coverage, real efficiencies and mechanical body dimensions remain unverified. See `route_A_candidate_review_v1.md`.
'''
w(WIKI/'log.md',log)
# Manifest: every deliverable plus all formal raw hashes already verified by v2 postprocessor.
artifact_rel=['TASK_STATE.md','REPRODUCE.md','routeA_finalize_handoff_v1.py','routeA_postprocess_native_v2.py','routeA_create_figures_v1.py','route_A_native_v9_pilot_only.py','results/routeA_native_postprocess_v2.json','results/routeA_band_power_ledger_v2.csv','results/routeA_same_order_fiber_spacing_v2.csv','results/routeA_density_alias_probe_v1.json','results/routeA_crossbranch_d100_probes_v1.json','figures/routeA_d25_qplus1_sparse_CCD_five_fibers_v1.png','figures/routeA_native_ray_paths_m65_400nm_interactive_v1.html','models/routeA_candidate_d25_v6.json','models/routeA_candidate_d100_v9.json','logs/routeA_postprocess_native_v2.log','logs/routeA_pilot_d100_v9.log','logs/routeA_pilot_d75_v9.log']
artifacts=[]
for rel in artifact_rel:
 p=EX/rel
 if p.exists(): artifacts.append({'path':rel,'bytes':p.stat().st_size,'sha256':sha(p)})
raw_hashes=[]
for tag in branches:
 summary=json.loads((RES/f'routeA_full_summary_v6_{tag.replace("_","_")}_v6.json').read_text(encoding='utf-8'))
 for r in summary: raw_hashes.append({'branch':tag,'path':'raw/'+r['raw_file'],'sha256_verified_from_raw_and_checkpoint':r['sha256']})
manifest={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01_A','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'route_A executor deliverables; formal raw SHA values reflect actual recomputation and checkpoint comparison performed in routeA_postprocess_native_v2.py','artifact_files':artifacts,'formal_raw_file_count':len(raw_hashes),'formal_raw_hashes':raw_hashes,'raw_hash_verification_summary':RESULTS['branch_counts'],'wiki_deliverable':'wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_A/route_A_candidate_review_v1.md','limitations':['This manifest is not a whole-directory inventory.','Only existing d25 q0/q1/q2 and d50 q1 formal raw populations are listed.','Geometry-only; no PSF, absolute efficiency or mechanical qualification.']}
manifest_path=RES/'routeA_manifest_v1.json'; manifest_path.write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
# Self-check paths and hashes (manifest excludes itself to avoid recursive digest).
check=[]
for x in artifacts:
 p=EX/x['path']; check.append({'path':x['path'],'pass':p.exists() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256']})
if not all(x['pass'] for x in check): raise SystemExit('manifest self-check failed')
print(json.dumps({'artifact_count':len(artifacts),'formal_raw_hashes':len(raw_hashes),'self_check_passed':len(check),'manifest':str(manifest_path),'wiki':str(WIKI/'route_A_candidate_review_v1.md')},indent=2))
