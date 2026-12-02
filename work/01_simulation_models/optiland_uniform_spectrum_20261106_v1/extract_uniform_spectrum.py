"""Blindly extract a uniform-source science CCD with frozen geometry and independent flat."""
import csv,json,time,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
OLD=ROOT/"work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1"
sys.path.insert(0,str(OLD))
from extract_spectrum_v7 import extract_flat_response,extract_spectrum
OUT=Path(__file__).resolve().parent
TRANSFER=OLD/"pixel_bin_transfer_phys_v2step002g64_geometryonly_finalv12.npz"
CAL=OLD/"extraction_calibration_phys_v2step001_geometryonly.npz"
WAVESOL=OLD/"wavelength_solution.json"
FLAT=OLD/"flat_ccd_frame_phys_v2step002g64.npz"
SETTINGS={"pixel_count":2048,"pixel_pitch_mm":.0135,"lambda_min_nm":200.,"delta_lambda_nm":.01,"n_lambda_bins":40000,"science_exposure_s":.1,"flat_exposure_s":.1,"flat_W_per_nm":1e-12,"minimum_response_e_per_J":0.,"dark_e_per_pixel_s":.02,"read_noise_e_rms":3.,"wavelength_solution_path":str(WAVESOL)}
def main():
    t0=time.time();tz=np.load(TRANSFER);cal={k:tz[k] for k in tz.files};cal["owner"]=np.load(CAL)["order_owner"]
    flat=np.load(FLAT)["expected_electrons"]
    flatresp=extract_flat_response(flat,cal,SETTINGS)
    flatresp_csv=[]
    dl=SETTINGS["delta_lambda_nm"];centers=SETTINGS["lambda_min_nm"]+(np.arange(SETTINGS["n_lambda_bins"])+.5)*dl
    for tag in ["step005","step0025"]:
        fram=np.load(OUT/f"science_ccd_uniform_{tag}.npz");sc=fram["expected_electrons"]
        rec=extract_spectrum(sc,cal,flatresp,SETTINGS)
        sig=np.full_like(rec["power_W_per_nm"],np.nan);counts=rec["science_counts_total"];fc=flatresp["flat_counts_total"];ok=rec["valid"]&(counts>0)&(fc>0)
        sig[ok]=np.abs(rec["power_W_per_nm"][ok])*np.sqrt(rec["science_variance_total"][ok]/counts[ok]**2+flatresp["variance_electrons_total"][ok]/fc[ok]**2)
        rows=[]
        for i,x in enumerate(centers):
            rows.append({"lambda_nm":x,"bin_lo_nm":x-dl/2,"bin_hi_nm":x+dl/2,"delta_lambda_nm":dl,"science_electrons":counts[i],"flat_electrons":fc[i],"response_e_per_J":flatresp["response_e_per_J"][i],"power_W_per_nm":rec["power_W_per_nm"][i],"power_bin_W":rec["power_bin_W"][i],"uncertainty_detector_noise_approx_W_per_nm":sig[i],"flags":"OK" if rec["valid"][i] else "NO_FLAT_RESPONSE"})
        with (OUT/f"recovered_uniform_{tag}.csv").open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        summary={"status":"BLIND_EXTRACTION_COMPLETE","tag":tag,"frame":f"science_ccd_uniform_{tag}.npz","extractor_source":"frozen old extract_spectrum_v7.py","extractor_sha256":__import__('hashlib').sha256((OLD/"extract_spectrum_v7.py").read_bytes()).hexdigest(),"extractor_interface":"extract_spectrum(science_electrons, calibration, independently_extracted_flat_response, settings); no S0/truth/ray wavelength tags passed","settings":SETTINGS,"valid_bins":int(rec["valid"].sum()),"invalid_bins":int((~rec["valid"]).sum()),"science_electrons_input":float(sc.sum()),"science_inrange_electrons":float(counts.sum()),"science_underflow_electrons":rec["underflow_e"],"science_overflow_electrons":rec["overflow_e"],"flat_electrons_input":float(flat.sum()),"transfer_nonzeros":int(len(cal["pixel_id"])),"total_recovered_power_W":float(np.nansum(rec["power_bin_W"])),"elapsed_s":time.time()-t0,"uncertainty_method":"Per-bin independent science/flat detector-noise propagation from frozen extractor; adjacent-bin covariance omitted."}
        (OUT/f"extraction_uniform_{tag}.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
        print(json.dumps(summary,indent=2),flush=True)
    with (OUT/"flat_response_reused_uniform.csv").open("w",encoding="utf-8-sig",newline="") as f:
        fields=["lambda_nm","flat_electrons","response_e_per_J","valid"]
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for i,x in enumerate(centers):w.writerow({"lambda_nm":x,"flat_electrons":flatresp["flat_counts_total"][i],"response_e_per_J":flatresp["response_e_per_J"][i],"valid":bool(flatresp["valid"][i])})
if __name__=="__main__":main()
