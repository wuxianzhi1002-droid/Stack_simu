"""Independent truth-aware validation after blind extraction; never imported by extractor."""
import argparse,csv,json,re,hashlib
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];TRUTH_DOC=ROOT/"wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/INDEPENDENT_TRUTH_BUDGET_v1.md"
def read(p):return list(csv.DictReader(Path(p).open(encoding="utf-8-sig",newline="")))
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--tag",required=True);args=ap.parse_args();tag=args.tag;path=OUT/f"recovered_spectrum_{tag}.csv";rows=read(path);truth=json.loads(re.findall(r"```json\n(.*?)\n```",TRUTH_DOC.read_text(encoding="utf-8"),re.S)[-1]);x=np.array([float(r["lambda_nm"]) for r in rows]);lo=np.array([float(r["bin_lo_nm"]) for r in rows]);hi=np.array([float(r["bin_hi_nm"]) for r in rows]);dl=hi-lo;p=np.array([float(r["power_W_per_nm"]) for r in rows]);bp=np.array([float(r["power_bin_W"]) for r in rows]);valid=np.array([r["flags"]=="OK" for r in rows]);base=1e-12*(1+.25*np.sin(2*np.pi*(x-200)/160)+.15*(x-400)/200);ex=p-base
 features=[]
 for q in truth["line_truth"]:
  if q["kind"]=="doublet":continue
  features.append({"kind":"isolated" if q["kind"]=="isolated" else "FSR_boundary","centers":[float(q["center_nm"])],"power_W":float(q["power_W"]),"name":("single_" if q["kind"]=="isolated" else "FSR_")+str(q["center_nm"])})
 for name,centers in [("doublet_0p04",[588.60,588.64]),("doublet_0p10",[589.10,589.20])]:features.append({"kind":"doublet","centers":centers,"power_W":6e-12,"name":name})
 features.sort(key=lambda q:min(q["centers"]));metrics=[];featuremask=np.zeros(len(x),bool)
 for j,f in enumerate(features):
  a=min(f["centers"])-.2;b=max(f["centers"])+.2
  if j>0:a=max(a,(max(features[j-1]["centers"])+min(f["centers"]))/2)
  if j+1<len(features):b=min(b,(max(f["centers"])+min(features[j+1]["centers"]))/2)
  a=max(a,200.);b=min(b,600.);overlap=np.maximum(0,np.minimum(hi,b)-np.maximum(lo,a));sel=overlap>0;featuremask|=sel;area=float(np.sum(ex*overlap));cen=float(np.sum(ex*overlap*x)/area) if area else float("nan");expected_c=float(np.mean(f["centers"]));xx=x[sel];yy=ex[sel];half=float(np.nanmax(yy)/2);above=np.flatnonzero(yy>=half);fwhm=None;contiguous=bool(len(above)>0 and np.all(np.diff(above)==1))
  if len(above):
   ia,ib=above[[0,-1]]
   if ia>0 and ib+1<len(yy) and yy[ia]!=yy[ia-1] and yy[ib+1]!=yy[ib]:
    left=xx[ia-1]+(half-yy[ia-1])/(yy[ia]-yy[ia-1])*(xx[ia]-xx[ia-1]);right=xx[ib]+(half-yy[ib])/(yy[ib+1]-yy[ib])*(xx[ib+1]-xx[ib]);fwhm=float(right-left)
  metrics.append({**f,"window_nm":[float(a),float(b)],"recovered_integrated_excess_power_W":area,"relative_area_error":area/f["power_W"]-1,"recovered_centroid_nm":cen,"expected_centroid_nm":expected_c,"centroid_error_nm":cen-expected_c,"FWHM_nm_including_0p01_output_bins":fwhm,"contiguous_above_half":contiguous,"single_bin_half_max_interpolated":bool(len(above)==1 and fwhm is not None)})
 mask=(~featuremask)&valid&(x>200.1)&(x<599.9);rel=(p-base)/base;crms=float(np.sqrt(np.mean(rel[mask]**2)));total=float(np.sum(bp));totalrel=total/float(truth["input_total_power_W"])-1;isolated=[q for q in metrics if q["kind"]=="isolated"];boundary=[q for q in metrics if q["kind"]=="FSR_boundary"];centroid_ok=all(q["FWHM_nm_including_0p01_output_bins"] is not None and abs(q["centroid_error_nm"])<=max(.002,.1*q["FWHM_nm_including_0p01_output_bins"]) for q in isolated);gates={"all_40000_bins_valid":bool(len(rows)==40000 and valid.all() and np.isfinite(p).all()),"continuum_rms_lt_2pct":crms<.02,"total_power_error_lt_1pct":abs(totalrel)<.01,"isolated_line_area_error_lt_2pct":max(abs(q["relative_area_error"]) for q in isolated)<.02,"boundary_line_area_error_lt_5pct":max(abs(q["relative_area_error"]) for q in boundary)<.05,"isolated_centroid_tolerance":centroid_ok};report={"status":"PASS_L2_SYNTHETIC_SPECTRAL_CLOSURE" if all(gates.values()) else "FAIL_OR_INCOMPLETE_L2_SYNTHETIC_SPECTRAL_CLOSURE","scope":"Synthetic radiometric closure with geometric slit/pupil and pixel integration; no wave PSF, detector measurement or full instrument 0.04 nm acceptance.","spectrum_tag":tag,"spectrum_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"valid_bins":int(valid.sum()),"bin_width_nm":.01,"recovered_input_equivalent_total_power_W":total,"prescribed_total_input_power_W":truth["input_total_power_W"],"relative_total_power_error":totalrel,"continuum_relative_error_rms":crms,"continuum_relative_error_max":float(np.max(np.abs(rel[mask]))),"continuum_bins":int(mask.sum()),"feature_bins_excluded":int(featuremask.sum()),"gates":gates,"feature_metrics":metrics}
 with (OUT/f"feature_metrics_{tag}.csv").open("w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for q in metrics for k in q)));w.writeheader();w.writerows(metrics)
 (OUT/f"validation_spectrum_{tag}.json").write_text(json.dumps(report,indent=2),encoding="utf-8");print(json.dumps(report,indent=2))
if __name__=="__main__":main()
