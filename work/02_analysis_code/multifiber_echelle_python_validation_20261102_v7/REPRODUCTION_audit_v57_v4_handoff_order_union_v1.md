# Reproduction: v57 same-ray adjacent-order mask union audit

Purpose: post-process only completed JSONL rows from the v4 geometric refinement. For each identical fiber, wavelength, source node, and direction index, OR acceptance masks across schedule handoff order and its ±1 neighbors. Report assigned-order counts separately from finite sampled geometric union; no ray tracing occurs.

Inputs: v4 `selection_manifest.json` and stable complete-row prefix of `groups.jsonl` in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/`. The script reads the byte prefix ending on a newline twice and refuses if it changes. Output JSON records source byte-prefix SHA, manifest SHA, rows, missing orders, integer accepted counts, and geometric union fractions. Child-interior disk area weights are recomputed from the v3 nested radii and equal 64 azimuth quadrature; rho=1 and holdout layers are raw direction counts and are not area weights.

Run from repository root with Python standard library:

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_v4_handoff_order_union_v1.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_v4_handoff_order_union_v1.py --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_order_union_audit_<unique-id>.json
```

The first hash-bound post-process used source prefix SHA256 `FD782E5EDB3F607A59016690D40A9F102F5E205BED24F2B1862B03F34BC5B9D8` (3 groups: imported f1@215.5/m101, computed f1@215.5/m102 and f2@373/m60); output SHA256 `DEADA00A58FBA0E4AFBA91A9D3CAF96EDCD61B3D63E7E42B2D3872D0D49E96CD`. At that checkpoint, f1 target orders 101–103 were only 101/102 available; finite union was 27065/54464 child-interior directions (49.69%), with m101=0 and m102=49.69%. For f2@373, target orders 60–62 but only m60 was available; m60 alone was 100%, while assigned m61 and the full handoff union were still missing. These are geometry-only finite samples; they do not establish actual order efficiency or signal combination.

## Additional completed prefix
A later immutable read at five complete group rows used source prefix SHA256 `20D435ED0940FBE79917E9F90D2D96A01DBC179B772EE54581C63787CB813E82`; output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_order_union_audit_20261103T153500.json`, SHA256 `973B0CF8B313EDC22637724C625ED2EAD70A0A847DCAFD43A0CA85FC5968EE01`. At f1@215.5 the assigned m102 child layer accepted 27065/54464 directions (49.6934%), m101 accepted 0 and m103 accepted all 54464; the m101–103 union was 54464/54464. This remains only sampled geometric union and cannot imply availability/efficiency of m103 or optical signal recovery.

## f2 handoff checkpoint
At the six-row stable prefix SHA256 `F3F0A2276C2B037C38D160B51FD20A5E4A9164A33E8EAA83FB5B3EC4FBE7FA56`, output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_order_union_audit_20261103T154000.json` SHA256 `EC8CE5BDFF1F8DFA872114D516BABA6350D576D9A684A7BBAD9DA17122F9B7CB`. f2@373 assigned m61 child accepted 26813/54464 (49.2307%); m60 accepted 100%, and sampled m60/m61 mask union was 100%. m62 had not yet completed; no physical order weighting is modeled.

