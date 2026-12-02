# 全带已落盘原生几何响应核独立审查 v2

保留v1单级试跑结果；本次使用全带新原始留出数据重新核查。环境、辅助代码与哈希绑定同代码块。无执行端文件写入。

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
  "status": "INDEPENDENT_NATIVE_KERNEL_SAVED_CASES_PASS",
  "cached_orders": 88,
  "raw_holdout_cases": 97,
  "untrained_holdout_cases": 94,
  "max_untrained_interpolation_error_pixel": 0.0021224446209088302,
  "max_independent_float64_excerpt_endpoint_residual_mm": 4.263256414560601e-13,
  "holdout_sha256": "9a38b3662283c73ae9874f31efe9898382d307e059444fb14865d2189c01a651",
  "excerpt_sha256": "566ae2c6e84c9f64e1f5b9bae2120532783a184201849b7b013c1c914e709d82",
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
    },
    {
      "order": 45,
      "lambda_nm": 580.1097766155189,
      "independent_native_coordinate_roundoff_residual_mm": 4.7674542713593837e-07,
      "final_cache_interpolation_max_error_pixel": 0.0008366108237613177,
      "query_is_stored_anchor": false
    },
    {
      "order": 45,
      "lambda_nm": 588.2417337702772,
      "independent_native_coordinate_roundoff_residual_mm": 4.7671309211239077e-07,
      "final_cache_interpolation_max_error_pixel": 3.902868955089247e-05,
      "query_is_stored_anchor": true
    },
    {
      "order": 46,
      "lambda_nm": 567.5311484603801,
      "independent_native_coordinate_roundoff_residual_mm": 4.7670098979324393e-07,
      "final_cache_interpolation_max_error_pixel": 0.0007728447860371494,
      "query_is_stored_anchor": false
    },
    {
      "order": 47,
      "lambda_nm": 555.4864898733794,
      "independent_native_coordinate_roundoff_residual_mm": 4.76801188753484e-07,
      "final_cache_interpolation_max_error_pixel": 0.000717026563182503,
      "query_is_stored_anchor": false
    },
    {
      "order": 48,
      "lambda_nm": 543.9425031624976,
      "independent_native_coordinate_roundoff_residual_mm": 4.7646048884075753e-07,
      "final_cache_interpolation_max_error_pixel": 0.0006664334119295413,
      "query_is_stored_anchor": false
    },
    {
      "order": 48,
      "lambda_nm": 546.079,
      "independent_native_coordinate_roundoff_residual_mm": 4.767751349277205e-07,
      "final_cache_interpolation_max_error_pixel": 0.0021224446209088302,
      "query_is_stored_anchor": false
    },
    {
      "order": 49,
      "lambda_nm": 532.868603067117,
      "independent_native_coordinate_roundoff_residual_mm": 4.766103991471482e-07,
      "final_cache_interpolation_max_error_pixel": 0.000618573819670337,
      "query_is_stored_anchor": false
    },
    {
      "order": 50,
      "lambda_nm": 522.2366460510685,
      "independent_native_coordinate_roundoff_residual_mm": 4.7682047821240303e-07,
      "final_cache_interpolation_max_error_pixel": 0.0005752191117520312,
      "query_is_stored_anchor": false
    },
    {
      "order": 51,
      "lambda_nm": 512.0206913847682,
      "independent_native_coordinate_roundoff_residual_mm": 4.7680155645934974e-07,
      "final_cache_interpolation_max_error_pixel": 0.0005352503994705105,
      "query_is_stored_anchor": false
    },
    {
      "order": 52,
      "lambda_nm": 502.1967897445079,
      "independent_native_coordinate_roundoff_residual_mm": 4.767186112530908e-07,
      "final_cache_interpolation_max_error_pixel": 0.0004975226209464461,
      "query_is_stored_anchor": false
    },
    {
      "order": 53,
      "lambda_nm": 492.7427957007532,
      "independent_native_coordinate_roundoff_residual_mm": 4.767705821251411e-07,
      "final_cache_interpolation_max_error_pixel": 0.0004636373714504352,
      "query_is_stored_anchor": false
    },
    {
      "order": 54,
      "lambda_nm": 483.63820100395026,
      "independent_native_coordinate_roundoff_residual_mm": 4.7666214442187993e-07,
      "final_cache_interpolation_max_error_pixel": 0.0004346211248892914,
      "query_is_stored_anchor": false
    },
    {
      "order": 55,
      "lambda_nm": 474.8639860253063,
      "independent_native_coordinate_roundoff_residual_mm": 4.768097205953836e-07,
      "final_cache_interpolation_max_error_pixel": 0.0004045325817463642,
      "query_is_stored_anchor": false
    },
    {
      "order": 56,
      "lambda_nm": 466.4024870869242,
      "independent_native_coordinate_roundoff_residual_mm": 4.767259831339743e-07,
      "final_cache_interpolation_max_error_pixel": 0.00037964341189176205,
      "query_is_stored_anchor": false
    },
    {
      "order": 57,
      "lambda_nm": 458.23727773315886,
      "independent_native_coordinate_roundoff_residual_mm": 4.76792992643027e-07,
      "final_cache_interpolation_max_error_pixel": 0.00035313305853808594,
      "query_is_stored_anchor": false
    },
    {
      "order": 58,
      "lambda_nm": 450.35306226336,
      "independent_native_coordinate_roundoff_residual_mm": 4.7633917965583805e-07,
      "final_cache_interpolation_max_error_pixel": 0.000332208085950862,
      "query_is_stored_anchor": false
    },
    {
      "order": 59,
      "lambda_nm": 442.7355800735918,
      "independent_native_coordinate_roundoff_residual_mm": 4.7682100756674117e-07,
      "final_cache_interpolation_max_error_pixel": 0.00031104327913694527,
      "query_is_stored_anchor": false
    },
    {
      "order": 60,
      "lambda_nm": 435.37151954828306,
      "independent_native_coordinate_roundoff_residual_mm": 4.7679154846491656e-07,
      "final_cache_interpolation_max_error_pixel": 0.00029143254625466335,
      "query_is_stored_anchor": false
    },
    {
      "order": 61,
      "lambda_nm": 428.24844040763537,
      "independent_native_coordinate_roundoff_residual_mm": 4.766288803637053e-07,
      "final_cache_interpolation_max_error_pixel": 0.0002739155610341567,
      "query_is_stored_anchor": false
    },
    {
      "order": 62,
      "lambda_nm": 421.35470355759,
      "independent_native_coordinate_roundoff_residual_mm": 4.7677567849291336e-07,
      "final_cache_interpolation_max_error_pixel": 0.0002587363308562456,
      "query_is_stored_anchor": false
    },
    {
      "order": 63,
      "lambda_nm": 414.67940761001927,
      "independent_native_coordinate_roundoff_residual_mm": 4.7680816095407863e-07,
      "final_cache_interpolation_max_error_pixel": 0.00024398751071313425,
      "query_is_stored_anchor": false
    },
    {
      "order": 64,
      "lambda_nm": 408.2123313446966,
      "independent_native_coordinate_roundoff_residual_mm": 4.7680865478128e-07,
      "final_cache_interpolation_max_error_pixel": 0.0002303218198394838,
      "query_is_stored_anchor": false
    },
    {
      "order": 65,
      "lambda_nm": 400.0,
      "independent_native_coordinate_roundoff_residual_mm": 4.7682389237024836e-07,
      "final_cache_interpolation_max_error_pixel": 0.00018743760868708388,
      "query_is_stored_anchor": false
    },
    {
      "order": 65,
      "lambda_nm": 401.9438814741271,
      "independent_native_coordinate_roundoff_residual_mm": 4.7676963177423204e-07,
      "final_cache_interpolation_max_error_pixel": 0.0002187324362724732,
      "query_is_stored_anchor": false
    },
    {
      "order": 66,
      "lambda_nm": 395.86504514965185,
      "independent_native_coordinate_roundoff_residual_mm": 4.7665249702788515e-07,
      "final_cache_interpolation_max_error_pixel": 0.0002070279152772331,
      "query_is_stored_anchor": false
    },
    {
      "order": 67,
      "lambda_nm": 389.9673467142018,
      "independent_native_coordinate_roundoff_residual_mm": 4.7646473078089e-07,
      "final_cache_interpolation_max_error_pixel": 0.0001946757811623689,
      "query_is_stored_anchor": false
    },
    {
      "order": 68,
      "lambda_nm": 384.2428082651853,
      "independent_native_coordinate_roundoff_residual_mm": 4.767521133430819e-07,
      "final_cache_interpolation_max_error_pixel": 0.00018591781043621444,
      "query_is_stored_anchor": false
    },
    {
      "order": 69,
      "lambda_nm": 378.6839136415329,
      "independent_native_coordinate_roundoff_residual_mm": 4.7683115411700783e-07,
      "final_cache_interpolation_max_error_pixel": 0.0001751239331229029,
      "query_is_stored_anchor": false
    },
    {
      "order": 70,
      "lambda_nm": 373.2835754929752,
      "independent_native_coordinate_roundoff_residual_mm": 2.3828045492280125e-07,
      "final_cache_interpolation_max_error_pixel": 0.00014925372082451655,
      "query_is_stored_anchor": false
    },
    {
      "order": 71,
      "lambda_nm": 368.0351051281025,
      "independent_native_coordinate_roundoff_residual_mm": 2.3839762874899861e-07,
      "final_cache_interpolation_max_error_pixel": 0.00014076877610480536,
      "query_is_stored_anchor": false
    },
    {
      "order": 72,
      "lambda_nm": 362.93218487142707,
      "independent_native_coordinate_roundoff_residual_mm": 2.3832999751505213e-07,
      "final_cache_interpolation_max_error_pixel": 0.00013441982739172378,
      "query_is_stored_anchor": false
    },
    {
      "order": 73,
      "lambda_nm": 357.968842689193,
      "independent_native_coordinate_roundoff_residual_mm": 2.3829418616116982e-07,
      "final_cache_interpolation_max_error_pixel": 0.0001271485356441513,
      "query_is_stored_anchor": false
    },
    {
      "order": 74,
      "lambda_nm": 353.1394288696187,
      "independent_native_coordinate_roundoff_residual_mm": 2.3841647589506465e-07,
      "final_cache_interpolation_max_error_pixel": 0.00012034264205713442,
      "query_is_stored_anchor": false
    },
    {
      "order": 75,
      "lambda_nm": 348.43859456608595,
      "independent_native_coordinate_roundoff_residual_mm": 2.383739223787984e-07,
      "final_cache_interpolation_max_error_pixel": 0.00011467717328726117,
      "query_is_stored_anchor": false
    },
    {
      "order": 76,
      "lambda_nm": 343.86127203192126,
      "independent_native_coordinate_roundoff_residual_mm": 2.38234997951281e-07,
      "final_cache_interpolation_max_error_pixel": 0.00010877310081526905,
      "query_is_stored_anchor": false
    },
    {
      "order": 77,
      "lambda_nm": 339.4026563931936,
      "independent_native_coordinate_roundoff_residual_mm": 2.383751986911875e-07,
      "final_cache_interpolation_max_error_pixel": 0.00010328391117449303,
      "query_is_stored_anchor": false
    },
    {
      "order": 78,
      "lambda_nm": 335.0581888216846,
      "independent_native_coordinate_roundoff_residual_mm": 2.3838676987963936e-07,
      "final_cache_interpolation_max_error_pixel": 9.808212863851931e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 79,
      "lambda_nm": 330.8235409841287,
      "independent_native_coordinate_roundoff_residual_mm": 2.3822174100018856e-07,
      "final_cache_interpolation_max_error_pixel": 9.412785203510579e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 80,
      "lambda_nm": 326.69460065619415,
      "independent_native_coordinate_roundoff_residual_mm": 2.3839723795049395e-07,
      "final_cache_interpolation_max_error_pixel": 8.905598693249795e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 81,
      "lambda_nm": 322.6674584006792,
      "independent_native_coordinate_roundoff_residual_mm": 2.3834537099531872e-07,
      "final_cache_interpolation_max_error_pixel": 8.559966888950974e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 82,
      "lambda_nm": 318.7383952191907,
      "independent_native_coordinate_roundoff_residual_mm": 2.3839599272434953e-07,
      "final_cache_interpolation_max_error_pixel": 8.221889094155204e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 83,
      "lambda_nm": 314.9038710953091,
      "independent_native_coordinate_roundoff_residual_mm": 2.384017490086876e-07,
      "final_cache_interpolation_max_error_pixel": 7.856656202749376e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 84,
      "lambda_nm": 311.16051435504204,
      "independent_native_coordinate_roundoff_residual_mm": 2.384105179942253e-07,
      "final_cache_interpolation_max_error_pixel": 7.565614626181544e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 85,
      "lambda_nm": 307.50511177734387,
      "independent_native_coordinate_roundoff_residual_mm": 2.3839881535536733e-07,
      "final_cache_interpolation_max_error_pixel": 7.16702463820709e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 86,
      "lambda_nm": 303.93459939372514,
      "independent_native_coordinate_roundoff_residual_mm": 2.3838507878792825e-07,
      "final_cache_interpolation_max_error_pixel": 6.93003735679301e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 87,
      "lambda_nm": 300.4460539215749,
      "independent_native_coordinate_roundoff_residual_mm": 2.3838208207394018e-07,
      "final_cache_interpolation_max_error_pixel": 6.682775555601759e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 88,
      "lambda_nm": 297.0366847808487,
      "independent_native_coordinate_roundoff_residual_mm": 1.19203020787495e-07,
      "final_cache_interpolation_max_error_pixel": 5.50893609921118e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 89,
      "lambda_nm": 293.703826648294,
      "independent_native_coordinate_roundoff_residual_mm": 1.1916508713127882e-07,
      "final_cache_interpolation_max_error_pixel": 5.24821764027952e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 90,
      "lambda_nm": 290.44493250745415,
      "independent_native_coordinate_roundoff_residual_mm": 1.1920903109086112e-07,
      "final_cache_interpolation_max_error_pixel": 5.084784565810709e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 91,
      "lambda_nm": 287.25756715636015,
      "independent_native_coordinate_roundoff_residual_mm": 1.1919620312994539e-07,
      "final_cache_interpolation_max_error_pixel": 4.856250337886668e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 92,
      "lambda_nm": 284.13940113812515,
      "independent_native_coordinate_roundoff_residual_mm": 1.1918669340360566e-07,
      "final_cache_interpolation_max_error_pixel": 4.668540799829103e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 93,
      "lambda_nm": 281.0882050626488,
      "independent_native_coordinate_roundoff_residual_mm": 1.1918845466141192e-07,
      "final_cache_interpolation_max_error_pixel": 4.478263975661148e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 94,
      "lambda_nm": 278.1018442903388,
      "independent_native_coordinate_roundoff_residual_mm": 1.1919944764571255e-07,
      "final_cache_interpolation_max_error_pixel": 4.309656365121584e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 95,
      "lambda_nm": 275.17827395120514,
      "independent_native_coordinate_roundoff_residual_mm": 1.1920815001786877e-07,
      "final_cache_interpolation_max_error_pixel": 4.1418501885559034e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 96,
      "lambda_nm": 272.3155342749007,
      "independent_native_coordinate_roundoff_residual_mm": 5.959547277889499e-08,
      "final_cache_interpolation_max_error_pixel": 3.529679072539563e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 97,
      "lambda_nm": 269.51174620929385,
      "independent_native_coordinate_roundoff_residual_mm": 5.960339066746201e-08,
      "final_cache_interpolation_max_error_pixel": 3.417111657851269e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 98,
      "lambda_nm": 266.7651073069864,
      "independent_native_coordinate_roundoff_residual_mm": 5.9573309396654395e-08,
      "final_cache_interpolation_max_error_pixel": 3.2594310332288845e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 99,
      "lambda_nm": 264.0738878608523,
      "independent_native_coordinate_roundoff_residual_mm": 2.9795155231937542e-08,
      "final_cache_interpolation_max_error_pixel": 2.910377394830958e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 100,
      "lambda_nm": 261.4364272711843,
      "independent_native_coordinate_roundoff_residual_mm": 2.9794066103150385e-08,
      "final_cache_interpolation_max_error_pixel": 2.8091494755488127e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 101,
      "lambda_nm": 258.85113062841486,
      "independent_native_coordinate_roundoff_residual_mm": 2.9799714695855073e-08,
      "final_cache_interpolation_max_error_pixel": 2.5765787602178275e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 102,
      "lambda_nm": 256.3164654966315,
      "independent_native_coordinate_roundoff_residual_mm": 2.9795752420902488e-08,
      "final_cache_interpolation_max_error_pixel": 2.3787422088047515e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 103,
      "lambda_nm": 253.652,
      "independent_native_coordinate_roundoff_residual_mm": 5.959892157569868e-08,
      "final_cache_interpolation_max_error_pixel": 4.148922659360113e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 103,
      "lambda_nm": 253.83095888425663,
      "independent_native_coordinate_roundoff_residual_mm": 2.9802291967584438e-08,
      "final_cache_interpolation_max_error_pixel": 2.3598980366591022e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 104,
      "lambda_nm": 251.39319438930585,
      "independent_native_coordinate_roundoff_residual_mm": 2.980184887757531e-08,
      "final_cache_interpolation_max_error_pixel": 2.392252314312658e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 105,
      "lambda_nm": 249.00180950759992,
      "independent_native_coordinate_roundoff_residual_mm": 5.9555939957434134e-08,
      "final_cache_interpolation_max_error_pixel": 2.420570084414564e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 106,
      "lambda_nm": 246.6554930931793,
      "independent_native_coordinate_roundoff_residual_mm": 5.95972271533185e-08,
      "final_cache_interpolation_max_error_pixel": 2.4046312413369642e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 107,
      "lambda_nm": 244.35298296097537,
      "independent_native_coordinate_roundoff_residual_mm": 5.959758109241875e-08,
      "final_cache_interpolation_max_error_pixel": 2.341079295970198e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 108,
      "lambda_nm": 242.09306362252656,
      "independent_native_coordinate_roundoff_residual_mm": 1.1917728359733815e-07,
      "final_cache_interpolation_max_error_pixel": 2.6542771753388153e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 109,
      "lambda_nm": 239.8745641462047,
      "independent_native_coordinate_roundoff_residual_mm": 1.191845941939107e-07,
      "final_cache_interpolation_max_error_pixel": 2.5932202524669295e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 110,
      "lambda_nm": 237.6963561340357,
      "independent_native_coordinate_roundoff_residual_mm": 1.1916924602672907e-07,
      "final_cache_interpolation_max_error_pixel": 2.5393586002056076e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 111,
      "lambda_nm": 235.5573518077695,
      "independent_native_coordinate_roundoff_residual_mm": 1.1918844977643062e-07,
      "final_cache_interpolation_max_error_pixel": 2.4804680774017845e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 112,
      "lambda_nm": 233.45650219737743,
      "independent_native_coordinate_roundoff_residual_mm": 1.1919106945867952e-07,
      "final_cache_interpolation_max_error_pixel": 2.397021371679588e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 113,
      "lambda_nm": 231.3927954256392,
      "independent_native_coordinate_roundoff_residual_mm": 1.1920301012935397e-07,
      "final_cache_interpolation_max_error_pixel": 2.335263073532898e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 114,
      "lambda_nm": 229.36525508292388,
      "independent_native_coordinate_roundoff_residual_mm": 2.3836071960658956e-07,
      "final_cache_interpolation_max_error_pixel": 3.205589978235719e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 115,
      "lambda_nm": 227.37293868668107,
      "independent_native_coordinate_roundoff_residual_mm": 2.3840324470114638e-07,
      "final_cache_interpolation_max_error_pixel": 3.11919579331276e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 116,
      "lambda_nm": 225.4149362205349,
      "independent_native_coordinate_roundoff_residual_mm": 2.3841763763243762e-07,
      "final_cache_interpolation_max_error_pixel": 3.094870620450733e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 117,
      "lambda_nm": 223.49036874822318,
      "independent_native_coordinate_roundoff_residual_mm": 2.3839776641665367e-07,
      "final_cache_interpolation_max_error_pixel": 3.0263787938317716e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 118,
      "lambda_nm": 221.5983870979454,
      "independent_native_coordinate_roundoff_residual_mm": 2.3834499884856086e-07,
      "final_cache_interpolation_max_error_pixel": 3.01683759143233e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 119,
      "lambda_nm": 219.73817061298269,
      "independent_native_coordinate_roundoff_residual_mm": 2.3838533902420522e-07,
      "final_cache_interpolation_max_error_pixel": 2.9402740435946352e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 120,
      "lambda_nm": 217.90892596472662,
      "independent_native_coordinate_roundoff_residual_mm": 2.383934347705008e-07,
      "final_cache_interpolation_max_error_pixel": 2.901702900516045e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 121,
      "lambda_nm": 216.10988602451033,
      "independent_native_coordinate_roundoff_residual_mm": 2.3840707097377845e-07,
      "final_cache_interpolation_max_error_pixel": 2.8657510048278783e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 122,
      "lambda_nm": 214.34030879087103,
      "independent_native_coordinate_roundoff_residual_mm": 2.3838594476188746e-07,
      "final_cache_interpolation_max_error_pixel": 2.840642802632647e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 123,
      "lambda_nm": 212.59947636909223,
      "independent_native_coordinate_roundoff_residual_mm": 4.76567839413633e-07,
      "final_cache_interpolation_max_error_pixel": 4.502500228419431e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 124,
      "lambda_nm": 210.88669400007683,
      "independent_native_coordinate_roundoff_residual_mm": 4.7667464286860195e-07,
      "final_cache_interpolation_max_error_pixel": 4.6071315815194525e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 125,
      "lambda_nm": 209.20128913579154,
      "independent_native_coordinate_roundoff_residual_mm": 4.7682747172927975e-07,
      "final_cache_interpolation_max_error_pixel": 4.540320108482688e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 126,
      "lambda_nm": 207.54261055869713,
      "independent_native_coordinate_roundoff_residual_mm": 4.768054058246207e-07,
      "final_cache_interpolation_max_error_pixel": 4.50162521995919e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 127,
      "lambda_nm": 205.91002754274285,
      "independent_native_coordinate_roundoff_residual_mm": 4.765589611821497e-07,
      "final_cache_interpolation_max_error_pixel": 4.4945922623375307e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 128,
      "lambda_nm": 204.3029290536532,
      "independent_native_coordinate_roundoff_residual_mm": 4.766539429823524e-07,
      "final_cache_interpolation_max_error_pixel": 4.4401739025424804e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 128,
      "lambda_nm": 205.123,
      "independent_native_coordinate_roundoff_residual_mm": 4.766063330663428e-07,
      "final_cache_interpolation_max_error_pixel": 5.455370430047719e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 129,
      "lambda_nm": 202.7207229863779,
      "independent_native_coordinate_roundoff_residual_mm": 4.767991335086208e-07,
      "final_cache_interpolation_max_error_pixel": 4.4132054686580145e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 130,
      "lambda_nm": 201.16283543770444,
      "independent_native_coordinate_roundoff_residual_mm": 4.7680573622699285e-07,
      "final_cache_interpolation_max_error_pixel": 4.366843689956086e-05,
      "query_is_stored_anchor": false
    },
    {
      "order": 131,
      "lambda_nm": 200.21821382130568,
      "independent_native_coordinate_roundoff_residual_mm": 4.7683688642052857e-07,
      "final_cache_interpolation_max_error_pixel": 3.680398145823391e-05,
      "query_is_stored_anchor": false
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
    },
    {
      "order": 45,
      "lambda_nm": 588.2417337702772,
      "native_endpoint_residual_mm": 4.192202140984591e-13,
      "native_source_position_residual_mm": 0.0,
      "native_source_direction_residual": 2.220446049250313e-16
    },
    {
      "order": 48,
      "lambda_nm": 546.079,
      "native_endpoint_residual_mm": 3.3928415632544784e-13,
      "native_source_position_residual_mm": 0.0,
      "native_source_direction_residual": 2.220446049250313e-16
    },
    {
      "order": 65,
      "lambda_nm": 400.0,
      "native_endpoint_residual_mm": 3.9879211044535623e-13,
      "native_source_position_residual_mm": 0.0,
      "native_source_direction_residual": 2.220446049250313e-16
    },
    {
      "order": 103,
      "lambda_nm": 253.652,
      "native_endpoint_residual_mm": 3.6715075424353927e-13,
      "native_source_position_residual_mm": 0.0,
      "native_source_direction_residual": 2.220446049250313e-16
    },
    {
      "order": 128,
      "lambda_nm": 205.123,
      "native_endpoint_residual_mm": 3.1086244689504383e-13,
      "native_source_position_residual_mm": 0.0,
      "native_source_direction_residual": 2.220446049250313e-16
    }
  ],
  "limits": "Checks actual saved native geometric kernels against an independent analytic grating/Snell/quadric/reflection reconstruction. A pilot/partial cache does not qualify the full closure. No detector image or recovered spectrum accepted by this audit alone."
}
```
