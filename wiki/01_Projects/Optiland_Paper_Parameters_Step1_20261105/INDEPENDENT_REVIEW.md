# Independent review code

Task: TASK_OPTILAND_PAPER_PARAMS_STEP1_20261105.

Run from repository root with standard-library Python. This code only reads the target CSV/JSON artifacts. It independently reconstructs the vector equation, source-to-hit direction, aperture clearance and order grid. No randomness or external dependencies. The source central wavelength of order 131 lies below the clipped 200 nm edge; the actual model records an explicit in-band midpoint sampling adjustment. The review checks lambda_sample_center_nm while retaining the original lambda_center_nm for provenance. The initial review run stopped at this schema distinction; it did not report a physical direction failure. Execution results follow below.

```python
import csv, json, math, hashlib
from pathlib import Path
root=Path.cwd()
base=root/'work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1'
src=root/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3'
def rows(name):
    with (base/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def minus(a,b):return [x-y for x,y in zip(a,b)]
a=math.radians(46);g=math.radians(7.5)
d=1e6/54.49
si=[-math.sin(a)*math.cos(g),math.sin(g),-math.cos(a)*math.cos(g)]
K=2*d*math.sin(a)*math.cos(g)
intervals=rows('order_intervals_used.csv')
by_m={int(r['order']):r for r in intervals}
assert sorted(by_m)==list(range(44,132))
ordered=sorted(intervals,key=lambda r:float(r['lambda_min_nm']))
gaps=[float(ordered[i+1]['lambda_min_nm'])-float(ordered[i]['lambda_max_nm']) for i in range(87)]
assert max(map(abs,gaps))<1e-10
assert float(ordered[0]['lambda_min_nm'])==200 and float(ordered[-1]['lambda_max_nm'])==600
for m,r in by_m.items():
    assert abs(float(r['lambda_min_nm'])-max(200,K/(m+.5)))<1e-8
    assert abs(float(r['lambda_max_nm'])-min(600,K/(m-.5)))<1e-8
native=rows('native_ray_traces.csv')
assert len(native)==88*3*25
pairs={};direction_res=[];plane_res=[];line_res=[];beta_res=[];eq_res=[];clearances=[]
meta=json.loads((base/'model_coordinate_mapping.json').read_text(encoding='utf-8'))
H=meta['optiland_to_design_rotation']
for r in native:
    m=int(r['order_m']);lam=float(r['wavelength_nm'])
    pair=(m,r['wavelength_role']);pairs[pair]=pairs.get(pair,0)+1
    assert abs(lam-float(by_m[m][{'low_edge':'lambda_min_nm','center':'lambda_sample_center_nm','high_edge':'lambda_max_nm'}[r['wavelength_role']]]))<1e-10
    s=[float(r['out_'+c+'_design']) for c in ['L','M','N']]
    expect=[si[0]+m*lam/d,si[1],0.]
    q=1-expect[0]**2-expect[1]**2
    assert q>0
    expect[2]=math.sqrt(q)
    assert all(math.isfinite(x) for x in s)
    assert abs(norm(s)-1)<1e-12 and s[2]>0
    direction_res.append(norm(minus(s,expect)))
    assert float(r['intensity'])>0
    assert r['valid']=='True'
    hit=[float(r['hit_'+c+'_design_mm']) for c in ['x','y','z']]
    plane_res.append(abs(hit[2]))
    source=[float(r['source_'+c+'_design_mm']) for c in ['x','y','z']]
    source_op=[sum(H[i][j]*source[i] for i in range(3)) for j in range(3)]
    assert math.hypot(*source_op[:2])<=12.5+1e-10
    assert abs(source_op[2]+20)<1e-10
    delta=minus(hit,source);length=dot(delta,si)
    assert length>0
    line_res.append(norm(minus(delta,[length*x for x in si])))
    clearances.append(min(25-abs(float(r['hit_x_local_mm'])),20-abs(float(r['hit_y_local_mm']))))
    beta=math.asin(s[0]/math.cos(g))
    beta_res.append(abs(math.degrees(beta)-float(r['beta_native_deg'])))
    beta_expected=math.degrees(math.asin(expect[0]/math.cos(g)))
    assert abs(float(r['beta_expected_deg'])-beta_expected)<1e-10
    eq_res.append(abs(d*math.cos(g)*(math.sin(a)+math.sin(beta))-m*lam))
assert len(pairs)==264 and set(pairs.values())=={25}
assert max(direction_res)<2e-10 and max(plane_res)<1e-10 and max(line_res)<1e-10
assert min(clearances)>0 and max(eq_res)<1e-8
grid=rows('all_propagating_order_grid.csv')
assert len(grid)==156*401
flag_errors=0
for r in grid:
    m=int(r['order_m']);lam=float(r['wavelength_nm'])
    q=1-(si[0]+m*lam/d)**2-si[1]**2
    flag_errors+=(r['propagating']=='True')!=(q>=-2e-14)
    band=by_m.get(m)
    selected=band is not None and float(band['lambda_min_nm'])-1e-10<=lam<=float(band['lambda_max_nm'])+1e-10
    flag_errors+=(r['selected_work_band']=='True')!=selected
assert flag_errors==0
# Exact full circular-pupil footprint envelope on an ideal plane.
# Each transverse pupil basis vector is projected onto z=0 along si.
B=[[H[i][j]-H[2][j]*si[i]/si[2] for j in range(2)] for i in range(3)]
full_half=[12.5*norm(row) for row in B[:2]]
full_margins=[25-full_half[0],20-full_half[1]]
assert min(full_margins)>0
control=json.loads((base/'builtin_interaction_control.json').read_text(encoding='utf-8'))
ext0=control['project_extension_m0_control']
assert ext0['direction_residual']<1e-12 and ext0['finite']
assert control['results'][0]['direction_residual']>1.99
model=json.loads((base/'optiland_native_step1_model.json').read_text(encoding='utf-8'))
surfaces=model['surface_group']['surfaces']
assert len(surfaces)==2 and surfaces[1]['geometry']['type']=='PlaneGrating'
assert all(x['material_post']['index']==1 for x in surfaces)
assert surfaces[1]['interaction_model']['type']=='ProjectReflectiveGratingInteraction'
manifest=json.loads((base/'manifest.json').read_text(encoding='utf-8'))
for entry in manifest['files']:
    artifact=base/entry['path']
    assert artifact.resolve().is_relative_to(base.resolve())
    assert artifact.stat().st_size==entry['bytes']
    assert hashlib.sha256(artifact.read_bytes()).hexdigest()==entry['sha256']
report={'status':'PASS','manifest_entries_verified':len(manifest['files']),'native_rows':len(native),'order_lambda_pairs':len(pairs),'work_orders':len(by_m),'grid_rows':len(grid),'grid_flag_errors':flag_errors,'max_vector_residual':max(direction_res),'max_plane_residual_mm':max(plane_res),'max_incident_line_residual_mm':max(line_res),'min_sampled_aperture_margin_mm':min(clearances),'max_scalar_equation_residual_nm':max(eq_res),'max_beta_csv_residual_deg':max(beta_res),'full_circular_pupil_footprint_width_xy_mm':[2*v for v in full_half],'full_pupil_margin_xy_mm':full_margins,'extension_m0_residual':ext0['direction_residual'],'default_m0_residual':control['results'][0]['direction_residual'],'ambient_index':1.0,'source_parameter_sha256':hashlib.sha256((src/'system_parameters_v3.json').read_bytes()).hexdigest(),'scope':'Independent CSV/geometry consistency; not throughput, PSF, or instrument resolution qualification.'}
print(json.dumps(report,indent=2))
```

## Executed result

L2 for the stated ideal geometry and n=1 ambient; not L3 system performance. The native default fails its mirror control; the explicit project extension passes. Full circular-pupil bounds below are analytical and differ from the sampled edge extrema. PNG was visually inspected; HTML has static checks only.

```json
{
  "status": "PASS",
  "manifest_entries_verified": 15,
  "native_rows": 6600,
  "order_lambda_pairs": 264,
  "work_orders": 88,
  "grid_rows": 62556,
  "grid_flag_errors": 0,
  "max_vector_residual": 1.2670655869532562e-15,
  "max_plane_residual_mm": 5.3506120560307336e-15,
  "max_incident_line_residual_mm": 5.043883840194739e-15,
  "min_sampled_aperture_margin_mm": 7.16769748819166,
  "max_scalar_equation_residual_nm": 1.4551915228366852e-11,
  "max_beta_csv_residual_deg": 0.0,
  "full_circular_pupil_footprint_width_xy_mm": [
    35.98891349064316,
    25.44501781418818
  ],
  "full_pupil_margin_xy_mm": [
    7.005543254678422,
    7.27749109290591
  ],
  "extension_m0_residual": 7.130536482749599e-16,
  "default_m0_residual": 2.0,
  "ambient_index": 1.0,
  "source_parameter_sha256": "7881efc569cdd46e239445ed59cf6804202060df555d8c54ef44bb01811dcb95",
  "scope": "Independent CSV/geometry consistency; not throughput, PSF, or instrument resolution qualification."
}
```

## Exact execution

From repository root in PowerShell:

```powershell
@'
from pathlib import Path
p=Path("wiki/01_Projects/Optiland_Paper_Parameters_Step1_20261105/INDEPENDENT_REVIEW.md")
s=p.read_text(encoding="utf-8")
code=s.split("```python\n",1)[1].split("\n```",1)[0]
exec(compile(code,"independent_review_code","exec"))
'@ | & work/06_environment/open_optics_validation_20261001/Scripts/python.exe -
```

Standard library only, no randomness, read-only inputs, JSON report on stdout. Source basis: frozen V3 equations and target CSV/JSON files, rather than the target analytic output columns. Final manifest covers 15 deliverables.
