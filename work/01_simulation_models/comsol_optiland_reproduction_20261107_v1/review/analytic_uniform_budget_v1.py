"""Analytic full-band budget for the frozen synthetic uniform source."""
from pathlib import Path
import json, math
p=Path(__file__).resolve().parent
root=p.parents[3]
cfg=json.loads((root/"work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/final_config.json").read_text(encoding="utf-8"))
lo,hi=cfg["source"]["lambda_range_nm"]
S=cfg["source"]["constant_S0_W_per_nm"]; d=cfg["detector"]
assert (lo,hi)==(200.,600.)
assert cfg["synthetic_response"]["eta_lambda"]=="0.25*(1+0.20*cos(2*pi*(lambda_nm-200)/400))"
# Integral cos = 0 and integral lambda*cos = 0 over this complete period.
h=6.62607015e-34;c=299792458.;qe=cfg["synthetic_response"]["QE"]
power=S*(hi-lo); detected=.25*power
ne=d["exposure_s"]*qe*S*.25*((hi*hi-lo*lo)/2)*1e-9/(h*c)
pixels=math.prod(d["pixels"]);dark=pixels*d["dark_e_per_pixel_s"]*d["exposure_s"]
cases=[]
for scale in [0.,.5,1.,2.]:
 cases.append({"source_scale":scale,"input_W":scale*power,"detector_W_before_geometric_loss":scale*detected,
               "photoelectrons_before_geometric_loss":scale*ne,"dark_e_all_pixels":dark,
               "sum_ADU_all_pixels_before_geometric_loss":pixels*d["bias_ADU"]+(scale*ne+dark)/d["gain_e_per_ADU"]})
report={"task_id":"TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01","status":"ANALYTIC_EXPECTATIONS_ONLY",
"scope":"Exact continuum integrals for frozen eta over a complete period, no extra optical loss. Not COMSOL/CCD results or passed throughput tests.",
"input_W":power,"detector_W_before_geometric_loss":detected,"expected_photoelectrons_before_geometric_loss":ne,"cases":cases}
out=p/"analytic_uniform_budget_v1.json"
if out.exists():raise FileExistsError(str(out))
out.write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
