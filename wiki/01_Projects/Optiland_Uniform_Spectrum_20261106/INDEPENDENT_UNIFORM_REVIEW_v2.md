# 均匀输入独立审查v2

修正v1审查报告hash读取与盲接口钩子的范围冲突；不修改执行端、不改变数值门槛。项目Python环境，仓库根目录。

```python
from pathlib import Path
import json,csv,re,hashlib,sys,importlib.util,ast
import numpy as np
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_uniform_spectrum_20261106_v1';old=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';review=repo/'wiki/01_Projects/Optiland_Uniform_Spectrum_20261106';truth=json.loads(re.findall(r'```json\n(.*?)\n```',(review/'INDEPENDENT_BUDGET_v1.md').read_text(encoding='utf-8'),re.S)[-1]);P0=truth['input_power_W'];S0=truth['constant_input_power_density_W_per_nm'];h=6.62607015e-34;c=299792458.;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(old/'final_manifest.json')=='39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6'
for name in ['render_uniform_ccd.py','extract_uniform_spectrum.py']:ast.parse((folder/name).read_text(encoding='utf-8'),filename=name)
frames={};tables={};metrics=[]
flat_z=np.load(old/'flat_ccd_frame_phys_v2step002g64.npz');flat_e=flat_z['expected_electrons'];flat_p=flat_z['pixel_power_W'];ratio=S0/1e-12
for tag,step in [('step005',.005),('step0025',.0025)]:
 path=folder/f'science_ccd_uniform_{tag}.npz';z=np.load(path);p=z['pixel_power_W'];ne=z['expected_electrons'];adu=z['expected_ADU'];frames[tag]=(p,ne)
 assert p.shape==ne.shape==adu.shape==(2048,2048) and np.isfinite(p).all() and np.isfinite(ne).all() and (p>=0).all() and (ne>=0).all();assert int(z['line_count'])==0 and float(z['continuum_step_max_nm'])==step and abs(float(z['S0_W_per_nm'])/S0-1)<1e-14
 assert abs(float(p.sum())/truth['detector_power_before_geometric_loss_W']-1)<1e-8;assert abs(float(ne.sum())/truth['expected_photoelectrons_before_geometric_loss']-1)<1e-8
 assert np.max(abs(adu-((ne+.1*.02)/2+100)))<1e-8
 a=p>0;leff=ne[a]*h*c/(.8*.1*p[a])*1e9;assert leff.min()>=199.999 and leff.max()<=600.001 and leff.min()<201 and leff.max()>599
 b=json.loads((folder/f'energy_budget_uniform_{tag}.json').read_text(encoding='utf-8'));terms=sum(b[k] for k in ['eta_loss_W','optical_loss_W','geometric_clip_W']);energyrel=(b['input_W']-terms-p.sum())/P0;assert abs(energyrel)<1e-8
 orderrows=b['orders'];assert len(orderrows)==88 and {r['order_m'] for r in orderrows}==set(range(44,132));assert abs(sum(r['lambda_hi_nm']-r['lambda_lo_nm'] for r in orderrows)-400)<1e-9
 assert all(abs(r['input_power_W']/(S0*(r['lambda_hi_nm']-r['lambda_lo_nm']))-1)<1e-10 for r in orderrows)
 rows=list(csv.DictReader((folder/f'recovered_uniform_{tag}.csv').open(encoding='utf-8-sig')));x=np.array([float(r['lambda_nm']) for r in rows]);lo=np.array([float(r['bin_lo_nm']) for r in rows]);hi=np.array([float(r['bin_hi_nm']) for r in rows]);pp=np.array([float(r['power_W_per_nm']) for r in rows]);bp=np.array([float(r['power_bin_W']) for r in rows]);counts=np.array([float(r['science_electrons']) for r in rows]);fc=np.array([float(r['flat_electrons']) for r in rows]);R=np.array([float(r['response_e_per_J']) for r in rows]);sigma=np.array([float(r['uncertainty_detector_noise_approx_W_per_nm']) for r in rows]);valid=np.array([r['flags']=='OK' for r in rows]);assert len(rows)==40000 and valid.all() and np.isfinite(pp).all() and np.isfinite(sigma).all() and (sigma>=0).all()
 assert np.allclose(hi-lo,.01,atol=1e-10,rtol=0) and abs(lo[0]-200)<1e-10 and abs(hi[-1]-600)<1e-10
 assert np.max(abs(bp-pp*.01))<1e-24 and np.max(abs(pp-counts/(.1*R*.01)))<1e-24 and np.max(abs(R-fc/(.1*1e-12*.01)))/R.max()<1e-14
 rel=pp/S0-1;inside=(x>200.1)&(x<599.9);rms=float(np.sqrt(np.mean(rel[inside]**2)));maximum=float(np.max(abs(rel[inside])));total=float(bp.sum());assert rms<.02 and maximum<.05 and abs(total/P0-1)<.01
 by=[];joins=[]
 for j,r in enumerate(sorted(orderrows,key=lambda z:z['lambda_lo_nm'])):
  sel=inside&(x>=r['lambda_lo_nm'])&(x<r['lambda_hi_nm']);by.append({'order_m':r['order_m'],'bins':int(sel.sum()),'relative_rms':float(np.sqrt(np.mean(rel[sel]**2))),'maximum_absolute_relative_error':float(np.max(abs(rel[sel])))})
  if j>0:
   join=r['lambda_lo_nm'];q=(x>=join-.1)&(x<=join+.1);joins.append({'join_nm':join,'bins':int(q.sum()),'relative_rms':float(np.sqrt(np.mean(rel[q]**2))),'maximum_absolute_relative_error':float(np.max(abs(rel[q])))})
 assert sum(z['bins'] for z in by)==int(inside.sum())
 scaled_diff=float(np.sum(abs(p-flat_p*ratio))/p.sum());metrics.append({'tag':tag,'max_science_spectral_step_nm':step,'actual_science_spectral_cells':b['sample_count'],'photoelectron_total':float(ne.sum()),'photon_budget_relative_error':float(ne.sum()/truth['expected_photoelectrons_before_geometric_loss']-1),'detector_power_W':float(p.sum()),'energy_account_relative_residual':float(energyrel),'effective_lambda_min_nm':float(leff.min()),'effective_lambda_max_nm':float(leff.max()),'science_pixel_L1_difference_from_scaled_old_flat':scaled_diff,'valid_bins':int(valid.sum()),'interior_bins':int(inside.sum()),'interior_relative_rms':rms,'interior_max_abs_relative_error':maximum,'all_band_max_abs_relative_error':float(np.max(abs(rel))),'recovered_total_input_equivalent_W':total,'relative_total_power_error':float(total/P0-1),'worst_order_rms':max(by,key=lambda a:a['relative_rms']),'worst_join':max(joins,key=lambda a:a['maximum_absolute_relative_error']),'frame_sha256':sha(path),'spectrum_sha256':sha(folder/f'recovered_uniform_{tag}.csv')});tables[tag]={'x':x,'p':pp,'counts':counts,'fc':fc,'R':R,'sigma':sigma}
assert metrics[1]['science_pixel_L1_difference_from_scaled_old_flat']>1e-8
coarse,fine=frames['step005'],frames['step0025'];comparison={'fine_vs_coarse_power_image_relative_L1':float(np.sum(abs(fine[0]-coarse[0]))/fine[0].sum()),'fine_vs_coarse_total_power_relative_change':float(fine[0].sum()/coarse[0].sum()-1),'fine_vs_coarse_recovered_spectrum_relative_L1':float(np.sum(abs(tables['step0025']['p']-tables['step005']['p']))/tables['step0025']['p'].sum())}
# Independently reconstruct diagonal variance using unique pixel/bin weights from the frozen transfer.
z=np.load(old/'pixel_bin_transfer_phys_v2step002g64_geometryonly_finalv12.npz');cal={k:z[k] for k in z.files};cal['owner']=np.load(old/'extraction_calibration_phys_v2step001_geometryonly.npz')['order_owner'];pid=cal['pixel_id'].astype(np.int64);bid=cal['bin_id'].astype(np.int64);w=cal['fraction'].astype(float);assert len(np.unique(pid*40000+bid))==len(pid)
vs=np.bincount(bid,weights=(fine[1].ravel()[pid]+.002+9)*w*w,minlength=40000);vf=np.bincount(bid,weights=(flat_e.ravel()[pid]+.002+9)*w*w,minlength=40000);tab=tables['step0025'];sigma=abs(tab['p'])*np.sqrt(vs/tab['counts']**2+vf/tab['fc']**2);sigma_rel=float(np.max(abs(sigma-tab['sigma']))/np.max(sigma));assert sigma_rel<1e-12
# Blind API challenge: forbid truth/input/renderer/native-ray reads; no S0 is passed in settings.
renderer_sha=sha(folder/'render_uniform_ccd.py');settings=json.loads((folder/'extraction_uniform_step0025.json').read_text(encoding='utf-8'))['settings'];assert not any('S0' in k or 'truth' in k for k in settings);sys.dont_write_bytecode=True;forbidden=[]
def guard(event,args):
 if event=='open' and args and isinstance(args[0],(str,bytes)):
  name=str(args[0]).lower()
  if any(a in name for a in ['input_spectrum','truth_lines','native_anchors','render_uniform_ccd.py','final_config.json']):forbidden.append(name);raise RuntimeError('Forbidden extractor read: '+name)
sys.addaudithook(guard);source=old/'extract_spectrum_v7.py';sp=importlib.util.spec_from_file_location('root_uniform_blind_core',source);mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod);fr=mod.extract_flat_response(flat_e,cal,settings);out=mod.extract_spectrum(fine[1],cal,fr,settings);p_ref=out['power_W_per_nm'];assert np.max(abs(p_ref-tab['p']))/S0<1e-12
scales=[]
for scale in [0.,.5,2.]:
 ans=mod.extract_spectrum(fine[1]*scale,cal,fr,settings);error=float(np.max(abs(ans['power_W_per_nm']-p_ref*scale))/S0);assert error<1e-12;scales.append({'input_scale':scale,'relative_output_linearity_error':error})
assert not forbidden;owned=cal['owner'].ravel()>=0;outside=float(fine[1].ravel()[~owned].sum());account=float(out['science_counts_total'].sum()+out['underflow_e']+out['overflow_e']+outside-fine[1].sum());assert abs(account)/fine[1].sum()<1e-12
report={'status':'INDEPENDENT_UNIFORM_SOURCE_L2_NUMERICAL_CHECKS_PASS','source_S0_W_per_nm':S0,'line_count':0,'frames_and_spectra':metrics,'refinement_comparison':comparison,'noise_diagonal_relative_residual':sigma_rel,'blind_recomputed_csv':True,'forbidden_truth_or_raw_ray_reads':forbidden,'linearity_checks':scales,'outside_mask_science_electrons':outside,'fine_rebinned_electron_account_relative_residual':float(account/fine[1].sum()),'preserved_old_manifest_sha256':sha(old/'final_manifest.json'),'renderer_sha256':renderer_sha,'extractor_driver_sha256':sha(folder/'extract_uniform_spectrum.py'),'frozen_core_sha256':sha(source),'scope':'Newly deposited uniform science images, fixed native optical kernels/calibration and old independently rendered flat. Same-grid coarse cancellation is only an algebraic consistency control. Fine grid differs and is separately rendered. Geometric synthetic/noiseless numerical closure only; no measured power, random-noise validation, pupil-quadrature convergence or spectral-resolution qualification.'}
print(json.dumps({k:v for k,v in report.items()},indent=2))

```

## 实际执行输出

```json
{
  "status": "INDEPENDENT_UNIFORM_SOURCE_L2_NUMERICAL_CHECKS_PASS",
  "source_S0_W_per_nm": 1.2018309886183792e-12,
  "line_count": 0,
  "frames_and_spectra": [
    {
      "tag": "step005",
      "max_science_spectral_step_nm": 0.005,
      "actual_science_spectral_cells": 80045,
      "photoelectron_total": 19360503.33180794,
      "photon_budget_relative_error": -5.995204332975845e-15,
      "detector_power_W": 1.2018309886183688e-10,
      "energy_account_relative_residual": 1.7007722892474096e-13,
      "effective_lambda_min_nm": 200.00249227718606,
      "effective_lambda_max_nm": 599.9970816103082,
      "science_pixel_L1_difference_from_scaled_old_flat": 5.938267634572182e-15,
      "valid_bins": 40000,
      "interior_bins": 39980,
      "interior_relative_rms": 4.4898746753836346e-15,
      "interior_max_abs_relative_error": 2.042810365310288e-14,
      "all_band_max_abs_relative_error": 2.042810365310288e-14,
      "recovered_total_input_equivalent_W": 4.807323954473518e-10,
      "relative_total_power_error": 2.220446049250313e-16,
      "worst_order_rms": {
        "order_m": 101,
        "bins": 257,
        "relative_rms": 5.48894877112523e-15,
        "maximum_absolute_relative_error": 1.8207657603852567e-14
      },
      "worst_join": {
        "join_nm": 518.35162678767,
        "bins": 20,
        "relative_rms": 5.160148935749836e-15,
        "maximum_absolute_relative_error": 1.532107773982716e-14
      },
      "frame_sha256": "101fc3f49bc7bf5a84b269eef3914bb0e879743eac93a88cc5980f093388316e",
      "spectrum_sha256": "cd3b1ed46c25cb5e6b3f9da2ea2c9bd09632bd9ee7607154143acf2a9d185e37"
    },
    {
      "tag": "step0025",
      "max_science_spectral_step_nm": 0.0025,
      "actual_science_spectral_cells": 160046,
      "photoelectron_total": 19360503.331808034,
      "photon_budget_relative_error": -1.1102230246251565e-15,
      "detector_power_W": 1.2018309886183768e-10,
      "energy_account_relative_residual": 8.979733553724863e-13,
      "effective_lambda_min_nm": 200.0012461385929,
      "effective_lambda_max_nm": 599.9987501842869,
      "science_pixel_L1_difference_from_scaled_old_flat": 0.009217879365564062,
      "valid_bins": 40000,
      "interior_bins": 39980,
      "interior_relative_rms": 0.005737043267683749,
      "interior_max_abs_relative_error": 0.0499355789643674,
      "all_band_max_abs_relative_error": 0.0499355789643674,
      "recovered_total_input_equivalent_W": 4.807430672602124e-10,
      "relative_total_power_error": 2.2199071587181152e-05,
      "worst_order_rms": {
        "order_m": 66,
        "bins": 601,
        "relative_rms": 0.012581415268645722,
        "maximum_absolute_relative_error": 0.0499355789643674
      },
      "worst_join": {
        "join_nm": 387.80380967077537,
        "bins": 20,
        "relative_rms": 0.013357258430599893,
        "maximum_absolute_relative_error": 0.03827658734658157
      },
      "frame_sha256": "e68bfc1929104739bec6931913f03ccda87acd57362d24649663c5c0a6b908d1",
      "spectrum_sha256": "a0a75c75692f16da2c07f011c2291d4dc9d9d79cc7cbbeef5e1c1b95d3f681dd"
    }
  ],
  "refinement_comparison": {
    "fine_vs_coarse_power_image_relative_L1": 0.009217879365564023,
    "fine_vs_coarse_total_power_relative_change": 6.661338147750939e-15,
    "fine_vs_coarse_recovered_spectrum_relative_L1": 0.004004431178480956
  },
  "noise_diagonal_relative_residual": 6.145205622291049e-16,
  "blind_recomputed_csv": true,
  "forbidden_truth_or_raw_ray_reads": [],
  "linearity_checks": [
    {
      "input_scale": 0.0,
      "relative_output_linearity_error": 0.0
    },
    {
      "input_scale": 0.5,
      "relative_output_linearity_error": 0.0
    },
    {
      "input_scale": 2.0,
      "relative_output_linearity_error": 0.0
    }
  ],
  "outside_mask_science_electrons": 0.0,
  "fine_rebinned_electron_account_relative_residual": -1.9241701698640794e-16,
  "preserved_old_manifest_sha256": "39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6",
  "renderer_sha256": "b790e20a2fec24f07203ea068e1676bf7a6ecda4aa423819fd463e8f0141d165",
  "extractor_driver_sha256": "e33efe4bbee96b29b208a02d5f3ea0d5f0fe417d40a3e212468fcf816151b109",
  "frozen_core_sha256": "a66ffa885cfaef9c84fc928a28e85e04aee0d0d8b11c64e72558081b245e7b9f",
  "scope": "Newly deposited uniform science images, fixed native optical kernels/calibration and old independently rendered flat. Same-grid coarse cancellation is only an algebraic consistency control. Fine grid differs and is separately rendered. Geometric synthetic/noiseless numerical closure only; no measured power, random-noise validation, pupil-quadrature convergence or spectral-resolution qualification."
}
```
