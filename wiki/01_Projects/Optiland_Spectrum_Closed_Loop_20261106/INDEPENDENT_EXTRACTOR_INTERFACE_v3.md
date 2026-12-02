# 最终v7盲提取接口和光子守恒审查

保留历史审查，只读读取执行端实际文件；项目Python环境，仓库根目录运行。

```python
from pathlib import Path
import json,hashlib,sys,importlib.util,csv
import numpy as np
sys.dont_write_bytecode=True
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';tag='phys_v2step002g64_geometryonly_finalv12';summary=json.loads((folder/f'extraction_summary_{tag}.json').read_text(encoding='utf-8'));settings=summary['settings'];z=np.load(folder/f'pixel_bin_transfer_{tag}.npz');cal={k:z[k] for k in z.files};owner=np.load(folder/'extraction_calibration_phys_v2step001_geometryonly.npz')['order_owner'];cal['owner']=owner
sc=np.load(folder/'science_ccd_frame_phys_v2step002g64.npz')['expected_electrons'];flat=np.load(folder/'flat_ccd_frame_phys_v2step002g64.npz')['expected_electrons'];source=folder/'extract_spectrum_v7.py'
forbidden_reads=[]
def audit(event,args):
 if event=='open' and args and isinstance(args[0],(str,bytes)):
  name=str(args[0]).lower()
  if any(t in name for t in ['truth_lines','input_spectrum','native_anchors','native_trace_reconstruction','interpolation_native_holdout']):
   forbidden_reads.append(name);raise RuntimeError('Extractor attempted forbidden science/truth/raw-ray access: '+name)
sys.addaudithook(audit)
spec=importlib.util.spec_from_file_location('review_blind_extractor',source);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
fr=mod.extract_flat_response(flat,cal,settings);base=mod.extract_spectrum(sc,cal,fr,settings);ref=base['power_W_per_nm'];valid=base['valid'];scale=float(np.nanmax(abs(ref)));checks=[]
for alpha in [0.,.5,2.]:
 out=mod.extract_spectrum(sc*alpha,cal,fr,settings);error=float(np.nanmax(abs(out['power_W_per_nm'][valid]-alpha*ref[valid]))/scale);assert error<2e-12
 checks.append({'input_photoelectron_scale':alpha,'relative_spectrum_linearity_error':error,'recovered_total_power_W':float(np.nansum(out['power_bin_W']))})
assert not forbidden_reads
csvrows=list(csv.DictReader((folder/f'recovered_spectrum_{tag}.csv').open(encoding='utf-8-sig')));saved=np.array([float(r['power_W_per_nm']) for r in csvrows]);assert np.nanmax(abs(saved-ref))/scale<1e-14
pix=cal['pixel_id'].astype(np.int64);frac=cal['fraction'].astype(float);row=cal['order_row'].astype(int);orders=cal['orders'];assert np.all(frac>=0) and np.isfinite(frac).all() and np.all(orders[row]==owner.ravel()[pix])
mass=np.bincount(pix,weights=frac,minlength=2048**2);occupied=owner.ravel()>=0;total=mass+cal['underflow_fraction']+cal['overflow_fraction'];max_mass_err=float(np.max(abs(total[occupied]-1)));assert max_mass_err<2e-12
assert mass.max()<=1+2e-12
account={}
for name,frame,res in [('science',sc,base),('flat',flat,fr)]:
 counts=res['science_counts_total'] if name=='science' else res['flat_counts_total'];outside=float(frame.ravel()[~occupied].sum());ne=float(frame.sum());residual=float(counts.sum()+res['underflow_e']+res['overflow_e']+outside-ne);assert abs(residual)/ne<1e-8
 account[name]={'input_electrons':ne,'outside_calibration_mask_electrons':outside,'rebinned_electrons':float(counts.sum()),'underflow_electrons':res['underflow_e'],'overflow_electrons':res['overflow_e'],'relative_accounting_residual':residual/ne}
metadata_error=float(np.max(abs(mass-cal['inrange_fraction'])));assert metadata_error<2e-12;report={'status':'BLIND_EXTRACTOR_INTERFACE_AND_PHOTON_CONSERVATION_PASS','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'spectrum_reproduced_from_CCD_and_calibration_only':True,'forbidden_truth_or_raw_ray_file_reads':forbidden_reads,'linearity_checks':checks,'transfer_nonzeros':len(pix),'fixed_geometry_owned_pixels':int(occupied.sum()),'max_per_pixel_total_fraction_residual_float64':max_mass_err,'photon_accounting':account,'saved_inrange_fraction_metadata_max_error':metadata_error,'inrange_metadata_validated':True,'scope':'Actual core extractor import/function calls never load science truth or ray tags; zero/half/double input tests keep the same independent calibration. CSV is exactly reproduced from CCD arrays and fixed calibration. This numerical interface test is separate from spectral metric/physical validity.'}
print(json.dumps(report,ensure_ascii=False,indent=2))

```

## 实际执行输出

```json
{
  "status": "BLIND_EXTRACTOR_INTERFACE_AND_PHOTON_CONSERVATION_PASS",
  "source_sha256": "a66ffa885cfaef9c84fc928a28e85e04aee0d0d8b11c64e72558081b245e7b9f",
  "spectrum_reproduced_from_CCD_and_calibration_only": true,
  "forbidden_truth_or_raw_ray_file_reads": [],
  "linearity_checks": [
    {
      "input_photoelectron_scale": 0.0,
      "relative_spectrum_linearity_error": 0.0,
      "recovered_total_power_W": 0.0
    },
    {
      "input_photoelectron_scale": 0.5,
      "relative_spectrum_linearity_error": 0.0,
      "recovered_total_power_W": 2.4036615222207506e-10
    },
    {
      "input_photoelectron_scale": 2.0,
      "relative_spectrum_linearity_error": 0.0,
      "recovered_total_power_W": 9.614646088883002e-10
    }
  ],
  "transfer_nonzeros": 753404,
  "fixed_geometry_owned_pixels": 413986,
  "max_per_pixel_total_fraction_residual_float64": 1.1102230246251565e-16,
  "photon_accounting": {
    "science": {
      "input_electrons": 20420396.134785205,
      "outside_calibration_mask_electrons": 0.0,
      "rebinned_electrons": 20419676.68365811,
      "underflow_electrons": 32.23988455227904,
      "overflow_electrons": 687.2112425414139,
      "relative_accounting_residual": 0.0
    },
    "flat": {
      "input_electrons": 16109173.016136575,
      "outside_calibration_mask_electrons": 0.0,
      "rebinned_electrons": 16108537.573266394,
      "underflow_electrons": 37.9277784818668,
      "overflow_electrons": 597.5150917001158,
      "relative_accounting_residual": 1.1562636687588765e-16
    }
  },
  "saved_inrange_fraction_metadata_max_error": 0.0,
  "inrange_metadata_validated": true,
  "scope": "Actual core extractor import/function calls never load science truth or ray tags; zero/half/double input tests keep the same independent calibration. CSV is exactly reproduced from CCD arrays and fixed calibration. This numerical interface test is separate from spectral metric/physical validity."
}
```
