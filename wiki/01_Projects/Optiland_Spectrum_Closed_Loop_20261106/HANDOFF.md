# Closed-loop spectrum simulation handoff

Task TASK_OPTILAND_SPECTRUM_CLOSED_LOOP_20261106_01. Verified current human source turn01a1b053-51e2-7843-9ecb-8adb99eef530,userMessage01a1b053-521d-7d72-bf57-059737153579 (read_thread verified live). Human user in source thread01a1a780-3304-7523-92d7-697e2a9909bb explicitly authorized: “可以，请你设计方案，发送prompt让optiland thread执行输出仿真结果，你再进行审查”, accepting “已知输入光谱 → 合成CCD图 → 二维校正提取 → 恢复光谱的闭环验证”. This is a new phase after the completed camera stage. Do not return to historic Step1 or silently redesign the optics.

## Binding and scope

Target local/01a1a760-57c7-7fd3-9af7-a5c64904f62b was read live and idle before dispatch. Target sole implementation writer: work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/. Target wiki: wiki/01_Projects/Optiland_Spectrum_Closed_Loop_Model_20261106/. Root sole review writer: this wiki directory. Use Python for edits, no apply_patch, no deletions or upstream edits. This user request authorizes new code/data and bounded local simulation in that new project; no remote/GPU jobs or hardware-optics optimization.

Frozen camera: work/01_simulation_models/optiland_paper_camera_20261106_v1/. Verified SHA256:
- manifest.json b4f9262d0e29747eb63318edea48f25292dd9492ffaff418e176ef817427e9e7
- build_camera_model.py 702b8afd2d361552d941c2b2fa225ab0afe7c29b49603ae0a0c6191b27e2e4eb
- optical_geometry.json 7cb34d35e72a6f6a8e6a85719851b80403bfe5e0bf30049ae4754455533e983b
- raw_native_face_traces_v2.npz c3f931aa3ddb6718e578dea93e11ec270f574e1b66d93539c2f0cb0df92368fb
- line_profile_dense_44_588nm.npz aedfcc86f0cab945d225f5cfd5115b4147f3332daf5c6fd9d1ac43a30cf0284a
Retain upstream material/source/grating extension hash gates already in camera code. Environment: work/06_environment/open_optics_validation_20261001/Scripts/python.exe. Actual installed Optiland distribution0.6.2/module0.6.1, verify live.

Preserve camera geometry,20x30um slit(-15deg exactly once),ideal fcol300mm,25mm circular pupil,CaF2 prism and2048-square13.5um sensor. This phase produces a synthetic radiometric/readout closure, not a physical detector measurement, wave PSF, efficiency measurement, or0.04nm acceptance.

## Explicit physical simplifications

Use the frozen order allocation44..131 over200..600nm. For the primary closure, assign each input wavelength exactly once to the declared FSR interval (half-open except final600nm edge). This is an idealized order selector, not real echelle order-efficiency/leakage physics. State this in plots/reports. Integrated diffraction efficiency over all allocated paths never exceeds declared optical throughput. Do not duplicate input power into every order, and do not relabel this as physical inter-order crosstalk qualification.

Define input power at the ideal input slit boundary. Synthetic optical throughput eta(lambda)=0.25*(1+0.20*cos(2*pi*(lambda_nm-200)/400));detector QE=0.80. These are invented smooth numerical-test parameters, not CaF2/grating/CCD measured data. Use photon energy h*c/lambda_m with exact SI constants and an explicit nm-to-m conversion. Exposure0.1s,gain2electron/ADU,bias100ADU,dark0.02electron/pixel/s,read noise3electron rms. Primary acceptance uses noiseless expectation; optional noisy frame is Poisson plus Gaussian read noise, RNG seed20261106, no simulated ADC saturation or quantization. Record detector reference plane and that W/nm is input-equivalent under assumed/independently calibrated response.

## Truth spectra and separate calibration

1. Smooth continuum spectral density in W/nm:
S_cont(lambda)=1e-12*(1+0.25*sin(2*pi*(lambda_nm-200)/160)+0.15*(lambda_nm-400)/200).
2. Add artificial Gaussian lines, intrinsic FWHM0.006nm. Isolated centers nm:
[205.123,222.456,253.652,279.731,313.157,334.149,365.017,404.657,435.833,486.137,546.079,577.013,588.389,599.271].
Line j integrated power P_j=(2+j%4)*1e-12W. The Gaussian must normalize its integral to P_j, not its peak. These are synthetic line positions, not a claimed atomic-line database.
3. Add equal-power doublets588.60/588.64nm and589.10/589.20nm (each component3e-12W) to report0.04/0.10nm separation behavior without forcing a resolution pass.
4. Add one boundary probe centered exactly on each frozen FSR join at44/45,80/81,130/131 (power3e-12W,FWHM0.006nm), to check no missing/double-counted power at routing/stitch boundaries. Boundary windows may be reported separately.
5. Flat calibration: independent constant known S_flat=1e-12W/nm, same detector settings (or separately recorded longer exposure). Obtain per-order response from the extracted flat and its known spectral density. The extractor must not simply access the analytic eta_truth function and call that an estimated calibration. Raw pixel QE/eta truth may be used only in forward generation and validation.
6. Wavelength/order calibration: a distinct model-based monochromatic calibration dataset with known wavelengths and source-height samples. Use9 even-index nodes from each17-node order grid for fitting;8 midnodes and additional off-grid direct-native samples are held out. A model-based calibration is acceptable at this phase; label it as such, not laboratory lamp measurement. Use raw source slit width coordinate0,height in5 locations; pupil-weighted centers/native footprints to fit lambda_m(x,y) and local spatial coordinate/trace. Fit scaled low-degree polynomial or a documented interpolation, choose degree by held-out error, avoid unstable high-degree extrapolation. Keep a separate calibration frame / diagnostic showing where these known lines land.

## Native geometric optical response and computation budget

Terminology clarification: any PSF anchor/kernel wording in this handoff means the area-weighted GEOMETRIC footprint/pixel-response kernel only. Do not add Huygens/FFT/wave optics in this phase. Native surface trace_case is the optical propagation authority; all intensity integration and readout are explicit postprocessing.

All anchor positions/footprints must come from actual frozen Optiland sequential trace_case through all surfaces. It is allowed to reuse saved25pupil raw traces for old controls/ROI, but those5 corner/center fields are not a uniformly illuminated intensity kernel.

Primary uniform-slit/pupil area quadrature: Gauss-Legendre7x7 on rectangular slit20x30um, circular-pupil area quadrature GL4 in s=(r/R)^2 x24 azimuth samples (4704 weighted rays per wavelength). Begin17 native wavelength anchors/order (1496 anchor cases). Save compact actual CCD coordinates, ray validity, quadrature source/pupil metadata and normalized weights; retain per-surface native positions/directions for selected representative/held-out cases so root can independently reconstruct. Do not save huge replicated per-face arrays for every dense spectral sample.

Native anchor-to-dense-spectrum interpolation is permitted only if explicitly separated from native trace. Interpolate consistent ray-index coordinates vs wavelength within each order; validate at untrained off-grid wavelengths with fresh native tracing, including205,253,400,546,588/600 regions and at least one held-out wavelength per order. Target maxposition residual<0.05pixel; if exceeded refine only failing intervals or use actual tracing there. Save held-out raw references and interpolation residuals, image/line-area sensitivity to anchor count. The final image must not be a plot of centroid tracks.

Integrate the continuum in wavelength using deterministic quadrature/adaptive sampling; refine wavelength integration until total power changes<0.1% and selected image/extraction metrics stabilize. Treat narrow artificial Gaussian lines with a locally fine integration grid or dedicated Gaussian quadrature so a coarse full-band grid cannot miss them. Actual native traces at selected science-line centers and withheld wavelengths must independently check interpolated footprints. Target science rendering in chunks to avoid huge dense response matrices. If cost grows, preserve checkpoints and simplify representation transparently instead of claiming interpolated samples were all native.

## Detector image and extraction separation

Forward generator returns ONE combined full2048x2048 CCD array for each science/flat/noisy frame. Sum all assigned orders/wavelengths into it with physical area/power weights, geometric clipping and pixel integration (native ray-hit binning is the baseline). Save continuous pixel power_W, expected photoelectrons, expected ADU and optional noisy ADU, plus dark/bias calibration or exact declared expectations. Record every energy term:input W,optical loss W,geometric clipping/extraction loss W,detected W/photons/electrons. Do not normalize each science line or each order separately after rendering; power must remain comparable across the band.

Science extraction must receive only the summed CCD array, calibration dataset/solutions, independently extracted flat response, detector settings and masks. It MUST NOT receive science photon/ray wavelength labels, order-labelled science images, truth spectrum or truth generator callbacks. Keep truth files for validation only; document interfaces so root can test this. Do not construct the final spectrum by directly histogramming the known science ray lambda tags, or invert exactly the same forward matrix and call that independent recovery.

On the raw CCD, define non-overlapping order apertures from calibration/flat, exclude background/bad pixels as appropriate. Apply lambda_m(x,y) to do flux-conserving pixel redistribution into wavelength bins; alternatively a documented calibrated2D PSF extraction is allowed. Correct both order trace curvature and monochromatic slit tilt in the mapping, rather than rotating the whole image by one angle. Save raw-main-axis extraction control for representative isolated lines and compare to the calibrated2D extraction; no artificially forced sharpening/deconvolution.

Output common wavelength grid with0.01nm bins (exact bin edges and reference plane saved); optionally finer local diagnostic grid. Report whether output is the instrument-broadened measured spectrum, not the true infinitely resolved input. Empirical flat response R_m(lambda)=N_flat_e/(t_flat*S_flat*delta_lambda) in electron/J. Recover science input-equivalent P_lambda=N_sci_e/(t_sci*R_m*delta_lambda). W-bin power=P_lambda*delta_lambda. Preserve units exactly. Use masked/quality-flagged samples where calibration/extraction response is too small, rather than dividing unstable numbers. Boundary/stitch clarification for THIS ideal one-route forward model: retain per-order wavelength-bin spill beyond the nominal FSR edge (at least the calibrated line-spread support), so a detected photon is not thrown away solely because its estimated wavelength lies across that bookkeeping edge. Each input photon was routed once, and each CCD pixel must enter extraction once. Neighboring orders can therefore contribute different photon subsets to the SAME recovered wavelength bin: add their extracted science electrons and independently extracted flat electrons before deriving the combined flat response and calibrated spectrum. Do not average these complementary halves or clip them at the assigned FSR join. This is different from double-counting the SAME incoming power in forward generation; the latter is prohibited. Save per-order contributions so root can verify both pixel uniqueness and global energy. If using a different stitching implementation, show the corresponding conservation proof and boundary-line test. Provide uncertainty for noisy case including Poisson/read-noise and mark approximate resampling covariance treatment if not fully tracked.

## Numerical acceptance and failure reporting

These are design gates, not preannounced passes. If any fail, preserve results and explain error/source; refine bounded interpolation/extraction before giving up, but do not change frozen optics to hide errors.
- L1 code executed in recorded environment,finite arrays,all expected files,hash/reproduce checks. Old source hashes unchanged.
- L2 normalized quadrature and disjoint FSR assignment; exact bookkeeping residual input=loss+recorded<1e-8relative where defined algebraically. Discrete-image deposited power vs traced surviving weighted power must agree to floating-point tolerance.
- Spectral quadrature refinement totalenergy<0.1%; held-out wavelength solution residual<0.10CCDpixel rms and<0.25pixel max; direct-native interpolation check max<0.05pixel or show refined bound. Revisit if single low-degree calibration is inadequate.
- Noiseless smooth-continuum recovery: RMS relative error<2% away from band/order edges and synthetic-line windows. Report excluded fraction and per-order worst cases, not just average.
- Isolated-line centroid error<=max(0.002nm,0.1*measuredFWHM),integrated excess-power error<2% in adequate windows; boundary-line powererror<5%. Windows/baseline/normalization must be declared and include LSF tails. Do not use pointwise error against unbroadened narrow Gaussian peaks as an acceptance criterion.
- Report total recovered continuum+line power error<1% over calibrated valid coverage, accounting for missing/edge regions explicitly. Flat-response assumptions are synthetic numerical calibration, not real absolute radiometry.
- Report2D calibrated vs raw-axis line widths and doublet contrast without assuming0.04nm resolvability; geometric+slit+pixel only, no wave PSF and no full instrument resolution acceptance.
- Noise result is supplementary: report realization/uncertainties, no exact noiseless thresholds imposed on a single noisy realization. One quadrature/refinement at representative short/long cases is sufficient if residuals stable; don't launch large stochastic studies.

## Deliverables and stop

Save actual code/config, input_spectrum.csv, truth_lines.csv, calibration_wavelengths.csv, wavelength_solution.(json/npz), heldout_validation.csv/rawNPZ, compact native anchors, CCD frames NPZ, flat_response.csv, recovered_spectrum.csv (lambda_nm,bin_lo/hi,delta_lambda_nm,power_W_per_nm,power_bin_W,uncertainty/flags/order), line_metrics.csv, energy_budget.json, summary.json, finalmanifest and successful logs. Save parameter provenance, exact commands/env, no random numbers except specified noisy seed. New versions for substantive fixes; preserve baseline results.

Plots: true2DCCD intensity (linear/log with shared units/scales), selected inclined spectral features and calibrated mapping/rectified view, full200-600lambda-power input-vsrecovered (state broadening), isolated/edge/doublet zooms with residuals, raw-axis vs2D-calibrated profiles. Offline interactive HTML helpful; no broken Chinese font. Retain enough rawdata for root independent image/energy/unit/centroid/area checks.

Maintain target TASK_STATE.md/sources.md/log.md. No work/02_analysis_code changes are needed. When completed, deliver results in this target thread and stop. Do NOT send unsolicited messages to the source thread; root will read. Do not revert to old Step1 during compaction; this HANDOFF.md and latest source-human authorization define this phase. Root will independently review files and may request focused fixes.
