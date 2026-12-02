# 200–600 nm sampled ray-tracing study

## Purpose and state
Complete geometric COMSOL sweep for the existing 60-degree N-BK7 prism and 100 um collimated beam, orders 60–179. The three-order parent and prior results are not overwritten. Scientific full-band acceptance remains unverified. Source: `echelle_prism_60deg_beam100um_config.mph`, based on `echelle_prism_60deg_config_v3.mph`; grating period 20 um, nominal 526 nm at order 68, N-BK7 Sellmeier, 91 rays per wavelength, no camera/detector. See `PRISM60_REPRODUCE.md` and `PRISM60_BEAM100UM_REPRODUCE.md` for parent assumptions and geometry limitations.

## Sampling
K=68*526=35768 nm, a model design reference, not an efficiency result. Order m range selected by nominal half-order handover m=60..179. Each order samples max(200,K/(m+0.5)), K/m, min(600,K/(m-0.5)) nm. Note m=179 center is 199.821229 nm, below 200, deliberately retained as nominal center; the sweep also includes exactly 200 nm and 600 nm. There are 120 orders, 360 parameterized wavelength cases and 32760 geometrical ray records. Sampling does not establish continuous coverage, extraction, intensity crosstalk or resolution. At high orders the Sellmeier results in UV are exploratory extrapolations and no glass absorption is represented.

## Execution and reproduction
COMSOL 6.3.0.290 Ray Optics Module, 4 worker cores, Windows; Python NumPy, Matplotlib. No randomness. To avoid overwriting, execute in a copy or edit filenames. Actual commands, this directory:
```powershell
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolcompile.exe' 'RunPrismFullbandV1.java' 'EvaluatePrismFullbandV1.java' 'RunPrismFullbandControlV1.java' 'EvaluatePrismFullbandControlV1.java'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'RunPrismFullbandV1.class' -batchlog 'run_prism_fullband_v1.log' -batchlogout -nosave *> 'run_prism_fullband_v1_stdout.log'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'EvaluatePrismFullbandV1.class' -batchlog 'evaluate_prism_fullband_v1.log' -batchlogout -nosave *> 'evaluate_prism_fullband_v1_stdout.log'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'RunPrismFullbandControlV1.class' -batchlog 'run_prism_fullband_control_v1.log' -batchlogout -nosave *> 'run_prism_fullband_control_v1_stdout.log'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'EvaluatePrismFullbandControlV1.class' -batchlog 'evaluate_prism_fullband_control_v1.log' -batchlogout -nosave *> 'evaluate_prism_fullband_control_v1_stdout.log'
python analyze_prism_fullband_v1.py
python compare_prism_fullband_control_v1.py
```
The actual run overlapped the main result extraction and control solve. Measured COMSOL runtimes: 79 s main, 37 s extraction, 91 s control, 20 s control extraction; timings are independent process elapsed values, not additive wall time. Saved model `prism60_100um_fullband_visual_v1.mph` has all 120 solutions, ray dataset `ray_full` and plot `pg_full` for 5 representative orders. Main full raw ray output is in `evaluate_prism_fullband_v1_stdout.log`; control only extracts three chief rays per order.

## Findings and restrictions
All 32760 records finite. `prism_fullband_samples_v1.csv` and summary JSON contain 360 groups projected onto a common mathematical plane normal to the m=68 center ray; the plot and CSV are not a detector or physical camera simulation. Of 119 neighboring center-wavelength pairs, 42 show overlap of sampled intervals projected onto the cross axis; this is not 2D crosstalk or a full-order statement. The largest center-pair overlap is about 59.16 um (orders 60/61). The glass versus n=1 control changes the central directions by 38.58–50.83 degrees for the 360 sampled chief rays, supporting interaction with the optical glass, but it is not a face-by-face audit or full-ray obstruction verification. Both prism and grating-substrate material have been set to n=1 in control; grating surface remains reflective.

SCHOTT N-BK7 data: https://media.schott.com/api/public/content/41e799d0bf874807a0bb8e702fbb75b5?v=54856406 . Internal transmission at 300 nm for 10 mm is 0.29 and at 290 nm is 0.06; 200 nm transmission is not demonstrated. This COMSOL model uses real index, no absorption; traces in deep UV do not establish detected signal. No grating efficiency, diffraction/PSF, camera, detector, absorption, exact two-face event audit, sampling convergence, continuous coverage or 0.02 nm resolution are modeled/verified. L1 execution evidence only.
