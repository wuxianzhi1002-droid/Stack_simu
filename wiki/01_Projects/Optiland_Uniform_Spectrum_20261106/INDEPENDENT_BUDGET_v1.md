# 均匀输入独立解析预算

项目Python环境，在仓库根目录执行；不写执行端，不产生伪造科学CCD。

```python
from pathlib import Path
import json,hashlib,csv
import numpy as np
from scipy.integrate import quad
repo=Path.cwd();old=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';P=4.807323954473517e-10;S0=P/400.;h=6.62607015e-34;c=299792458.;qe=.8;t=.1
eta=lambda w:.25*(1+.2*np.cos(2*np.pi*(w-200)/400))
pdet=quad(lambda w:S0*eta(w),200,600,epsabs=1e-24,epsrel=1e-12)[0];ne=quad(lambda w:t*qe*S0*eta(w)*(w*1e-9)/(h*c),200,600,epsabs=1e-7,epsrel=1e-12)[0]
assert abs(pdet/(.25*P)-1)<1e-12;assert abs(ne/(t*qe*pdet*400e-9/(h*c))-1)<1e-12
z=np.load(old/'flat_ccd_frame_phys_v2step002g64.npz');flat_p=float(z['pixel_power_W'].sum());flat_e=float(z['expected_electrons'].sum());ratio=S0/1e-12
report={'status':'INDEPENDENT_ANALYTIC_UNIFORM_SOURCE_BUDGET','input_range_nm':[200.,600.],'input_power_W':P,'constant_input_power_density_W_per_nm':S0,'input_power_per_0p01nm_bin_W':S0*.01,'line_count':0,'detector_power_before_geometric_loss_W':pdet,'expected_photoelectrons_before_geometric_loss':ne,'same_grid_uniform_to_flat_proportionality':ratio,'same_grid_scaled_old_flat_pixel_power_W':flat_p*ratio,'same_grid_scaled_old_flat_electrons':flat_e*ratio,'raw_photoelectrons_for_0p01nm_near_200nm_before_geometric_loss':t*qe*S0*eta(200)*200e-9/(h*c)*.01,'raw_photoelectrons_for_0p01nm_near_600nm_before_geometric_loss':t*qe*S0*eta(600)*600e-9/(h*c)*.01,'old_manifest_sha256':hashlib.sha256((old/'final_manifest.json').read_bytes()).hexdigest(),'scope':'Analytic radiometric and per-wavelength photon accounting benchmark, not a newly simulated CCD. Same-grid proportionality is an algebraic control only. Fine science CCD must be rendered independently and compared to the frozen flat. Raw counts depend on eta and photon energy, while calibrated optical W/nm should be constant.'}
print(json.dumps(report,indent=2))

```

## 实际执行输出

```json
{
  "status": "INDEPENDENT_ANALYTIC_UNIFORM_SOURCE_BUDGET",
  "input_range_nm": [
    200.0,
    600.0
  ],
  "input_power_W": 4.807323954473517e-10,
  "constant_input_power_density_W_per_nm": 1.2018309886183792e-12,
  "input_power_per_0p01nm_bin_W": 1.2018309886183793e-14,
  "line_count": 0,
  "detector_power_before_geometric_loss_W": 1.201830988618379e-10,
  "expected_photoelectrons_before_geometric_loss": 19360503.331808057,
  "same_grid_uniform_to_flat_proportionality": 1.2018309886183791,
  "same_grid_scaled_old_flat_pixel_power_W": 1.2018309886183693e-10,
  "same_grid_scaled_old_flat_electrons": 19360503.331807937,
  "raw_photoelectrons_for_0p01nm_near_200nm_before_geometric_loss": 290.4075499771208,
  "raw_photoelectrons_for_0p01nm_near_600nm_before_geometric_loss": 871.2226499313625,
  "old_manifest_sha256": "39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6",
  "scope": "Analytic radiometric and per-wavelength photon accounting benchmark, not a newly simulated CCD. Same-grid proportionality is an algebraic control only. Fine science CCD must be rendered independently and compared to the frozen flat. Raw counts depend on eta and photon energy, while calibrated optical W/nm should be constant."
}
```
