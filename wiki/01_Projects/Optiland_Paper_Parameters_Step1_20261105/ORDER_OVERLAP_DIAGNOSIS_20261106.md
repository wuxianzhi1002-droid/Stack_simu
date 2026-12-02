# Step1 order-overlap diagnosis, 2026-11-06

Scope: user asks why a prism-free plot appears to show order separation. Read-only check of the delivered Step1, without changing model or running new native traces. Python standard library only; no random numbers. Run the Python block from repository root with work/06_environment/open_optics_validation_20261001/Scripts/python.exe. Inputs and hashes are reported below; output is stdout JSON.

```python
from pathlib import Path
import csv,json,math,hashlib
base=Path('work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1')
def load(name):
    with (base/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
rows=load('native_ray_traces.csv');intervals=load('order_intervals_used.csv')
vec=lambda r:[float(r['out_'+k+'_design']) for k in ['L','M','N']]
norm=lambda v:math.sqrt(sum(x*x for x in v))
diff=lambda a,b:[x-y for x,y in zip(a,b)]
beta=lambda v:math.degrees(math.atan2(v[0],v[2]))
gamma=lambda v:math.degrees(math.asin(v[1]/norm(v)))
centers={int(r['order_m']):r for r in rows if r['pupil_sample']=='center' and r['wavelength_role']=='center'}
reference=vec(centers[65]);coincident=[m for m,r in centers.items() if norm(diff(vec(r),reference))<1e-12]
examples=[{'m':m,'wavelength_nm':float(centers[m]['wavelength_nm']),'beta_deg':beta(vec(centers[m])),'gamma_deg':gamma(vec(centers[m]))} for m in [64,65,66,131]]
# Finite-pupil rays at the selected plotted example m=88 have the same direction.
bundle=[r for r in rows if r['order_m']=='88' and r['wavelength_role']=='center']
bundle_vec=vec(bundle[0]);max_bundle_direction_difference=max(norm(diff(vec(r),bundle_vec)) for r in bundle)
assert max_bundle_direction_difference<1e-12
M=[v[1] for v in map(vec,rows)]
# Explicit adjacent-order product degeneracy, using the frozen vector law.
p=json.loads((base/'frozen_parameters_used.json').read_text(encoding='utf-8'))['used']
si=p['source_direction_design'];d_nm=p['period_um']*1000
sout=lambda m,lam:[si[0]+m*lam/d_nm,si[1],math.sqrt(1-(si[0]+m*lam/d_nm)**2-si[1]**2)]
a=sout(65,400.);b=sout(66,65*400/66)
assert norm(diff(a,b))<1e-12
# Same wavelength across orders is genuinely dispersed in the main direction.
same_lambda=[{'m':m,'wavelength_nm':400.,'beta_deg':beta(sout(m,400.)),'gamma_deg':gamma(sout(m,400.))} for m in [64,65,66]]
report={'scope':'Existing Step1 only; read-only CSV and plotting-source diagnosis, no new Optiland run.','input_csv_sha256':hashlib.sha256((base/'native_ray_traces.csv').read_bytes()).hexdigest(),'native_ray_count':len(rows),'all_output_M_minmax':[min(M),max(M)],'all_output_gamma_deg_minmax':[min(map(gamma,map(vec,rows))),max(map(gamma,map(vec,rows)))],'coincident_center_orders':{'count':len(coincident),'min_m':min(coincident),'max_m':max(coincident),'tolerance_on_unit_vector':1e-12},'center_examples':examples,'m131_vs_m65_endpoint_spacing_at_equal_30mm_ray_length_mm':30*norm(diff(vec(centers[131]),reference)),'m88_plotted_pupil_rays':len(bundle),'m88_bundle_max_direction_difference':max_bundle_direction_difference,'overlap_example':{'m1':65,'lambda1_nm':400.,'m2':66,'lambda2_nm':65*400/66,'m_lambda_nm':26000.,'vector_difference':norm(diff(a,b)),'beta_deg':beta(a),'gamma_deg':gamma(a)},'same_wavelength_different_orders':same_lambda}
print(json.dumps(report,indent=2))
```

## Actual output

```json
{
  "scope": "Existing Step1 only; read-only CSV and plotting-source diagnosis, no new Optiland run.",
  "input_csv_sha256": "e92625f8c7fff6c1bc820af5b287b2ce8905b31367a1350c3e5b614500a60efa",
  "native_ray_count": 6600,
  "all_output_M_minmax": [
    0.1305261922200516,
    0.13052619222005177
  ],
  "all_output_gamma_deg_minmax": [
    7.500000000000003,
    7.500000000000012
  ],
  "coincident_center_orders": {
    "count": 87,
    "min_m": 44,
    "max_m": 130,
    "tolerance_on_unit_vector": 1e-12
  },
  "center_examples": [
    {
      "m": 64,
      "wavelength_nm": 409.0118305121459,
      "beta_deg": 45.999999999999986,
      "gamma_deg": 7.500000000000006
    },
    {
      "m": 65,
      "wavelength_nm": 402.719340811959,
      "beta_deg": 45.99999999999997,
      "gamma_deg": 7.500000000000011
    },
    {
      "m": 66,
      "wavelength_nm": 396.61753261783844,
      "beta_deg": 45.999999999999986,
      "gamma_deg": 7.500000000000006
    },
    {
      "m": 131,
      "wavelength_nm": 200.29408870795913,
      "beta_deg": 46.28071865622603,
      "gamma_deg": 7.500000000000009
    }
  ],
  "m131_vs_m65_endpoint_spacing_at_equal_30mm_ray_length_mm": 0.14572633090963083,
  "m88_plotted_pupil_rays": 25,
  "m88_bundle_max_direction_difference": 0.0,
  "overlap_example": {
    "m1": 65,
    "lambda1_nm": 400.0,
    "m2": 66,
    "lambda2_nm": 393.93939393939394,
    "m_lambda_nm": 26000.0,
    "vector_difference": 0.0,
    "beta_deg": 45.20442820201757,
    "gamma_deg": 7.499999999999999
  },
  "same_wavelength_different_orders": [
    {
      "m": 64,
      "wavelength_nm": 400.0,
      "beta_deg": 43.44367163743218,
      "gamma_deg": 7.499999999999999
    },
    {
      "m": 65,
      "wavelength_nm": 400.0,
      "beta_deg": 45.20442820201757,
      "gamma_deg": 7.499999999999999
    },
    {
      "m": 66,
      "wavelength_nm": 400.0,
      "beta_deg": 47.021475035419876,
      "gamma_deg": 7.499999999999999
    }
  ]
}
```

## Plot-source evidence and interpretation

- build_step1.py, plots(): chosenrows draws 25 pupil rays for m=88 at one wavelength. These are spatial samples of one finite beam, not 25 distinct orders.
- The 88 other 3D traces draw only each order assigned center wavelength. Native CSV shows orders44–130 centers coincide to numerical tolerance. Order131 uses a clipped in-band midpoint and therefore has a small main-dispersion offset.
- The right graph uses wavelength as the horizontal axis and beta as the vertical axis. Its disjoint wavelength segments are not spatially separated order traces on a detector.
- In design coordinates all outgoing rays have constant groove-direction component sin(7.5deg). The plane grating alone provides no independent wavelength-to-cross-dispersion coordinate for resolving equal-m-lambda degeneracy. Apparent global-axis offsets in a 3D perspective are not that separation.
- Selected work intervals do not physically filter other wavelengths/orders; they are a trace allocation. The model has no throughput/order-efficiency weights and no simultaneous broadband detector image.
- L2 consistency conclusion for this ideal model only. This diagnosis does not certify physical hardware, throughput, or cross-dispersed focal-plane separation.

Primary external reference: https://www.newport.com.cn/n/diffraction-orders (equal m*lambda orders overlap); https://www.thorlabs.com/catalogpages/V21/882.PDF (echelle order sorting with a second grating or prism).
