# v57 full-band candidate-order union audit v1

Command:

    python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/aggregate_v57_fullband_candidate_union_v1.py
    python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/aggregate_v57_fullband_candidate_union_v1.py

The script snapshots the current candidate-order JSONL and reports complete order rows and complete fiber-wavelength pairs. It is safe to rerun as a read-only aggregation; it overwrites only its own aggregate result directory. Its first run was a PARTIAL_SNAPSHOT during the ongoing full-band job: 2031/2239 rows and 885/1005 fiber-wavelength pairs. Its global minimum margin summarized rejected alternative branches and was not a union margin; do not use that field. The complete and margin-scope-correct v2 aggregation supersedes it.

Scope and limits: finite 37 core nodes, 16 interior NA directions, candidate schedule geometry union only. No physical order assignment/efficiencies, no continuous NA boundary, no diffraction, and no mechanical solids.
