import os,sys,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=Path(__file__).resolve().parent;B=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';nodes=[200,204,209,214,219,224,229,234,239,249,299,324,334,349,364,374,400,449,474,489,499,509,524,549,600];rnodes=[200,219,224,229,249,299,349,400,449,474,499,524,549,600]
for c in ['wedge','parallel_aligned']:
 D=B/c/'full13_scan';missing=[str(w) for w in nodes if not (D/f'gh5_{w}_polar_fast_gram.npz').exists()]+['ref'+str(w) for w in rnodes if not (D/f'gh5_refscan_{w}.npz').exists()]
 if missing:raise SystemExit(c+' missing '+', '.join(missing))
for c in ['wedge','parallel_aligned']:
 env=os.environ.copy();env['RF_CASE']=c
 for script in ['eq_band_new.py','eq_snr_new.py','eq_dc_new.py','eq_truth_noise_new.py','eq_offgrid_new.py','eq_halfstep_new.py']:
  print(c,script,flush=True);r=subprocess.run([sys.executable,'-B','-X','utf8',str(P/script)],cwd=R,env=env)
  if r.returncode:raise SystemExit(script+' failed')
for script in ['compare_spectra.py','uv_denominator_diagnosis.py','common_comparison.py','common_noise_bins.py','plot_comparison.py']:
 print(script,flush=True);r=subprocess.run([sys.executable,'-B','-X','utf8',str(P/script)],cwd=R)
 if r.returncode:raise SystemExit(script+' failed')
print('postprocessing completed; review all diagnostics before reporting')
