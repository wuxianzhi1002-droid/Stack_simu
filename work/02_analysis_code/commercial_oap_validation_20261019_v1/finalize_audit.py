"""Read actual vendor models/rays/ZBF and freeze a local evidence inventory.

No OpticStudio connection, job submission, edits to prior outputs or deletion.
Qualified controls stay distinct from incomplete commercial/full-path physics.
"""
from pathlib import Path
import argparse,ast,hashlib,importlib.metadata,json,platform,sys
import numpy as np
from import_vendor import PREVIOUS,sha
sys.path.insert(0,str(PREVIOUS))
from zbf_reader import read_zbf

ROOT=Path(__file__).resolve().parents[3]
CODE=Path(__file__).resolve().parent
RESULT=ROOT/'work/04_results_and_datasets/commercial_oap_validation_20261019_v1'
REFERENCE=ROOT/'work/05_reference_materials/commercial_oap_20261019_v1'


def load(path):return json.loads(path.read_text(encoding='utf-8'))


def ray_audit(folder):
    rows=[]
    for p in sorted(folder.rglob('*.npz')):
        with np.load(p,allow_pickle=False) as d:
            if 'raw_rays' not in d:continue
            r=d['raw_rays'];m=d['mirror_raw_rays'];M=d['global_matrix_mirror'];I=d['global_matrix_image']
            valid=(r[:,0]==1)&(r[:,2]==0)&(r[:,3]==0)
            angles=np.arctan2(r[:,7:9]*[1.,-1.],-r[:,9,None])
            pm=m[:,4:7]@M[:9].reshape(3,3).T+M[9:]
            pi=r[:,4:7]@I[:9].reshape(3,3).T+I[9:]
            dm=m[:,7:10]@M[:9].reshape(3,3).T
            lengths=np.sum((pi-pm)*dm,axis=1)
            source=d['source_mm'];center=bool(np.all(source==0.))
            passed=bool(valid.all() and np.isfinite(r).all() and np.all(lengths>0.) and np.allclose(lengths,d['signed_forward_lengths_mm'],rtol=0,atol=1e-10))
            if center:passed=passed and bool(np.max(abs(angles))<1e-10)
            rows.append({'path':str(p),'sha256':sha(p),'source_mm':source.tolist(),'rays':len(r),
                         'center':center,'mean_angle_rad_xy':np.mean(angles,axis=0).tolist(),
                         'rms_angle_rad_xy':np.std(angles,axis=0).tolist(),'min_forward_length_mm':float(lengths.min()),'pass':passed})
    return rows


def pop_audit(folder):
    r=load(folder/'lossless_report.json');rows=[]
    for c in r['cases']:
        final=[x for x in c['files'] if Path(x['path']).stem.endswith('_'+c['polarization'])]
        if len(final)!=1:raise ValueError('Final ZBF ambiguous')
        item=final[0];f=read_zbf(item['path']);inten=abs(f['Ex'])**2+abs(f['Ey'])**2
        w=[];centroid=[]
        for axis,coordinate in ((0,f['x_m']),(1,f['y_m'])):
            marginal=inten.sum(axis=axis);mean=float(np.dot(coordinate,marginal)/marginal.sum())
            centroid.append(mean);w.append(float(2*np.sqrt(np.dot((coordinate-mean)**2,marginal)/marginal.sum())))
        passed=sha(item['path'])==item['sha256'] and abs(f['raw_power_sum']-1.)<1e-9 and c['power_control_pass']
        rows.append({'wavelength_nm':c['wavelength_nm'],'polarization':c['polarization'],'grid':c['grid'],
                     'power_W':f['raw_power_sum'],'gaussian_second_moment_w_m_xy':w,'centroid_m_xy':centroid,
                     'dx_m':f['dx_m'],'dy_m':f['dy_m'],'pass':bool(passed)})
    return rows


def main(output,replay):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False)
    report={'date':'2026-10-19','environment':{'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
             **{name:importlib.metadata.version(name) for name in ('numpy','scipy','pythonnet','clr_loader','matplotlib')}},
            'cwd':str(ROOT),'randomness':'None: fixed deterministic pupil and source offsets, analytic matching, FFT controls',
            'remote_job':'None: own local standalone OpticStudio only','source_checks':[],'vendor_checks':[]}
    for p in sorted(CODE.glob('*.py')):
        ast.parse(p.read_text(encoding='utf-8-sig'));report['source_checks'].append({'path':str(p),'sha256':sha(p),'ast_pass':True})
    vendor=load(REFERENCE/'models_01/model_manifest.json')
    for product in vendor['products']:
        for item in product['downloads']:
            p=Path(item['local'])
            report['vendor_checks'].append({'path':str(p),'sha256':sha(p),'matches_download':sha(p)==item['sha256']})
    imp=load(RESULT/'import_01/import_report.json');report['import_controls']=[]
    for product in imp['products']:
        for p in sorted(Path(product['loaded_copy']).parent.glob('focus_*.npz')):
            with np.load(p,allow_pickle=False) as d:
                ray=d['rays'];valid=(ray[:,0]==1)&(ray[:,2]==0)&(ray[:,3]==0)
                error=float(np.max(np.linalg.norm(ray[:,4:6],axis=1)))
                passed=bool(valid.all() and np.isfinite(ray).all() and error<1e-9)
                report['import_controls'].append({'path':str(p),'rays':len(ray),'max_radius_mm':error,'pass':passed})
    report['derived_ray_controls']=ray_audit(RESULT/'freeform_03')
    report['polarized_lossless_controls']=pop_audit(RESULT/'pop_lossless_02')+pop_audit(RESULT/'pop_lossless_03')
    report['matching_and_disk']=load(RESULT/'matching_01/matching_and_disk_report.json')
    report['correction']='Old freeform/pop report ideal MIRROR wording is wrong for polarized propagation without coating; n=0.7-7i default Al applies. I.0 in new runs is artificial R=1, not commercial DUV.'
    report['qualification']={'vendor_import_focus':len(report['import_controls'])==6 and all(x['pass'] for x in report['import_controls']),
         'interior_geometric_collimation':len(report['derived_ray_controls'])==6 and all(x['pass'] for x in report['derived_ray_controls']),
         'polarized_lossless_power':len(report['polarized_lossless_controls'])==8 and all(x['pass'] for x in report['polarized_lossless_controls']),
         'independent_ideal_disk_fft':report['matching_and_disk']['ideal_disk_fft_control_pass'],
         'commercial_clear_boundary':False,'commercial_complex_coating':False,'sampled_full_complex_field_convergence':False,
         'real_EQ99X_radiometry_coherence':False,'RF_port_absolute_phase':False,'complete_optical_path':False}
    report['replay_checks']=[]
    if replay:
        replay=replay.resolve()
        report['replay_controls']=ray_audit(replay/'geometry')+pop_audit(replay/'lossless_512')
        for p in sorted((RESULT/'pop_lossless_02').rglob('*.ZBF')):
            relative=p.relative_to(RESULT/'pop_lossless_02');q=replay/'lossless_512'/relative.parent/p.name.replace('pop_lossless_02','lossless_512')
            f,g=read_zbf(p),read_zbf(q)
            arrays_equal=all(np.array_equal(f[k],g[k]) for k in ('Ex','Ey','x_m','y_m'))
            report['replay_checks'].append({'original':str(p),'replay':str(q),'byte_equal':sha(p)==sha(q),'arrays_exact':arrays_equal})
        report['replay_control_pass']=len(report['replay_checks'])==24 and all(x['arrays_exact'] for x in report['replay_checks']) and all(x['pass'] for x in report['replay_controls'])
    inventory=[]
    for folder in (CODE,REFERENCE,RESULT,PREVIOUS):
        for p in sorted(folder.rglob('*')):
            if not p.is_file() or '__pycache__' in p.parts or output in p.parents:continue
            if folder==PREVIOUS and p.name not in ('connect_probe.py','zbf_reader.py'):continue
            inventory.append({'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)})
    report['artifact_inventory']=inventory
    report['controls_audit_pass']=bool(all(x['matches_download'] for x in report['vendor_checks']) and all(report['qualification'][k] for k in ('vendor_import_focus','interior_geometric_collimation','polarized_lossless_power','independent_ideal_disk_fft')) and (not replay or report['replay_control_pass']))
    (output/'delivery_audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k in ('qualification','controls_audit_pass','replay_control_pass')},indent=2))
    return 0 if report['controls_audit_pass'] else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--replay',type=Path)
    args=p.parse_args();sys.exit(main(args.output,args.replay))
