# Mother synthesis task state

## 2026-11-16 checkpoint

- Route A final executor handoff received and independently reviewed; see `route_A_independent_review_v1.md`.
- A1 fails for d25 and d50 sampled candidates with positive same-pixel witnesses. A2/A3/A4/A5/A6/A7 remain unverified as detailed in the route record.
- Await final Route B and Route C deliveries. Do not issue three-route recommendation until both are independently reviewed.
- No route simulation run or frozen file modified in this checkpoint.

## 2026-11-16 checkpoint — Route B

- Route B final executor handoff independently read; all 18 manifest entries match SHA-256/bytes. See `route_B_independent_review_v1.md`.
- Reused native trace has 1,628 conditions / 12,503,040 histories; corrected global audit/readback yields zero weighted CCD outputs across UV/MID/RED for this fixed layout.
- Three fixed fold-axis pilots retain RED return-path fold re-hit; no alternate full scan. Do not generalize to all dichroic designs.
- Route C final delivery remains outstanding; no three-route recommendation yet.
- No trace rerun; no route or baseline files modified.

## 2026-11-16 checkpoint — Route B supplement

- Versioned coating/power/nominal-seam/detector-area supplement independently integrity checked; 12 listed input/output/protected entries match. Original final report/manifest remain unchanged. See `route_B_supplement_review_v1.md`.
- Manufacturer values align with existing dispatch notes; fresh PDF open timed out, so this review records source values as carried from the project's saved original-catalog excerpt, not independently re-downloaded.
- No optical trace or throughput model was run. Route B fixed-geometry zero-CCD-output failure remains unchanged; Route C is pending.

## 2026-11-16 checkpoint — Route A supplement

- Supplement v1 read-only review complete; six artifact hashes/bytes and 1,496 linked raw SHA checks all match. No trace rerun and no original A report/manifest modified. See `route_A_supplement_review_v1.md`.
- 7,480 conditional geometric width rows reproduce summary (median 0.328944 nm, max 0.688238 nm; R90 proxy min 846.649); not FWHM/instrument R and A4 remains unverified. Candidate active CCD area 16.737x baseline; package under 150 mm unverified.
- A1 same-pixel failure remains. Await Route C before final cross-route synthesis.

## 2026-11-16 checkpoint — AB supplements and A erratum

- Coordination independent audit for A/B supplements read; A raw-derived sample width recalculations agree exactly, all listed supplement files/areas match. See `AB_supplements_and_A_erratum_review_v1.md`.
- A added a versioned formula erratum explicitly accounting entrance OAP coating and CaF2 volume absorption while avoiding geometric factor double-counting. Original A report/supplement/manifests and frozen mother executor remain untouched.
- Route C thin-fold obstruction witness remains unresolved; do not infer physical pass from the original CCD histories. Await corrected C completion before final route comparison.

## 2026-11-16 checkpoint — Route A return-grating interaction (await local evidence)

- Coordination reports a potential unmodeled second hit on the 140 mm reflective cross grating along camera-to-CCD paths; five sampled native conditions reportedly affected, including m44/wl00 and m65/wl08. The detailed JSON is not yet present in this checkout at the time of this note.
- Treat existing A CCD receipt, geometric width, and area/throughput interpretation as counterfactual with respect to this return interaction until locally checked. A1 finite geometric witness remains a candidate failure, but no real sequential/two-interaction throughput can be inferred.
- Wait for the A interaction-mask supplement and C corrected entity-mask handoff before final synthesis.
- No new trace or executor changes in this checkpoint.

## 2026-11-16 checkpoint — full Route A return-grating audit

- Full 5,984-condition review JSON is now present and locally read. Every d25 q0/q1/q2 and d50 q1 branch has return-grating interaction in the single-pass camera-to-CCD path (1496/1496 conditions each). See the branch counts and limits in `route_A_independent_review_v1.md`.
- This rejects the original single-pass physical interpretation. It is not an absorption or all-nonsequential-output-zero statement; the second diffraction/reflection is unmodeled. Existing A detector/width/collection numbers must be treated as counterfactual, with residual masks only upper bounds pending other body checks.
- Reference same-half-space shift budget 413.611 mm (CCD center) / 647.386 mm (entire active CCD) applies only to rigid shift along the current outgoing axis; free spacing is adjustable and it is not a universal minimum or a 150 mm entity-limit lower bound.
- A five-condition erratum package is bounded corroboration; full-population counts are from the coordinator review JSON. C physical masking correction remains pending; no final three-route synthesis yet.

## 2026-11-16 checkpoint — Route C final handoff reviewed

- 4,785-file Route C manifest independently rehashed (0 mismatches). See `route_C_independent_review_v1.md`.
- Reused 1,496 native conditions / 11,489,280 histories; post-trace physical 150x150x8 mm fold overlay preempts all 11,026,692 original CCD-positive histories. Intended direct CCD output is zero; parasitic reflected paths are unmodeled.
- A1-A7 all fail or remain unverified for this candidate. Counterfactual spot-spacing diagnostics are not accepted output, all 7,480 groups are source-incomplete, and physical packaging/product efficiency/PSF are absent.
- A/B and C individually reviewed; prepare bounded three-route synthesis only, with no universal architecture-impossibility claims. No new route simulation run.

## 2026-11-16 final mother synthesis checkpoint

- A, B, C final handoffs and requested supplements independently reviewed; C manifest 4,785/4,785 SHA+bytes passes, B 18-entry manifest passes, A supplement raws/artifacts passes. See `THREE_ROUTE_SYNTHESIS_v1.md` and per-route audit notes.
- All three tested candidates fail or remain unqualified: A single-pass overlap plus return-grating interaction omitted, B corrected global blockers yield zero CCD across channels, C fold mirror preempts all original CCD-positive histories. No route PASS.
- No new optical trace was run in mother review; no frozen baseline/route package modified. L1 plus bounded L2 checks only, not L3.
- Scope ends at finite tested candidates; no claim that all architecture variants were searched. New geometry work requires a new explicit task and corrected global physical interaction modeling.
- Current synthesis deliverable: `THREE_ROUTE_SYNTHESIS_v1.md`.

## 2026-11-16 最终横向审查 v2 修订

保留v1。新增THREE_ROUTE_SYNTHESIS_v2.md与wiki THREE_ROUTE_SYNTHESIS_20261116_v2.md，sources/log已同步。修正仿真候选标签、C边缘净空及缺口、C最终4788项manifest SHA d59afdf6584b912f3751feb1b22029b91797b68645dcecae58cfcbdfc4bfe067；4785项仅为中间审查。增加A高/B很高/C高的复杂度成本定性（无报价、面积倍率非成本倍率）和受限近Littrow规划数值；3.38为等效狭缝宽度压缩。删除不必要授权措辞。无新计算/追迹，原始路线包与mother/executor未改。

补充：v2列明A/B/C复杂度与成本风险定性（无报价），并更正C的100→200mm间距、新增150mm折镜及CCD面积变化。
