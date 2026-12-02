# 独立原生几何响应核审查

从仓库根目录使用项目Python环境执行代码块。复用的是根线程已有独立解析重建代码，已绑定其实际字节哈希；不调用执行端传播函数，不写执行端目录。输入为当时已落盘的留出/逐面证据及缓存；结果明确区分pilot和全带证据。

```python
from pathlib import Path
import re,json,hashlib,math
import numpy as np
from scipy.interpolate import PchipInterpolator
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';source=repo/'wiki/01_Projects/Optiland_Paper_Camera_20261106/INDEPENDENT_PROFILE_REVIEW_v1.md'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='3b645998ba8223c574588e509ed8284f654b6e947729f7bc5b706249ff62a3b3'
oldcode=re.search(r'```python\n(.*?)\n```',source.read_text(encoding='utf-8'),re.S).group(1);definitions=oldcode.split("raw=folder/")[0].replace('44*lam','current_order*lam');scope={};exec(compile(definitions,str(source),'exec'),scope);trace=scope['independently_trace']
xx,ww=np.polynomial.legendre.leggauss(7);fields=np.array([(a*.01,b*.015) for a in xx for b in xx]);ws=np.array([a*b for a in ww for b in ww]);ws/=ws.sum();ss,rw=np.polynomial.legendre.leggauss(4);ss=(ss+1)/2;rw/=2;ang=np.arange(24)*2*np.pi/24;pupil=np.array([[12.5*np.sqrt(s)*np.cos(a),12.5*np.sqrt(s)*np.sin(a)] for s in ss for a in ang]);wp=np.repeat(rw/24,24);wp/=wp.sum();weights=np.repeat(ws,len(pupil))*np.tile(wp,len(fields));weights/=weights.sum()
raw=folder/'interpolation_native_holdouts.npz';z=np.load(raw);meta=z['order_lambda'];actual=z['actual_coords_mm'];stored_pred=z['predicted_coords_mm'];pitch=float(z['pixel_pitch_mm']);assert actual.shape==stored_pred.shape==(len(meta),4704,2)
rows=[]
for i,(m,lam) in enumerate(meta):
 m=int(m);scope['current_order']=m;expected=trace(float(lam),fields,pupil);coordinate_residual=float(np.max(np.abs(expected-actual[i])));assert coordinate_residual<2e-6
 a=np.load(folder/'native_anchors'/f'order_{m:03d}_anchors.npz');w=a['wavelength_nm'];xy=a['coords_mm'];assert len(w)==len(xy)==len(a['valid'])==len(a['ray_transmission']) and np.all(np.diff(w)>0) and np.isfinite(xy).all()
 assert np.max(np.abs(a['slit_fields_mm']-fields))<1e-9 and np.max(np.abs(a['pupil_xy_mm']-pupil))<1e-6 and np.max(np.abs(a['ray_weights']-weights))<1e-9
 pred=PchipInterpolator(w,xy,axis=0,extrapolate=False)(lam);error=float(np.max(np.linalg.norm(expected-pred,axis=1))/pitch)
 at_anchor=bool(np.min(np.abs(w-lam))<1e-10)
 rows.append({'order':m,'lambda_nm':float(lam),'independent_native_coordinate_roundoff_residual_mm':coordinate_residual,'final_cache_interpolation_max_error_pixel':error,'query_is_stored_anchor':at_anchor})
excerpt=folder/'native_trace_reconstruction_excerpt.npz';e=np.load(excerpt);pos=e['positions_design_mm'];dirs=e['directions_design'];ii=e['selected_ray_indices'];emeta=e['case_order_lambda'];assert np.isfinite(pos).all() and np.isfinite(dirs).all() and np.max(np.abs(np.linalg.norm(dirs,axis=-1)-1))<2e-12 and (e['intensity']>0).all()
D=scope['D'];C=np.asarray(D['center_design_mm']);mx=np.asarray(D['main_axis_design']);cy=np.asarray(D['cross_axis_design']);si=scope['si'];ai=scope['ai'];ci=scope['ci'];H=scope['H'];theta=math.radians(-15);u=fields[:,0]*math.cos(theta)-fields[:,1]*math.sin(theta);v=fields[:,0]*math.sin(theta)+fields[:,1]*math.cos(theta);norm=lambda a:a/np.linalg.norm(a,axis=-1,keepdims=True);expected_dir=np.repeat(norm(si+u[:,None]/300*ai+v[:,None]/300*ci),len(pupil),axis=0)[ii];start=np.tile(np.column_stack([pupil,np.full(len(pupil),-20.)])@H.T,(len(fields),1))[ii];endrows=[]
for k,(m,lam) in enumerate(emeta):
 scope['current_order']=int(m);xy=trace(float(lam),fields,pupil)[ii];native=np.column_stack([(pos[k,-1]-C)@mx,(pos[k,-1]-C)@cy]);enderr=float(np.max(np.abs(xy-native)));source_pos=float(np.max(np.abs(pos[k,0]-start)));source_dir=float(np.max(np.abs(dirs[k,0]-expected_dir)));assert enderr<2e-9 and source_pos<2e-9 and source_dir<2e-12
 endrows.append({'order':int(m),'lambda_nm':float(lam),'native_endpoint_residual_mm':enderr,'native_source_position_residual_mm':source_pos,'native_source_direction_residual':source_dir})
cache_count=len(list((folder/'native_anchors').glob('order_*_anchors.npz')));untrained=[r for r in rows if not r['query_is_stored_anchor']]
report={'status':'INDEPENDENT_NATIVE_KERNEL_PILOT_PASS' if cache_count<88 else 'INDEPENDENT_NATIVE_KERNEL_SAVED_CASES_PASS','cached_orders':cache_count,'raw_holdout_cases':len(rows),'untrained_holdout_cases':len(untrained),'max_untrained_interpolation_error_pixel':max(r['final_cache_interpolation_max_error_pixel'] for r in untrained),'max_independent_float64_excerpt_endpoint_residual_mm':max(r['native_endpoint_residual_mm'] for r in endrows),'holdout_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'excerpt_sha256':hashlib.sha256(excerpt.read_bytes()).hexdigest(),'normalized_analytic_quadrature_sum':float(weights.sum()),'holdout_rows':rows,'excerpt_rows':endrows,'limits':'Checks actual saved native geometric kernels against an independent analytic grating/Snell/quadric/reflection reconstruction. A pilot/partial cache does not qualify the full closure. No detector image or recovered spectrum accepted by this audit alone.'}
print(json.dumps({k:v for k,v in report.items() if k not in ['holdout_rows','excerpt_rows']},ensure_ascii=False,indent=2))

```

## 实际执行输出

```json
{
  "status": "INDEPENDENT_NATIVE_KERNEL_PILOT_PASS",
  "cached_orders": 1,
  "raw_holdout_cases": 5,
  "untrained_holdout_cases": 3,
  "max_untrained_interpolation_error_pixel": 0.0004965794979977748,
  "max_independent_float64_excerpt_endpoint_residual_mm": 4.263256414560601e-13,
  "holdout_sha256": "42cc74fb393fc31d42a2358ab9f52fa23f9b47cb744b3fd5ad253467fbe59716",
  "excerpt_sha256": "72c01528411e5756ba779ab17dc0956a33b86e547f65b85fc0da2dbe58eeb871",
  "normalized_analytic_quadrature_sum": 1.0,
  "holdout_rows": [
    {
      "order": 44,
      "lambda_nm": 588.2417337702772,
      "independent_native_coordinate_roundoff_residual_mm": 4.7634676292318545e-07,
      "final_cache_interpolation_max_error_pixel": 3.919048290480273e-05,
      "query_is_stored_anchor": true
    },
    {
      "order": 44,
      "lambda_nm": 588.389,
      "independent_native_coordinate_roundoff_residual_mm": 4.767631871516187e-07,
      "final_cache_interpolation_max_error_pixel": 0.0002514642971739088,
      "query_is_stored_anchor": false
    },
    {
      "order": 44,
      "lambda_nm": 592.6040505415043,
      "independent_native_coordinate_roundoff_residual_mm": 4.767963979190881e-07,
      "final_cache_interpolation_max_error_pixel": 0.0004965794979977748,
      "query_is_stored_anchor": false
    },
    {
      "order": 44,
      "lambda_nm": 599.271,
      "independent_native_coordinate_roundoff_residual_mm": 4.7660192592502426e-07,
      "final_cache_interpolation_max_error_pixel": 0.00016540200985652376,
      "query_is_stored_anchor": false
    },
    {
      "order": 44,
      "lambda_nm": 600.0,
      "independent_native_coordinate_roundoff_residual_mm": 4.7655367652055247e-07,
      "final_cache_interpolation_max_error_pixel": 3.868693479003192e-05,
      "query_is_stored_anchor": true
    }
  ],
  "excerpt_rows": [
    {
      "order": 44,
      "lambda_nm": 588.2417337702772,
      "native_endpoint_residual_mm": 4.2010839251815923e-13,
      "native_source_position_residual_mm": 0.0,
      "native_source_direction_residual": 2.220446049250313e-16
    },
    {
      "order": 44,
      "lambda_nm": 588.389,
      "native_endpoint_residual_mm": 4.263256414560601e-13,
      "native_source_position_residual_mm": 0.0,
      "native_source_direction_residual": 2.220446049250313e-16
    },
    {
      "order": 44,
      "lambda_nm": 599.271,
      "native_endpoint_residual_mm": 3.82804898890754e-13,
      "native_source_position_residual_mm": 0.0,
      "native_source_direction_residual": 2.220446049250313e-16
    },
    {
      "order": 44,
      "lambda_nm": 600.0,
      "native_endpoint_residual_mm": 3.623767952376511e-13,
      "native_source_position_residual_mm": 0.0,
      "native_source_direction_residual": 2.220446049250313e-16
    }
  ],
  "limits": "Checks actual saved native geometric kernels against an independent analytic grating/Snell/quadric/reflection reconstruction. A pilot/partial cache does not qualify the full closure. No detector image or recovered spectrum accepted by this audit alone."
}
```
