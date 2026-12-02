from pathlib import Path
import hashlib,json,datetime
base=Path(r'work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/supplement_v1')
text='''# Efficiency formula erratum v1

Task: `TASK_OPTILAND_THREE_ROUTES_20261114_01_A`. This erratum corrects only the efficiency-factor notation in `route_A_supplement_v1.md`. The original supplement and its manifest are preserved unchanged. No new trace or numerical calculation was performed.

## Complete single-ray throughput chain

For a single ray of wavelength `lambda`, echelle order `m`, cross-grating order `q`, incidence angle and polarization, the physical throughput from the complete full-NA source reference to the detector can be written as

```text
eta_ray(lambda,m,q) = eta_geo,in
                    * R_col(lambda, AOI, pol)
                    * eta_echelle,m(lambda, AOI, pol)
                    * T_entry(lambda, AOI, pol)
                    * T_bulk(lambda, L_ray)
                    * T_exit(lambda, AOI, pol)
                    * eta_cross,q(lambda, AOI, pol)
                    * eta_port(q, lambda)
                    * R_camera(lambda, AOI, pol)
                    * QE(lambda)
```

Definitions and accounting rules:

- `eta_geo,in` is the geometric input acceptance relative to the complete source NA. It counts rays accepted by the entrance geometry and must be kept distinct from reflective/transmissive coating efficiency.
- `R_col` is the entrance OAP coating reflectance. It must be supplied for the actual coating, AOI, polarization and wavelength. It must not be hidden inside `eta_geo,in` and then multiplied a second time.
- `eta_echelle,m` and `eta_cross,q` are the efficiencies into the specified echelle and cross-grating diffraction orders, not geometric survival weights. They require actual groove/profile, AOI, polarization and spectral data.
- `T_entry` and `T_exit` are the CaF2 entrance/exit interface factors. They may include Fresnel transmission and/or the actual surface-coating transmission, with a single documented convention.
- `T_bulk(lambda,L_ray) = exp[-alpha(lambda) * L_ray]`. Here `L_ray` is the actual geometric distance travelled inside the prism along that ray. It is not `n(lambda)*L_ray`; refractive index times length is optical path length, not the physical absorption path used in Beer-Lambert attenuation.
- `T_entry`/`T_exit` account only for the interfaces and their coatings. `T_bulk` accounts only for volume absorption. Do not include the same absorption loss in both interface factors and `T_bulk`.
- `eta_port` is the selected branch's sorter/relay transmission. If it also represents finite-port geometric acceptance, document that convention and do not separately apply that same aperture/obstruction loss again.
- `R_camera` and `QE` require actual mirror-coating and detector-response data.

All factors are wavelength-, field-, angle- and possibly ray-dependent. For a ray bundle, combine them with the source ray weights and retain the complete-source denominator:

```text
eta_system = sum_i(w_i,fullNA * G_i * eta_optical,i) / sum_i(w_i,fullNA)
```

`G_i` is the full geometric survival indicator/weight through the finite system; `eta_optical,i` is the product of physical optical factors above. Do not renormalize the denominator after losses.

## Avoiding double counting with the existing geometry ledger

The existing d25 q=+1 native CCD fractions are already normalized to the full-NA source and include entrance acceptance plus downstream finite-aperture, obstruction and CCD acceptance for that geometry. Therefore, when starting with `weight_at_CCD / fullNA_source_weight`, do **not** multiply `eta_geo,in` again. Likewise, do not reapply any aperture/obstruction mask already represented in the saved ray weights.

If a component budget is needed, split the existing geometric fraction as

```text
eta_geo,CCD/fullNA = eta_geo,in * eta_geo,post|in
```

where `eta_geo,post|in` is the conditional downstream geometric survival given entrance acceptance. For the d25 q=+1 band averages, the existing ledger gives approximate pairs `(eta_geo,in, eta_geo,CCD/fullNA)` by fiber:

| Fiber | eta_geo,in | Existing CCD/full-NA geometry fraction | Conditional downstream geometry eta_geo,post|in |
|---|---:|---:|---:|
| 1 | 0.537649 | 0.394570 | 0.733879 |
| 2 | 0.537151 | 0.409305 | 0.761991 |
| 3 | 0.536430 | 0.434916 | 0.810761 |
| 4 | 0.535486 | 0.464276 | 0.867019 |
| 5 | 0.534320 | 0.484255 | 0.906301 |

These are geometric factors only. The saved native geometry weights do not establish actual coating, groove-efficiency, bulk-absorption or detector-QE losses. If `eta_geo,post|in` is applied as a separate factor, remove the same downstream finite-aperture/obstruction acceptance already included in `eta_port` or other component factors.

## Unknowns and evidence boundary

For this candidate, actual `R_col`, echelle-order efficiency, CaF2 interface transmission, `alpha(lambda)` for the actual CaF2 grade and path, cross-grating q efficiency, port transmission, camera reflectance and CCD QE remain unspecified. Keep each unknown in `[0,1]` until supported by actual product measurements/specifications or a suitably validated coating/material model. In particular, do not extrapolate UV transmission to 200 nm from a visible-band specification, and do not assume 100% grating efficiency or zero bulk absorption.

The existing geometry-only result remains unchanged. This correction changes the efficiency bookkeeping formula only; it does not alter the A1 alias result, A4 resolution status, any raw file, earlier report, or earlier manifest.
'''
out=base/'efficiency_formula_erratum_v1.md'; out.write_text(text,encoding='utf-8')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
orig=base/'route_A_supplement_v1.md'; manifest={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01_A','version':'efficiency_formula_erratum_v1','created_date':'2026-11-16','scope':'single-file formula correction only; does not replace earlier supplement or manifest','files':[{'path':out.name,'bytes':out.stat().st_size,'sha256':sha(out)},{'path':'route_A_supplement_v1.md (preserved reference)','bytes':orig.stat().st_size,'sha256':sha(orig)}],'checks':{'no_trace_or_numerical_recalculation':True,'original_supplement_unmodified_by_this_script':True,'unknown_efficiency_terms_kept_unassumed':True}}
mp=base/'efficiency_formula_erratum_manifest_v1.json'; mp.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
assert sha(out)==manifest['files'][0]['sha256'] and sha(orig)==manifest['files'][1]['sha256']
print(json.dumps({'erratum':str(out),'manifest':str(mp),'erratum_sha256':sha(out),'reference_sha256':sha(orig)},indent=2))
