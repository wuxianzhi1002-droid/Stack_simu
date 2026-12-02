# REPRODUCE_B3b v2 — environment version reconciliation

This addendum supersedes only the runtime version statement in `REPRODUCE_B3b.md`; v1 and its manifest remain preserved.

The 169 saved B3b native case and q-diagnostic summary JSONs all record `optiland_version: 0.6.2`. This is the version reported by the actual B3b execution records and the independent parent review. A fresh query of the currently configured project interpreter reports Python 3.12.4, Optiland package metadata 0.6.1, NumPy 1.26.4 and SciPy 1.13.1. Therefore the present interpreter metadata and saved run summaries disagree about the Optiland version. This difference is documented as an environment provenance discrepancy; the old B3b outputs were not rerun or altered.

The original commands, frozen inputs, source-weight rules, branch semantics, output paths and validation limits remain as written in v1.

Evidence: `review/B3B_INDEPENDENT_REVIEW_v1.md`; 169 native B3b summary JSONs; current interpreter package metadata.

SHA-256 of original v1: `6c68b5f0ff451ad9e931c6ae50aa87f66abb985f4862a2d0ce29e152d29197bd`.
