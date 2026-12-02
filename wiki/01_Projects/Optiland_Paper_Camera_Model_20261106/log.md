# Log — Optiland paper camera stage

## 2026-11-06
- Completed the Optiland camera stage using a native off-axis paraboloid and one fixed CCD after the echelle and CaF₂ prism.
- Completed and saved 9/17 wavelength-node full-band scans, 25/73/145 pupil refinement at the worst pair, square-pixel support expansion, finite-slit comparisons, and a refined area-weighted line profile.
- Refined the full-band detector map and worst-pair views; static check confirms both final HTML files embed Plotly and have no external script URLs.
- Fixed `finalize_camera_manifest.py` to use `html_static_check_final.json`, so the archive check corresponds to the final generated HTML assets rather than the earlier intermediate page. Generated the final manifest with 45 outputs and 6 frozen inputs.
- Final evidence: all 87 adjacent order pairs have positive pixel-expanded support gap at the full-band scan; worst pair 44/45 is 18.553 µm at 25 pupil points and 18.273 µm at 145 pupil points. Representative refined geometric+slit+pixel line width is 0.067087 nm, above the 0.04 nm threshold, and is not a diffraction-inclusive instrument FWHM.
- Verification boundary: L1 artifacts and hash inventory are saved; sampled geometric separation has L2 refinement evidence; L3 full-system resolution is not established.
