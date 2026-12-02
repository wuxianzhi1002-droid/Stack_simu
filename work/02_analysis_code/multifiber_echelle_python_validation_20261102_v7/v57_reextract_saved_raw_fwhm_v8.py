from pathlib import Path
import json, hashlib
import numpy as np
ROOT=Path.cwd()
BASE=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
CENTER=BASE/"v57_f5m61_fiber_center_tilted_RS_profile_v1"
FULL=BASE/"v57_f5m61_unique_pixel_overlap_cross_strip_v7_full_array"
OUT=BASE/"v57_reextract_saved_raw_fwhm_v8"
OUT.mkdir(parents=True,exist_ok=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def nearest_half_crossings(x,y):
    x=np.asarray(x,dtype=float); y=np.asarray(y,dtype=float)
    if x.ndim!=1 or y.ndim!=1 or len(x)!=len(y) or len(x)<3: raise ValueError("x/y must be equal 1D vectors with >=3 points")
    order=np.argsort(x); x=x[order]; y=y[order]
    if np.any(np.diff(x)<=0): raise ValueError("x coordinates must be unique")
    if not np.all(np.isfinite(y)): raise ValueError("non-finite intensity")
    p=int(np.argmax(y)); half=float(y[p]/2)
    li=next((i for i in range(p-1,-1,-1) if y[i] < half <= y[i+1]),None)
    ri=next((i for i in range(p,len(y)-1) if y[i]>=half > y[i+1]),None)
    xl=None if li is None else float(x[li]+(half-y[li])*(x[li+1]-x[li])/(y[li+1]-y[li]))
    xr=None if ri is None else float(x[ri]+(y[ri]-half)*(x[ri+1]-x[ri])/(y[ri]-y[ri+1]))
    fw=None if xl is None or xr is None else float(xr-xl)
    return {"global_peak_x":float(x[p]),"peak":float(y[p]),"half_peak":half,"left_crossing_x":xl,"right_crossing_x":xr,"fwhm_x":fw,"left_censored":li is None,"right_censored":ri is None,"sample_count":len(x)}
def read_line(fn):
    p=CENTER/fn; d=json.loads(p.read_text(encoding="utf-8")); met=nearest_half_crossings(d["offsets_um"],d["intensity"]); disp=float(d["dispersion_um_per_nm"]); met.update({"artifact":str(p.relative_to(ROOT)),"raw_sha256":sha(p),"pupil_grid":d["quadrature"],"wavelength_nm":d["wavelength_nm"],"order":d["order"],"dispersion_um_per_nm":disp,"fwhm_nm":None if met["fwhm_x"] is None else met["fwhm_x"]/disp,"old_reported_fwhm_um":None if "fwhm_um" not in d else d["fwhm_um"],"old_reported_fwhm_nm":None if "fwhm_nm" not in d else d["fwhm_nm"]}); return met
rows=[read_line("checkpoint_512x4096_coarse.json"),read_line("checkpoint_1024x8192_fine9um.json"),read_line("checkpoint_1024x8192_micro1um.json")]
oldlevels=json.loads((CENTER/"result.json").read_text(encoding="utf-8"))["levels"]
for row,old in zip(rows,oldlevels):
    row["old_reported_fwhm_um"]=old.get("fwhm_um"); row["old_reported_fwhm_nm"]=old.get("fwhm_nm")
    row["delta_fwhm_um_vs_original"]=None if old.get("fwhm_um") is None or row["fwhm_x"] is None else row["fwhm_x"]-old["fwhm_um"]
    row["delta_fwhm_nm_vs_original"]=None if old.get("fwhm_nm") is None or row["fwhm_nm"] is None else row["fwhm_nm"]-old["fwhm_nm"]
# Check exact overlaps between the two 1024x8192 raw runs.
f=json.loads((CENTER/"checkpoint_1024x8192_fine9um.json").read_text(encoding="utf-8"));m=json.loads((CENTER/"checkpoint_1024x8192_micro1um.json").read_text(encoding="utf-8"));fd=dict(zip(f["offsets_um"],f["intensity"])); ov=[(float(x),float(y),float(fd[x])) for x,y in zip(m["offsets_um"],m["intensity"]) if x in fd]
overlap={"n":len(ov),"max_abs_intensity_diff":max((abs(a-b) for _,a,b in ov),default=None),"max_rel_intensity_diff":max((abs(a-b)/max(abs(a),abs(b),1e-300) for _,a,b in ov),default=None)}
g=json.loads((FULL/"geometry.json").read_text(encoding="utf-8"));fr=json.loads((FULL/"NR32_NPHI256_FULL_ARRAY/profile_ns1.json").read_text(encoding="utf-8"));fm=nearest_half_crossings(g["dispersion_bins_um"],fr["profile_raw_area_integral"]);fm.update({"artifact":str((FULL/"NR32_NPHI256_FULL_ARRAY/profile_ns1.json").relative_to(ROOT)),"raw_sha256":sha(FULL/"NR32_NPHI256_FULL_ARRAY/profile_ns1.json"),"pupil_grid":fr["grid"],"fwhm_nm":None if fm["fwhm_x"] is None else fm["fwhm_x"]/float(json.loads((FULL/"result.json").read_text(encoding="utf-8"))["dispersion_um_per_nm"]),"validity":"INVALID_FOR_FWHM: NR32 under-resolved and nearest left half-height is censored by active detector edge; single point/order only"})
out={"identity":"fresh re-extraction of saved raw intensity only; corrected nearest half-height interpolation; original artifacts untouched","formula":{"left":"xL=x[i]+(H-y[i])*(x[i+1]-x[i])/(y[i+1]-y[i])","right":"xR=x[j]+(y[j]-H)*(x[j+1]-x[j])/(y[j]-y[j+1])","fwhm":"xR-xL; nearest crossings around global maximum; no background subtraction"},"centerline":rows,"fine_micro_exact_overlap":overlap,"full_array_nr32":fm,"limitations":["centerline is a single point-source, single-order, unpixelated line; not final finite-core fixed extraction","NR32 full-array result is not a valid resolution estimate","not a PASS/FAIL conclusion"]}
rp=OUT/"reextraction.json"; rp.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
manifest={"script":str(Path(__file__).relative_to(ROOT)),"script_sha256":sha(__file__),"input_sha256":{str((CENTER/f).relative_to(ROOT)):sha(CENTER/f) for f in ["checkpoint_512x4096_coarse.json","checkpoint_1024x8192_fine9um.json","checkpoint_1024x8192_micro1um.json"]},"full_array_input_sha256":sha(FULL/"NR32_NPHI256_FULL_ARRAY/profile_ns1.json"),"geometry_sha256":sha(FULL/"geometry.json"),"output_sha256":sha(rp),"runtime":"Python with existing NumPy; no new dependencies","status":"completed; post-process only; no simulation run"}
(OUT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"output":str(rp),"output_sha256":sha(rp),"manifest":str(OUT/"manifest.json"),"manifest_sha256":sha(OUT/"manifest.json"),"script_sha256":sha(__file__),"centerline":[{k:r[k] for k in ("pupil_grid","global_peak_x","left_crossing_x","right_crossing_x","fwhm_x","fwhm_nm","old_reported_fwhm_nm")} for r in rows],"overlap":overlap,"fullarray_fwhm_nm":fm["fwhm_nm"],"fullarray_validity":fm["validity"]},ensure_ascii=False))
