# Camera-stage independent review criteria

Task TASK_OPTILAND_PAPER_CAMERA_20261106_01. User authorization is the source human annotation requesting camera parameter design, target simulation and source review.

- Bind the actual new model/code/config/input hashes, source thread and current target turn. Old Step1 and prism completion do not qualify the camera stage.
- Verify actual parent conic radius/k/vertex/axes, offset aperture center/radius, mirror patch center, fixed focal-plane center/normal and detector active bounds in the common design frame. Parent f and offset-center slant f must not be confused.
- Standalone collimated parent-axis rays must focus at the known conic focus. Full-chain native camera intersections must satisfy z+(x²+y²)/(4f_parent)=0 in parent coordinates; physical reflection and positive segment distances are independently reconstructed.
- Check the active sensor as a physical patch against incoming prism→mirror segments and returning mirror→sensor segments against earlier prism faces. Sequential ordering alone is not clearance proof. Detector package/side walls outside modeled patches are unverified.
- Compare all88 assigned orders and87 adjacent equal-product pairs. Actual detector hits/pixels must be from native imaging, not f*tan substituted endpoints.
- Include finite primary20x30um and baseline30x50um source fields with−15deg rotation and ideal fcol300 boundary. Verify um→mm and field angle conversion; the ideal collimator boundary is not a prescribed real collimator.
- Main/cross directions and signs are physical: verify monochromatic centroid derivative and global detector basis, not axis names. Source25-point pupil patterns cannot be treated as uniformly weighted PSF/FWHM samples without appropriate area weights.
- On a curved imaging surface, full pupil extrema are not an affine map. Use dense rim/interior and convergence checks; no exact planar-affine spot-envelope claims.
- For complete spectra, evaluate swept finite-spot supports on truly common detector columns. Centroid-X interpolation alone misses X-width contributions. Conservative rectangle/convex-hull sweep can certify positive gap; a negative conservative bound alone is inconclusive about actual overlap.
- Pixel integration must use the actual13.5um pitch, fixed2048² active area, explicit bin centers/edges and normalization. Record subpixel phase sensitivity where relevant. Crosstalk requires an explicit aperture/decision boundary and denominator.
- Geometric finite-slit+pixel LSF is distinct from a diffractive PSF. RMS, full ray extent and FWHM are not interchangeable. The original0.04nm system requirement is not passed merely by point-source image separation.
- Review final source/arrays/tables/plots/reproduce instructions and final manifest after the target stops. Keep failed candidates and coordinate/unit corrections auditable; do not overwrite upstream source data.
