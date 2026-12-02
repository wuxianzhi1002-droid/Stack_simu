"""Serialize already saved GPU arrays for the page; no optical model here."""
import json,io
from pathlib import Path
import numpy as np
from settings import *
def build(p,axis,spectra,report,kind='simulate',observed=None,residual=None,archived=False,provenance=None,centers_override=None,diameter_override=None):
    axis=np.asarray(axis);spectra=np.asarray(spectra)
    assert axis.ndim==1 and spectra.shape==(5,len(axis)) and np.isfinite(axis).all() and np.isfinite(spectra).all()
    centers=roi_centers(p) if centers_override is None else np.asarray(centers_override,dtype=np.float64).tolist();diameter=p['roi_um'] if diameter_override is None else float(diameter_override);channels=[]
    for i,(name,(x,y)) in enumerate(zip(CHANNELS,centers)):
        channels.append({'id':name,'x_um':x,'y_um':y,'diameter_um':diameter,'spectrum':spectra[i].tolist(),
                         'center_gap_um':p['gap_um']+x*np.tan(np.deg2rad(p['beta_x_deg']))+y*np.tan(np.deg2rad(p['beta_y_deg']))})
    result={'parameters':p,'wavelength_nm':axis.tolist(),'spectrum':spectra[0].tolist(),'roi_channels':channels,
        'roi_count':5,'plane_spectrum':None,'random_noise':False,'task_kind':kind,
        'elapsed_seconds':None if archived else report.get('elapsed_seconds',report.get('total_seconds')),
        'kernel_version':VERSION,'execution_backend':'GPU-cloud4090','provenance':provenance,
        'validation':{'status':'unverified','source_model_id':VERSION,'native_model_sha256':'1f5f50d90fe26dcc90253b4a5b7c08908718891e5a14ca872a1e2d572c08eebc',
                      'original_field_sampling_pass':False,'finite_source_convergence_pass':False,'actual_apparatus_qualified':False},
        'checks':{'status':'archived' if archived else 'unverified','description':'修正OAP历史参考谱，非当前表单新计算' if archived else '云主机GPU计算已完成；工程参考，未获整机/采样收敛认证'},
        'warnings':WARNINGS.copy(),'numerical_report':report}
    if observed is not None:
        assert np.array_equal(residual,spectra-observed)
        result.update(observed_spectra=observed.tolist(),residual_spectra=residual.tolist(),inverse_summary=report)
        result['warnings']+=['七参数近似TMM/局部楔角/圆ROI平均，不是完整空间候选反演；有限预算非唯一性。']
    return result
def assemble(collection,request):
    out=collection/'output'
    if request['kind']=='simulate':
        r=json.loads((out/'report.json').read_text())
        array_path=out/f"fullband_GH{request['parameters']['source_order']}.npz"
        with np.load(array_path,allow_pickle=False) as z:
            return build(request['parameters'],z['wavelength_nm'],z['roi_spectra'],r,provenance={'array_sha256':sha(array_path),'collection':str(collection)})
    r=json.loads((out/'report.json').read_text());fit=r['best']['parameters'];p=dict(DEFAULT)
    p.update(dict(zip(('gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm'),fit)))
    with np.load(out/'inverse_result/joint_spectra.npz',allow_pickle=False) as z:
        with np.load(out/'observations.npz',allow_pickle=False) as obs:centers=obs['roi_centers_um'];diam=float(obs['roi_diameter_um'])
        return build(p,z['wavelength_nm'],z['predicted'],r,'invert_unknown',z['observed'],z['residual'],provenance={'array_sha256':sha(out/'inverse_result/joint_spectra.npz'),'collection':str(collection)},centers_override=centers,diameter_override=diam)
def reference():
    f=PRIOR/'collection_20261021_111120/output/fullband_job_stream01/fullband_GH5.npz'
    assert sha(f)=='e1d0efb72eb333c9a9605559caddd56ae3fa29435b5721c35bd95d603f7a6646'
    r=json.loads(f.with_name('fullband_report.json').read_text())
    with np.load(f,allow_pickle=False) as z:return build(dict(DEFAULT),z['wavelength_nm'],z['roi_spectra'],r,archived=True,provenance={'path':str(f),'sha256':sha(f)})
def observation(data):
    validation=data.get('validation',{})
    if validation.get('source_model_id')!=VERSION:raise ValueError('只接受修正OAP内核的光谱元数据；旧光路/旧理想入射谱不能静默混用')
    if data.get('inverse_summary') or data.get('is_fit'):raise ValueError('不能用拟合预测当原始观测再次拟合')
    axis=np.asarray(data['wavelength_nm'],dtype=np.float64);values=np.asarray(data['spectra'],dtype=np.float64)
    expected=200+np.arange(20001)*.02
    if axis.shape!=(20001,) or not np.allclose(axis,expected,atol=1e-10,rtol=0) or values.shape!=(5,20001) or not np.isfinite(values).all():raise ValueError('七参数反演要求200–600nm、0.02nm、五ROI完整有限光谱；不自动重采样')
    if data.get('roi_ids')!=CHANNELS:raise ValueError('ROI通道次序不匹配')
    centers=np.asarray(data.get('roi_centers_um'),dtype=np.float64);diam=float(data.get('roi_diameter_um',200.))
    if centers.shape!=(5,2) or not np.isfinite(centers).all() or not 0<diam<=800:raise ValueError('ROI坐标或直径无效')
    return {'wavelength_nm':axis,'spectra':values,'roi_centers_um':centers,'roi_diameter_um':diam,'na':float(data.get('na',.0125))}
def read_upload(raw):
    import zipfile
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if sum(i.file_size for i in z.infolist())>20_000_000:raise ValueError('NPZ解压超过20MB')
    with np.load(io.BytesIO(raw),allow_pickle=False) as z:
        if 'observed_spectra' in z.files:raise ValueError('上传文件是拟合结果，不是原始光谱')
        return observation({'wavelength_nm':z['wavelength_nm'],'spectra':z['roi_spectra'],
          'roi_ids':z['roi_ids'].tolist(),'roi_centers_um':z['roi_centers_um'],
          'roi_diameter_um':float(z['roi_diameter_um'].item()) if 'roi_diameter_um' in z.files else 200.,
          'na':float(z['na'].item()) if 'na' in z.files else .0125,
          'validation':json.loads(str(z['validation_json'].item()))})
