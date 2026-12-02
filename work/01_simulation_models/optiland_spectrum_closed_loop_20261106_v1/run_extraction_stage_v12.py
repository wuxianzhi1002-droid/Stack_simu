"""Build sparse 2D pixel-to-wavelength transfer, flat response and blind recovery."""
import csv,json,time,hashlib
from pathlib import Path
import numpy as np
from extract_spectrum_v7 import build_sparse_transfer,extract_flat_response,extract_spectrum
OUT=Path(__file__).resolve().parent;FRAME_TAG="phys_v2step002g64";CALTAG="phys_v2step001_geometryonly";TAG=FRAME_TAG+"_geometryonly_finalv12"
def main():
 t0=time.time(); settings={"pixel_count":2048,"pixel_pitch_mm":.0135,"lambda_min_nm":200.,"delta_lambda_nm":.01,"n_lambda_bins":40000,"science_exposure_s":.1,"flat_exposure_s":.1,"flat_W_per_nm":1e-12,"minimum_response_e_per_J":0.,"dark_e_per_pixel_s":.02,"read_noise_e_rms":3.,"wavelength_solution_path":str(OUT/"wavelength_solution.json")}
 z=np.load(OUT/f"extraction_calibration_{CALTAG}.npz"); owner=z["order_owner"];cal,stats=build_sparse_transfer(OUT/f"extraction_calibration_{CALTAG}.npz",settings);sc=np.load(OUT/f"science_ccd_frame_{FRAME_TAG}.npz")["expected_electrons"];flat=np.load(OUT/f"flat_ccd_frame_{FRAME_TAG}.npz")["expected_electrons"]
 flatresp=extract_flat_response(flat,cal,settings);recovered=extract_spectrum(sc,cal,flatresp,settings)
 np.savez_compressed(OUT/f"pixel_bin_transfer_{TAG}.npz",pixel_id=cal["pixel_id"],order_row=cal["order_row"],bin_id=cal["bin_id"],fraction=cal["fraction"],orders=cal["orders"],underflow_fraction=cal["underflow_fraction"],overflow_fraction=cal["overflow_fraction"],inrange_fraction=cal["inrange_fraction"])
 edges=settings["lambda_min_nm"]+np.arange(settings["n_lambda_bins"]+1)*settings["delta_lambda_nm"];centers=(edges[:-1]+edges[1:])/2;counts=recovered["science_counts_total"];fc=flatresp["flat_counts_total"];R=flatresp["response_e_per_J"];valid=recovered["valid"];P=recovered["power_W_per_nm"];sigma=np.full_like(P,np.nan);ok=valid&(counts>0)&(fc>0);sigma[ok]=np.abs(P[ok])*np.sqrt(recovered["science_variance_total"][ok]/counts[ok]**2+flatresp["variance_electrons_total"][ok]/fc[ok]**2)
 rows=[];fr=[]
 for i,x in enumerate(centers):
  flag="OK" if valid[i] else "NO_FLAT_RESPONSE"
  rows.append({"lambda_nm":x,"bin_lo_nm":edges[i],"bin_hi_nm":edges[i+1],"delta_lambda_nm":settings["delta_lambda_nm"],"science_electrons":counts[i],"flat_electrons":fc[i],"response_e_per_J":R[i],"power_W_per_nm":P[i],"power_bin_W":recovered["power_bin_W"][i],"uncertainty_detector_noise_approx_W_per_nm":sigma[i],"flags":flag})
  fr.append({"lambda_nm":x,"bin_lo_nm":edges[i],"bin_hi_nm":edges[i+1],"delta_lambda_nm":settings["delta_lambda_nm"],"flat_electrons":fc[i],"response_e_per_J":R[i],"valid":bool(flatresp["valid"][i])})
 for path,data in [(OUT/f"recovered_spectrum_{TAG}.csv",rows),(OUT/f"flat_response_{TAG}.csv",fr)]:
  with path.open("w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
 np.savez_compressed(OUT/f"recovered_order_contributions_{TAG}.npz",orders=cal["orders"],bin_edges_nm=edges,science_electrons_by_order=recovered["science_counts_by_order"],flat_electrons_by_order=flatresp["flat_counts_by_order"])
 order_summary=[]
 for j,m in enumerate(cal["orders"]):order_summary.append({"order_m":int(m),"science_electrons_rebinned":float(recovered["science_counts_by_order"][j].sum()),"flat_electrons_rebinned":float(flatresp["flat_counts_by_order"][j].sum()),"bins_with_flat_response":int(np.count_nonzero(flatresp["flat_counts_by_order"][j]))})
 summary={"status":"BLIND_FLUX_CONSERVING_EXTRACTION_FINAL","frame_tag":FRAME_TAG,"calibration_tag":CALTAG,"extractor_interface":"extract_spectrum(science_electrons, calibration, independently_extracted_flat_response, settings); no truth spectrum, science labels or ray wavelength tags passed","settings":settings,"transfer":stats,"unique_owned_pixels":int(np.count_nonzero(owner>=0)),"science_input_e":float(sc.sum()),"flat_input_e":float(flat.sum()),"science_rebinned_inrange_e":float(recovered["science_counts_total"].sum()),"science_underflow_e":recovered["underflow_e"],"science_overflow_e":recovered["overflow_e"],"flat_rebinned_inrange_e":float(flatresp["flat_counts_total"].sum()),"flat_underflow_e":flatresp["underflow_e"],"flat_overflow_e":flatresp["overflow_e"],"recovered_valid_bins":int(np.count_nonzero(valid)),"recovered_invalid_bins":int(np.count_nonzero(~valid)),"recovered_total_power_W":float(np.nansum(recovered["power_bin_W"])),"uncertainty_method":"Per-output-bin variance first merges each pixel-bin fraction across triangles, then sums merged_fraction^2*(max(signal_e,0)+dark_e+read_noise_e_rms^2); science and flat ratio errors propagated independently. Cross-bin resampling covariance is ignored.","elapsed_s":time.time()-t0,"order_summary":order_summary}
 (OUT/f"extraction_summary_{TAG}.json").write_text(json.dumps(summary,indent=2),encoding="utf-8");print(json.dumps({k:v for k,v in summary.items() if k!="order_summary"},indent=2))
if __name__=="__main__":main()
