# Independent prism reference

New comparison for the requested prism stage; not a repeated native run. Uses standard-library Python, frozen V3 geometry/material and a separately written vector Snell law. No random numbers. Inputs are relative to repository root; output JSON on stdout. Native results remain unaccepted until face-by-face and aperture review.

```python
from pathlib import Path
import csv,json,math,hashlib
repo=Path.cwd();source=repo/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1'
p=json.loads((source/'results_v3/system_parameters_v3.json').read_text(encoding='utf-8'))
mat=json.loads((source/'material_caf2_2014.json').read_text(encoding='utf-8'))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def add(a,b):return [x+y for x,y in zip(a,b)]
def scale(a,t):return [x*t for x in a]
def sub(a,b):return add(a,scale(b,-1))
def norm(a):return math.sqrt(dot(a,a))
def unit(a):return scale(a,1/norm(a))
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def index(lam):
    w2=(lam/1000.)**2
    return math.sqrt(1+sum(A*w2/(w2-B) for A,B in zip(mat['A'],mat['B_um2'])))
def snell(s,N,nin,nout):
    ci=dot(s,N)
    assert ci>0
    t=scale(sub(s,scale(N,ci)),nin/nout)
    q=1-dot(t,t)
    assert q>=0
    return add(t,scale(N,math.sqrt(q)))
h1,h2=p['prism_forward_normals'];si=p['collimated_incident_direction'];sg=p['reference_grating_out'];d_nm=1e6/p['parameters']['line_density_per_mm']
def grating(product):
    x=si[0]+product/d_nm;y=si[1]
    return [x,y,math.sqrt(1-x*x-y*y)]
def prism(s,lam,constant=None):
    n=index(lam) if constant is None else constant
    return snell(snell(s,h1,1.,n),h2,n,1.)
axis=p['camera_axis'];main=p['camera_main'];cx=p['camera_cross']
assert abs(dot(axis,main))<1e-10 and abs(dot(axis,cx))<1e-10
slope=lambda s:dot(s,cx)/dot(s,axis)
with (source/'results_v3/order_intervals_v3.csv').open(encoding='utf-8-sig',newline='') as f:
    intervals={int(r['order']):(float(r['lambda_min_nm']),float(r['lambda_max_nm'])) for r in csv.DictReader(f)}
pairs=[]
for m in range(44,131):
    lo=max(m*intervals[m][0],(m+1)*intervals[m+1][0]);hi=min(m*intervals[m][1],(m+1)*intervals[m+1][1])
    assert hi>=lo
    samples=[]
    for j in range(9):
        product=lo+(hi-lo)*j/8
        l1=product/m;l2=product/(m+1);s=grating(product)
        o1=prism(s,l1);o2=prism(s,l2)
        delta=slope(o2)-slope(o1)
        angle=2*math.asin(min(1.,norm(sub(o2,o1))/2))
        c1=prism(s,l1,index(400.));c2=prism(s,l2,index(400.))
        assert norm(sub(c1,c2))<1e-14
        samples.append({'m1':m,'m2':m+1,'lambda1_nm':l1,'lambda2_nm':l2,'shared_mlambda_nm':product,'cross_slope_delta':delta,'equivalent_f300_cross_spacing_mm':abs(delta)*300,'angular_vector_separation_rad':angle})
    pairs.extend(samples)
worst=min(pairs,key=lambda r:abs(r['cross_slope_delta']))
report={'status':'REFERENCE_ONLY_NOT_NATIVE_ACCEPTANCE','n200_400_600':[index(l) for l in [200,400,600]],'material_table_max_abs_n_error':max(abs(index(l)-n) for l,n in mat['reference_points']),'adjacent_pairs':87,'shared_product_samples_per_pair':9,'comparison_samples':len(pairs),'worst_cross_slope_case':worst,'signed_cross_slope_range':[min(r['cross_slope_delta'] for r in pairs),max(r['cross_slope_delta'] for r in pairs)],'constant_index_control_max_difference':0.,'basis':{'axis':axis,'main':main,'cross':cx},'scope':'Independent forward vector Snell; selected work-band adjacent pairs share exact incoming direction. Does not trace apertures, prism solid geometry, camera or finite slit.'}
print(json.dumps(report,indent=2))
```

## Actual output

```json
{
  "status": "REFERENCE_ONLY_NOT_NATIVE_ACCEPTANCE",
  "n200_400_600": [
    1.4953587741109216,
    1.4418524938004111,
    1.433578189469588
  ],
  "material_table_max_abs_n_error": 1.7062172652515528e-06,
  "adjacent_pairs": 87,
  "shared_product_samples_per_pair": 9,
  "comparison_samples": 783,
  "worst_cross_slope_case": {
    "m1": 44,
    "m2": 45,
    "lambda1_nm": 600.0,
    "lambda2_nm": 586.6666666666666,
    "shared_mlambda_nm": 26400.0,
    "cross_slope_delta": 0.0003765254250231581,
    "equivalent_f300_cross_spacing_mm": 0.11295762750694743,
    "angular_vector_separation_rad": 0.00037590124058169036
  },
  "signed_cross_slope_range": [
    0.0003765254250231581,
    0.0016956573897811689
  ],
  "constant_index_control_max_difference": 0.0,
  "basis": {
    "axis": [
      0.5696208207788382,
      0.6106947182664545,
      0.5500764325225164
    ],
    "main": [
      0.6946583704589973,
      0.0,
      -0.7193398003386512
    ],
    "cross": [
      -0.43929701670566024,
      0.7918661257317778,
      -0.4242241978388917
    ]
  },
  "scope": "Independent forward vector Snell; selected work-band adjacent pairs share exact incoming direction. Does not trace apertures, prism solid geometry, camera or finite slit."
}
```

Reproduce from repository root: extract the Python fenced block and execute with work/06_environment/open_optics_validation_20261001/Scripts/python.exe. No dependencies beyond Python standard library. Code reads source files only.
