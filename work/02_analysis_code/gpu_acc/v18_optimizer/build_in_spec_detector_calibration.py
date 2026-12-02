"""Build 10x16 detector-in-spec calibration frames for V18."""
from __future__ import annotations
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from v13_optimizer.build_multiframe_detector_dataset import make_frame

START_NM, STOP_NM, POINTS = 200.0, 600.0, 20001
GROUPS, FRAMES = 10, 16


def scalar(data,key,default=None):
    return np.asarray(data[key]).item() if key in data else default


def sha256(path:Path)->str:
    digest=hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda:handle.read(1024*1024),b""):
            digest.update(block)
    return digest.hexdigest()


def build_group(source:Path,output:Path,group_index:int):
    with np.load(source,allow_pickle=False) as data:
        config=json.loads(str(scalar(data,"config_json","{}")))
        axis=np.asarray(data["reported_wavelengths_nm"],dtype=np.float64)
        if axis.shape!=(POINTS,) or axis[0]!=START_NM or axis[-1]!=STOP_NM:
            raise RuntimeError(f"bad V18 calibration axis: {source.name}")
        if str(scalar(data,"generator_version"))!="main_v15" or str(scalar(data,"noise_case"))!="detector_in_spec":
            raise RuntimeError(f"bad V18 calibration source: {source.name}")
        settings=config["SPECTROMETER"]
        expected_sample=np.asarray(data["expected_photoelectrons_sample"],dtype=np.float64)
        expected_reference=np.asarray(data["expected_photoelectrons_reference"],dtype=np.float64)
        prnu=np.asarray(data["pixel_response_error_rel"],dtype=np.float64)
        multiplier=float(scalar(data,"detector_noise_multiplier"))
        seeds=np.asarray([202609070000+group_index*1000+i for i in range(FRAMES)],dtype=np.int64)
        frames=[];samples=[];references=[];darks=[];audits=[]
        for seed in seeds:
            frame,sample,reference,dark,audit=make_frame(expected_sample,expected_reference,prnu,multiplier,settings,int(seed))
            frames.append(frame);samples.append(sample);references.append(reference);darks.append(dark);audits.append(audit)
        copied={key:np.asarray(data[key]) for key in data.files}
    frames=np.asarray(frames,dtype=np.float64)
    copied.update({
        "spectrum_measured":frames[0],"spectra_measured":frames,"spectrum_single":frames[0],"spectrum_average":np.mean(frames,axis=0),
        "multiframe_count":np.asarray(FRAMES,dtype=np.int32),"multiframe_seeds":seeds,
        "multiframe_adc_counts_sample":np.asarray(samples),"multiframe_adc_counts_reference":np.asarray(references),"multiframe_adc_counts_dark":np.asarray(darks),
        "multiframe_audit_json":np.asarray(json.dumps(audits,sort_keys=True)),
        "multiframe_provenance":np.asarray("V18 detector_in_spec frames resampled from main_v15 StackRT expected-electron arrays"),
        "multiframe_source_filename":np.asarray(source.name),"multiframe_source_sha256":np.asarray(sha256(source)),
    })
    target=output/f"multiframe_g{group_index:02d}_{source.name}"
    np.savez_compressed(target,**copied)
    return {"group_index":group_index,"source":source.name,"source_sha256":sha256(source),"output":target.name,"output_sha256":sha256(target),"frame_count":FRAMES,"seeds":seeds.tolist(),"detector_noise_multiplier":multiplier}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir",type=Path,required=True);parser.add_argument("--output-dir",type=Path,required=True)
    args=parser.parse_args()
    sources=sorted(args.input_dir.resolve().glob("static_spectrum_detector_in_spec_r*.npz"))
    if len(sources)!=GROUPS: raise RuntimeError(f"expected {GROUPS} detector_in_spec sources, got {len(sources)}")
    output=args.output_dir.resolve();output.mkdir(parents=True,exist_ok=False)
    groups=[build_group(source,output,i) for i,source in enumerate(sources)]
    manifest={
        "version":"v18_detector_in_spec_calibration_10x16","created_utc":datetime.now(timezone.utc).isoformat(),
        "overall":"PASS","noise_case":"detector_in_spec","wavelength_nm":[START_NM,STOP_NM],"sampling_nm":0.02,"wavelength_points":POINTS,
        "group_count":GROUPS,"frames_per_group":FRAMES,"groups":groups,
        "shared_state":"StackRT optical state and fixed pixel-response nonuniformity",
        "resampled_state":"shot, read, and dark noise","covariance_model":"pooled within-group diagonal wavelength covariance",
    }
    (output/"multiframe_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"overall":"PASS","output":str(output),"groups":GROUPS,"frames":FRAMES},indent=2))

if __name__=="__main__":main()
