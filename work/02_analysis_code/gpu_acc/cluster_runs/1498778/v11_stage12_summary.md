# V11 Stage 1-2 optimizer experiment

- Overall: **PASS**
- Stage 1 clean ranking gate: **True**
- Stage 1 changed rank: 193/401
- Clean formal/reselected cost: 8.734232e-04 / 6.454752e-06
- Stage 2 q processed: 401
- Selected SciPy terminated/budget exhausted: 401/0
- CPU/GPU closure all pass: True
- Runtime: 520.891 s
- Formal V10 unchanged: True

Stage 1 separates numerical candidate validity from SciPy termination. Stage 2 changes only optimizer Angle coordinates to nonnegative q=theta^2; the frozen V10 strict response and data remain unchanged.
