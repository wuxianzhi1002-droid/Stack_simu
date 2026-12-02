from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/stage_a_runner_v1.py')
p.write_text('''import csv,json,itertools,hashlib,sys,platform,time,importlib.util
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[4];TASK=ROOT/"work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1";EX=TASK/"executor";OUT=EX/"results";FIG=EX/"figures";LOG=EX/"logs"
for d in (OUT,FIG,LOG):d.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location("stagea",EX/"stage_a_scan_v2.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
C=m.C;S=C["scan"];Q=C["requirements"];start=time.time()
OC={(g,b):m.scientific_orders(g,b) for g in S["echelle_lines_per_mm"] for b in S["blaze_deg"]}
PC={(g,b):m.parasitic_orders(g,b) for g in S["echelle_lines_per_mm"] for b in S["blaze_deg"]}
# Cross-disperser full-band maps are cached by its type and exact focal length. Build only unique keys needed by scan.
axes=[S["physical_fiber_pitch_mm"],S["blaze_deg"],S["echelle_lines_per_mm"],S["entrance_fnumber"],S["pupil_compression"],S["camera_fnumber"],Q["detector_pixel_um"],Q["detector_axis_pixels"],Q["detector_axis_pixels"],[1,2,3],S["cross_disperser"]]
combos=list(itertools.product(*axes));CC={}
for v in combos:
 p,b,g,Fin,pc,Fcamno,pix,nx,ny,arms,cd=v
 # First-order source-size / FWHM gives beam, then compressed pupil gives camera focal length.
 M=m.NAACC/m.na_f(Fin);core=m.CORE*M;a=__import__('math').radians(b);fcol=(3**.5/2)*core*600*__import__('math').cos(a)/(2*__import__('math').sin(a)*.04);beam=fcol/Fin;Fcam=Fcamno*beam/pc
 CC[(cd,round(Fcam,9))]=Fcam
MAP={}
for key,F in CC.items():
 if key[0]=="CaF2_prism":MAP[key]=m.prism_map(F)
 else:MAP[key]=m.grism_map(F)
rows=[m.calc(v,OC,PC,MAP) for v in combos]
# Remove nested order arrays from scan rows after independently saved order sidecar.
for r in rows:r["_rank"]=(not r["reference_budget_gate"],r["arms"],r["same_wavelength_fiber_edge_gap_px"]<10,r["total_CCD_area_mm2"],max(r["projected_echelle_footprint_mm"],r["CCD_width_mm"],r["CCD_height_mm"]))
rows.sort(key=lambda r:r["_rank"])
for r in rows:r.pop("_rank")
Oside={"scientific_orders":{f"{g}_{b}":v[1] for (g,b),v in OC.items()},"propagating_integer_orders":{f"{g}_{b}":v for (g,b),v in PC.items()}}
(OUT/"stageA_order_cache_v2.json").write_text(json.dumps(Oside,ensure_ascii=False,indent=2),encoding="utf-8")
# Summary CSV contains scalar values and cache keys only.
exclude={"propagating_orders","arm_cuts_nm","arm_overlap_nm"};scalar=[{k:v for k,v in r.items() if k not in exclude} for r in rows]
def cv(v):return json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v
with open(OUT/"stageA_full_scan_v2.csv","w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(scalar[0]));w.writeheader();w.writerows([{k:cv(v) for k,v in r.items()} for r in scalar])
# Top three per arm, with exact order lists and full 401-point dispersion mapping sidecar.
for arm in (1,2,3):
 cand=[r for r in rows if r["arms"]==arm][:3]
 for r in cand:
  r["science_order_intervals"]=OC[(r["echelle_lines_per_mm"],r["blaze_deg"])][1]
  r["propagating_orders"]=PC[(r["echelle_lines_per_mm"],r["blaze_deg"])]
  key=(r["cross_disperser"],round(r["camera_focal_length_mm"],9));r["cross_disperser_full_band_map"]=MAP[key][0]
 (OUT/f"stageA_candidates_{arm}arm_v2.json").write_text(json.dumps({"arm_count":arm,"classification":"packable_upper_bound only; no candidate PASS","candidates":cand},ensure_ascii=False,indent=2),encoding="utf-8")
(OUT/"stageA_full_scan_v2.json").write_text(json.dumps({"task_id":C["task_id"],"rows":len(scalar),"unique_echelle_caches":len(OC),"unique_cross_maps":len(MAP),"seed":20261116,"records":scalar},ensure_ascii=False),encoding="utf-8")
# Basic figures.
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(8,5))
for j in range(5):ax.add_patch(plt.Circle((0,j*.8),.1,fc=f"C{j}",alpha=.8));ax.text(.15,j*.8,f"Fiber {j+1}",va="center")
ax.set(aspect="equal",xlabel="Pseudo-slit X (mm)",ylabel="Pseudo-slit Y (mm)",title="Five unsliced 200 um circular cores; example pitch 0.8 mm");fig.tight_layout();fig.savefig(FIG/"pseudo_slit_full_core_v2.png",dpi=160);plt.close(fig)
ff=np.linspace(2,12,200);fig,ax=plt.subplots(figsize=(8,5));ax.plot(ff,[m.na_f(x) for x in ff]);ax.axhline(m.NAACC,ls="--");ax.axhline(m.NA,ls=":");ax.set(xlabel="F/#",ylabel="NA(F)",title="F-number and sine invariant");ax.grid();fig.tight_layout();fig.savefig(FIG/"pupil_fnumber_acceptance_v2.png",dpi=160);plt.close(fig)
r=rows[0];fig,ax=plt.subplots(figsize=(9,5));a=__import__('math').radians(r["blaze_deg"]);d=1/r["echelle_lines_per_mm"]
for o in OC[(r["echelle_lines_per_mm"],r["blaze_deg"])][1]:
 xx=[];yy=[]
 for L in np.linspace(o["lambda_min_nm"],o["lambda_max_nm"],25):
  z=o["m"]*L*1e-6/d-__import__('math').sin(a)
  if abs(z)<=1:xx.append(r["camera_focal_length_mm"]*__import__('math').tan(__import__('math').asin(z)));yy.append((L-400)*r["cross_disperser_dy_dlambda_400nm_mm_per_nm"])
 if len(xx)>1:ax.plot(xx,yy,lw=.5)
ax.set(xlabel="Ideal-camera echelle x (mm)",ylabel="Local linear cross-dispersion y (mm)",title="Reference illustration only; not validated CCD spectrum");ax.grid();fig.tight_layout();fig.savefig(FIG/"stageA_reference_map_v2.png",dpi=160);plt.close(fig)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta={"task_id":C["task_id"],"rows":len(rows),"unique_echelle_cache_pairs":len(OC),"unique_cross_maps":len(MAP),"elapsed_s":time.time()-start,"seed":20261116,"python":sys.version,"platform":platform.platform(),"numpy":np.__version__,"scipy":__import__("scipy").__version__,"matplotlib":matplotlib.__version__,"contract_sha256":sha(TASK/"dispatch/frozen_contract_v1.json"),"source_manifest_sha256":sha(TASK/"dispatch/source_manifest_v1.json"),"CaF2_original_sha256":"82918a1f7711f9b187d0d85111d8b5a41baaecc93b6697d9fe10a242e9567fe6","native_trace":False,"stage_B_C_started":False}
(OUT/"stageA_run_metadata_v2.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8");(LOG/"stageA_run_v2.log").write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
r=rows[0]
report=f"""# Stage A — first-order reference budget\n\nThis deterministic grid is a first-order model with ideal reference camera, not end-to-end native Optiland, wave PSF, absolute efficiency, manufacturability, or real resolution. All rows are packable_upper_bound and not PASS.\n\nSource: five unsliced 200um cores, NA=.22, unit full-source denominator per fiber. End-face radiance flux uses cos(theta)dOmega; 40% cone acceptance gives NAacc={m.NAACC:.9f}. F-number uses NA(F)=1/sqrt(1+4F^2); relay M=NAacc/NAout. F/10 image core=.557256mm. f/2 reference core=.114738mm or 8.499px at 13.5um.\n\nFor each candidate, relayed core geometry drives the 600nm uniform-circle FWHM necessary budget; this differs from full support and diffraction PSF. The 0.04nm estimate does not qualify real resolution.\n\nScientific blaze orders use K=2d sin(blaze), FSR boundaries m±.5. Propagating integer orders are stored separately from |m lambda/d - sin(alpha)|<=1 and include q=0. Unique echelle cache pairs={len(OC)}.\n\nCaF2 map uses fixed 30deg incidence and 60deg apex, Corning Code9575 Sellmeier coefficients sourced in executor/caf2_source_reference.json, Snell law on both faces at 401 wavelengths. Grism option is explicitly a bare transmission-grating reference, not a two-face grism or VPH efficiency model; all q=-20..20 are examined at 401 wavelengths and remain unsorted. Maps are fixed geometry references, not validated detector layouts.\n\nRows={len(rows)}. 1-3-arm bands use load-balanced cuts and 4nm overlap heuristic; no physical splitter proof. No candidate PASS; stage B/C not started. Full CSV, JSON, candidate maps, logs, REPRODUCE and hashes are in this executor.\n"""
(OUT/"A_READY_REPORT_v2.md").write_text(report,encoding="utf-8")
print(json.dumps({"rows":len(rows),"unique_echelle":len(OC),"unique_cross_maps":len(MAP),"top":{k:r[k] for k in ["fiber_pitch_mm","blaze_deg","echelle_lines_per_mm","arms","f_col_for_004nm_mm","classification"]},"elapsed_s":meta["elapsed_s"]},ensure_ascii=False))
''',encoding='utf-8')
print('runner written')
