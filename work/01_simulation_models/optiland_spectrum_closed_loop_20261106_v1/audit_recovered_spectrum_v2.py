"""Truth-aware diagnostics run after blind extraction; never called by extractor."""
import csv,json
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parent;TAG="phys_v2step001_geometryonly_v3"
def read(path):return list(csv.DictReader(Path(path).open(encoding="utf-8-sig",newline="")))
def fwhm_linear(x,y,mu,halfwin=.3):
 q=np.abs(x-mu)<=halfwin;xx=x[q];yy=y[q];p=int(np.nanargmax(yy));h=yy[p]/2
 left=p
 while left>0 and yy[left]>h:left-=1
 right=p
 while right<len(yy)-1 and yy[right]>h:right+=1
 if left==p or right==p:return float("nan")
 xl=xx[left]+(h-yy[left])*(xx[left+1]-xx[left])/(yy[left+1]-yy[left]);xr=xx[right-1]+(h-yy[right-1])*(xx[right]-xx[right-1])/(yy[right]-yy[right-1]);return float(xr-xl)
def main():
 rr=read(OUT/f"recovered_spectrum_{TAG}.csv");truthc=read(OUT/"input_spectrum_step001.csv");lines=read(OUT/"truth_lines_step001.csv");x=np.array([float(r["lambda_nm"]) for r in rr]);y=np.array([float(r["power_W_per_nm"]) if r["power_W_per_nm"] not in ("nan","NaN","") else np.nan for r in rr]);cont=np.interp(x,[float(r["lambda_nm"]) for r in truthc],[float(r["continuum_W_per_nm"]) for r in truthc]);cent=np.array([float(r["center_nm"]) for r in lines]);powr=np.array([float(r["power_W"]) for r in lines]);tag=np.array([r["tag"] for r in lines]);baseline=y-cont
 # Isolated components away from the 588.2-588.7 nm crowded cluster.
 out=[]
 for mu,p,t in zip(cent,powr,tag):
  if t.startswith("doublet") or t=="isolated_13" or t=="FSR_boundary_44_45":continue
  q=np.abs(x-mu)<=.30;area=float(np.sum(baseline[q])*.01);cen=float(np.sum(x[q]*baseline[q])/np.sum(baseline[q]));width=fwhm_linear(x,baseline,mu,.30)
  out.append({"tag":t,"truth_center_nm":mu,"recovered_centroid_nm":cen,"centroid_error_nm":cen-mu,"truth_area_W":p,"recovered_excess_area_W":area,"relative_area_error":area/p-1,"sampled_FWHM_nm":width,"window_halfwidth_nm":.30})
 # The 588 nm boundary line, isolated line and 0.04-nm pair overlap. Report their conserved cluster area as one non-deconvolved group.
 clmask=np.isin(tag,["isolated_13","FSR_boundary_44_45","doublet_0p04"]);cluster_centers=cent[clmask];cluster_power=powr[clmask];lo=588.05;hi=588.86;q=(x>=lo)&(x<=hi);area=float(np.sum(baseline[q])*.01);cen=float(np.sum(x[q]*baseline[q])/np.sum(baseline[q]));expected=float(cluster_power.sum());truthcent=float(np.dot(cluster_centers,cluster_power)/expected);out.append({"tag":"cluster_588_boundary_isolated_doublet04","truth_center_nm":truthcent,"recovered_centroid_nm":cen,"centroid_error_nm":cen-truthcent,"truth_area_W":expected,"recovered_excess_area_W":area,"relative_area_error":area/expected-1,"sampled_FWHM_nm":float("nan"),"window_lo_nm":lo,"window_hi_nm":hi,"note":"Overlapping features not separated; area and centroid are for combined group."})
 # 0.10 nm pair is isolated from the crowded cluster and reported as a combined group.
 mask=tag=="doublet_0p10";mus=cent[mask];ps=powr[mask];q=(x>=588.85)&(x<=589.45);area2=float(np.sum(baseline[q])*.01);cen2=float(np.sum(x[q]*baseline[q])/np.sum(baseline[q]));ex=baseline[q];valley_mask=(x[q]>=mus.min())&(x[q]<=mus.max());peak=float(np.max(ex));valley=float(np.min(ex[valley_mask]));dobj={"tag":"doublet_0p10","component_centers_nm":mus.tolist(),"separation_nm":float(np.ptp(mus)),"truth_group_area_W":float(ps.sum()),"recovered_excess_area_W":area2,"relative_group_area_error":area2/ps.sum()-1,"truth_centroid_nm":float(np.dot(mus,ps)/ps.sum()),"recovered_centroid_nm":cen2,"centroid_error_nm":cen2-float(np.dot(mus,ps)/ps.sum()),"peak_to_valley_fraction":(peak-valley)/peak if peak else float("nan")}
 linewin=np.zeros(len(x),bool)
 for mu in cent:linewin|=np.abs(x-mu)<=.2
 sel=np.isfinite(y)&~linewin&(x>=200.2)&(x<=599.8);rel=(y[sel]-cont[sel])/cont[sel];ext=json.loads((OUT/f"extraction_summary_{TAG}.json").read_text());budget=json.loads((OUT/"ccd_energy_budget_phys_v2step001.json").read_text());summary={"status":"POST_EXTRACTION_TRUTH_DIAGNOSTICS","scope":"Truth is opened only after blind extraction; geometric slit/pupil ray footprint plus pixel area integration, no wave PSF.","continuum":{"valid_bins":int(np.isfinite(y).sum()),"bins_used":int(sel.sum()),"excluded_fraction":float(1-sel.sum()/len(x)),"relative_rms":float(np.sqrt(np.mean(rel**2))),"relative_median":float(np.median(rel)),"relative_p95_abs":float(np.percentile(np.abs(rel),95)),"relative_max_abs":float(np.max(np.abs(rel)))},"isolated_line_metrics":out,"doublet_0p10":dobj,"input_total_power_W":budget["input_W"],"recovered_integrated_power_W":ext["recovered_total_power_W"],"relative_total_power_error":ext["recovered_total_power_W"]/budget["input_W"]-1,"underflow_overflow_e":{"science_under":ext["science_underflow_e"],"science_over":ext["science_overflow_e"],"flat_under":ext["flat_underflow_e"],"flat_over":ext["flat_overflow_e"]}}
 with (OUT/f"line_metrics_{TAG}.csv").open("w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in out for k in r)));w.writeheader();w.writerows(out)
 (OUT/f"recovery_metrics_{TAG}.json").write_text(json.dumps(summary,indent=2),encoding="utf-8");print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
