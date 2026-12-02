# V19 low-dimensional wavelength nuisance

## Scope

V19 reuses the unchanged V18 combined_in_spec StackRT dataset.  No generator or
high-order calibration-residual code is modified.

Modes:

- baseline: unchanged five-parameter fixed-angle V18 inversion.
- profile_nuisance: five structural parameters plus a quadratic wavelength
  coordinate profile, delta_lambda=a0+a1*x+a2*x^2, x=(lambda-400)/200.
- oracle_wavelength: diagnostic ceiling using only the saved true high-order
  reported-minus-true curve.  It is loaded after baseline/profile complete.
- marginalized_nuisance: distribution-agnostic interface only; skipped unless
  external nuisance_samples and optional weights are supplied.

The in_spec high-order peak bound is 0.018 nm.  Three bounded Bernstein control
coordinates are optimized internally and converted exactly to a0/a1/a2.  This
guarantees the complete quadratic curve remains within +/-0.018 nm without
adding a prior or penalty to the strict spectral objective.

Global differential evolution is vectorized/deferred on GPU.  Local residual
and B=17 center-difference Jacobian evaluations are on GPU; SciPy remains the
CPU orchestrator.  Structural bounds, boundary penalty, local candidate ranking,
materials, EQ-99X, QE, ILS and fixed-angle contract are inherited unchanged.
