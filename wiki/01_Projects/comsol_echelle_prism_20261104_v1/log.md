# Log

- 2026-11-04: Derived separate conventional grating and N-BK7 wedge-prism model from the official COMSOL 6.3 case. Initial construction trials are retained.
- 2026-11-04: Solved v5, diagnosed broad spots and partial reception, then solved v6 with a 1.5 mm input beam. All rays of 15 sampled wavelength groups froze at the detector. Separately solved n=1 prism control and retained position/count evidence. See task REPRODUCE.md for limitations.
- 2026-11-05: Built step1 beam/echelle/prism-only model. Corrected misleading inherited geometry labels and corrected V1/V2 incident-ray overlap with prism. V3 control shows identical positions through nominal path 80 mm and a difference from 85 mm; separately reopened Chinese-label MPH.
- 2026-11-05: Compared ray direction before and after prism for three center rays and against n=1 control; global y is unchanged while x/z change. See step1 `analyze_prism_directions_stdout.log`; adjacent order separation remains untested.
- 2026-11-05: Solved orders 67–69 with three sampled wavelengths per order. A common virtual-plane analysis shows approximately 1.65/1.67 micrometer chief-ray separation and roughly 1.87 mm beam extent. Saved n=1 control and native three-order result.
