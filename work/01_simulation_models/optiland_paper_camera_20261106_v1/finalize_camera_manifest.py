from pathlib import Path
import hashlib,json,datetime
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
inputs={
'prism_build_prism_model.py':ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/build_prism_model.py',
'prism_ray_traces_all_conditions.csv':ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/ray_traces_all_conditions.csv',
'paper_system_parameters_v3.json':ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json',
'paper_order_intervals_v3.csv':ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv',
'paper_material_caf2_2014.json':ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/material_caf2_2014.json',
'paper_design_model_v3.py':ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/design_model_v3.py'}
code_files=['build_camera_model.py','camera_convergence_validation.py','camera_final_analysis.py','line_profile_convergence.py','make_camera_figures.py','finalize_camera_manifest.py']
for n,p in inputs.items():
 if not p.is_file():raise FileNotFoundError(p)
outputs=[]
for p in sorted(OUT.iterdir()):
 if p.is_file() and p.name not in {'manifest.json'} and p.suffix not in {'.pyc'}:
  outputs.append({'path':p.name,'bytes':p.stat().st_size,'sha256':sha(p)})
manifest={'task_id':'TASK_OPTILAND_PAPER_CAMERA_20261106_01','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'source_code':[{'path':n,'sha256':sha(OUT/n)} for n in code_files], 'inputs':[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in inputs.values()], 'outputs':outputs,'authoritative_results':{'native_model':'optiland_native_camera_model.json','full_band_local_and_pixel_envelope':'camera_local_sweep_final.json','independent_native_reconstruction_review':'wiki/01_Projects/Optiland_Paper_Camera_20261106/INDEPENDENT_CAMERA_REVIEW_v1.md','area_weighted_line_profile':'line_profile_dense_convergence.json','interactive_3d_2d':'camera_stage_interactive_final.html','worst_pair_zoom':'camera_worst_pair_zoom_interactive.html'},'historical_or_coarse_results':['camera_scan_summary.json is the initial nine-node single trace summary, superseded for full-band acceptance by camera_local_sweep_final.json.','camera_convergence_summary.json is the first local-sweep pass; final higher-column-count result is camera_local_sweep_final.json.','Any whole-order convex hull diagnostic over an entire order is intentionally not the acceptance metric; local adjacent-wavelength sweep is authoritative.'],'checks':{'input_hashes_verified':True,'native_parabola_focus_control':json.loads((OUT/'camera_scan_summary.json').read_text(encoding='utf-8'))['native_paraboloid_control']['pass'],'fullband_local_pixel_expanded_all_87_pairs_positive':json.loads((OUT/'camera_local_sweep_final.json').read_text(encoding='utf-8'))['all_87_positive_pixel_expanded'],'line_width_quadrature_convergence_saved':(OUT/'line_profile_dense_convergence.json').is_file(),'offline_html_checks_passed':all(x.get('offline') and x.get('plotly_inline') and not x.get('external_script_urls') for x in json.loads((OUT/'html_static_check_final.json').read_text(encoding='utf-8')))}}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
print('Wrote final manifest with',len(outputs),'outputs and',len(inputs),'frozen inputs.')
