"""Truth-aware post-extraction metrics; kept separate from the blind extractor."""
import csv,json,math
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parent;TAG="phys_v2step001_geometryonly"
def rows(path):return list(csv.DictReader(Path(path).open(encoding="utf-8-sig",newline="")))
def main():
 rr=rows(OUT/f"recovered_spectrum_{TAG}.csv");truthc=rows(OUT/"input_spectrum_step001.csv");lines=rows(OUT/"truth_lines_step001.csv");x=np.array([float(r["lambda_nm"]) for r in rr]);y=np.array([float(r["power_W_per_nm"]) if r["power_W_per_nm"] not in ("nan","NaN","") else np.nan for r in rr]);c=np.interp(x,np.array([float(r["lambda_nm"]) for r in truthc]),np.array([float(r["continuum_W_per_nm"]) for r in truthc]));tags=[r["tag"] for r in lines];cent=np.array([float(r["center_nm"]) for r in lines]);pw=np.array([float(r["power_W"]) for r in lines]);sig=.006/(2*np.sqrt(2*np.log(2)));rowsm=[]
 for i,(mu,pp,tag) in enumerate(zip(cent,pw,tags)):
  if tag.startswith("doublet"):continue
  win=np.abs(x-mu)<=.30;ex=np.maximum(y[win]-c[win],0);area=float(np.nansum((y[win]-c[win])*.01));cen=float(np.nansum(x[win]*(y[win]-c[win]))/np.nansum(y[win]-c[win]));prof=y[win]-c[win];peak=np.nanmax(prof);above=prof>=peak/2;ids=np.flatnonzero(above);fwhm=float((x[win][ids[-1]]-x[win][ids[0]]+.01)) if len(ids)>1 else float("nan");rowsm.append({"tag":tag,"truth_center_nm":mu,"recovered_centroid_nm":cen,"centroid_error_nm":cen-mu,"truth_area_W":pp,"recovered_excess_area_W":area,"relative_area_error":area/pp-1,"measured_FWHM_nm_sampled":fwhm,"peak_excess_W_per_nm":peak})
 doublets=[]
 for tag,lo,hi in [("doublet_0p04",588.35,588.90),("doublet_0p10",588.85,589.45)]:
  mask=np.array([t==tag for t in tags]);mus=cent[mask];expected=float(np.sum(pw[mask]));q=(x>=lo)&(x<=hi);ex=y[q]-c[q];area=float(np.nansum(ex*.01));centroid=float(np.nansum(x[q]*ex)/np.nansum(ex));vals=ex;peak=float(np.nanmax(vals));valley=float(np.nanmin(vals[(x[q]>=mus.min())&(x[q]<=mus.max())])) if len(mus)>1 else float("nan");doublets.append({"tag":tag,"component_centers_nm":mus.tolist(),"component_separation_nm":float(np.ptp(mus)),"truth_group_area_W":expected,"recovered_excess_area_W":area,"relative_group_area_error":area/expected-1,"recovered_group_centroid_nm":centroid,"peak_to_valley_fraction":float((peak-valley)/peak) if peak else float("nan"),"interpretation":"measured after instrument broadening; no forced resolution pass"})
 line_windows=np.zeros(x.shape,bool)
 for mu in cent:line_windows|=np.abs(x-mu)<=.2
 valid=np.isfinite(y);sel=valid&~line_windows&(x>=200.2)&(x<=599.8);rel=(y[sel]-c[sel])/c[sel]
 cont={"valid_bins":int(valid.sum()),"total_bins":len(x),"continuum_bins_after_exclusions":int(sel.sum()),"excluded_fraction":float(1-sel.sum()/len(x)),"relative_error_rms":float(np.sqrt(np.mean(rel**2))),"relative_error_median":float(np.median(rel)),"relative_error_p95_abs":float(np.percentile(np.abs(rel),95)),"relative_error_max_abs":float(np.max(np.abs(rel)))}
 budget=json.loads((OUT/f"ccd_energy_budget_phys_v2step001.json").read_text());ext=json.loads((OUT/f"extraction_summary_{TAG}.json").read_text());summary={"status":"TRUTH_AWARE_POST_EXTRACTION_DIAGNOSTICS","not_part_of_extractor":"This validation reads synthetic input spectrum and truth lines only after blind extraction has completed.","continuum":cont,"isolated_and_boundary_lines":rowsm,"doublet_groups":doublets,"truth_input_power_W":budget["input_W"],"recovered_total_power_W":ext["recovered_total_power_W"],"relative_total_power_error":ext["recovered_total_power_W"]/budget["input_W"]-1,"capture_under_over_electrons":{"science_underflow":ext["science_underflow_e"],"science_overflow":ext["science_overflow_e"],"flat_underflow":ext["flat_underflow_e"],"flat_overflow":ext["flat_overflow_e"]}}
 with (OUT/f"line_metrics_{TAG}.csv").open("w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(rowsm[0]));w.writeheader();w.writerows(rowsm)
 (OUT/f"recovery_metrics_{TAG}.json").write_text(json.dumps(summary,indent=2),encoding="utf-8");print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
