"""Read persisted actual arrays, compare like-for-like controls, freeze evidence.

This does not generate/approve a 200-600nm spectrum. Missing scientific gates
remain NOT EXECUTED, not implied passed by process success.
"""
from pathlib import Path
import argparse,ast,datetime,hashlib,importlib.metadata,json,platform,sys
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def compare(a,b):
    a={(r['wave_nm'],r['pol']):r for r in load(a)['cases']}
    b={(r['wave_nm'],r['pol']):r for r in load(b)['cases']};rows=[]
    for key in sorted(set(a)&set(b)):
        error=float(np.max(abs(np.asarray(a[key]['ratio'])-b[key]['ratio'])) )
        rows.append({'wave_nm':key[0],'pol':key[1],'ratio_max_abs':error,'pass':error<2e-5})
    return {'comparisons':rows,'max_abs':max(r['ratio_max_abs'] for r in rows),'pass':all(r['pass'] for r in rows)}

def main(result,out):
    result=result.resolve();out=out.resolve();out.mkdir(parents=True,exist_ok=False)
    report={'time':datetime.datetime.now().astimezone().isoformat(),'fullband_generated':False,
            'fullband_qualified':False,'measured_source_qualified':False,'commercial_DUV_coating_qualified':False,
            'source_ensemble_executed':False,'web_modified':False,'remote_job_submitted':False,
            'spatial_spectral_threshold':2e-5,'sources':{p.name:sha(p) for p in HERE.iterdir() if p.is_file()},
            'environment':{'executable':sys.executable,'python':sys.version,'platform':platform.platform(),
                           **{p:importlib.metadata.version(p) for p in ('numpy','scipy','finufft','matplotlib')}}}
    for p in HERE.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    report['syntax_files']=len(list(HERE.glob('*.py')))
    report['RF_grid_512_to_1024']=compare(result/'cavity_single_stop_04/smoke_report.json',result/'cavity_single_stop_06/smoke_report.json')
    report['upstream_window_3p2_to_6p4']=compare(result/'cavity_single_stop_04/smoke_report.json',result/'cavity_single_stop_05/smoke_report.json')
    report['historical_double_stop_effect']=compare(result/'cavity_smoke_01/smoke_report.json',result/'cavity_single_stop_04/smoke_report.json')
    analytic=load(result/'analytic_tests_01/tests.json');report['analytic_controls']=analytic
    report['readback']=[]
    for folder in ('cavity_smoke_01','cavity_smoke_02','cavity_sampling_03','cavity_single_stop_04','cavity_single_stop_05','cavity_single_stop_06'):
        for path in sorted((result/folder).glob('*.npz')):
            with np.load(path,allow_pickle=False) as data:
                checks={k:{'shape':list(data[k].shape),'finite':bool(np.isfinite(data[k]).all())} for k in data.files}
                r=np.real(np.einsum('i,rij,j->r',np.exp(1j*np.arange(13)*float(data['phi'])),data['raw_gram'],np.exp(-1j*np.arange(13)*float(data['phi']))))/data['reference']
                err=float(np.max(abs(r-data['ratio'])))
            report['readback'].append({'file':str(path),'sha256':sha(path),'arrays':checks,'Gram_ratio_closure_max_abs':err,'pass':all(c['finite'] for c in checks.values()) and err<1e-12})
    power=[]
    for label in ('split_single_stop_04','split_single_stop_05'):
        for row in load(result/label/'split_report.json')['cases']:
            power.append({'label':label,'wave':row['wavelength_nm'],'pol':row['polarization'],
                          'input_W':row['stop']['stop_power_W'],'RF_W':row['downstream']['final']['power_W'],
                          'input_readback_relative':row['downstream']['input_plane_power_relative_error']})
    report['single_stop_power_checks']=power
    report['sampled_numerical_controls_pass']=all(report[k]['pass'] for k in ('RF_grid_512_to_1024','upstream_window_3p2_to_6p4')) and analytic['pass'] and all(r['pass'] for r in report['readback'])
    report['pending']=['Authorize explicitly labeled Al / Gaussian-source / ideal-receiver engineering approximations, or obtain actual DUV Jones and source input data',
                       'Actual nonmeridional POP beam-axis and source-point registration controls',
                       'Independent incoherent source modes and quadrature convergence',
                       'Fullband native-field interpolation and independent spectral holdouts',
                       'Full 200-600nm five-ROI powers through retained strict instrument and readback']
    report['primary_source_url_correction']={'earlier_PARTS_metadata_url_unused':'nominal_train.py contains an erroneous OAP product-page slug; no optical model was downloaded using it',
                       'actual_collected_OAP_page':'https://www.edmundoptics.com/p/254mm-dia-x-2032mm-efl-enhanced-deep-uv-duv-90-off-axis-mirror/51231/'}
    reports={str(p.relative_to(result)):sha(p) for p in result.glob('**/*.json') if out not in p.parents}
    report['input_reports_sha256']=reports
    (out/'delivery_audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,3,figsize=(10,6),layout='constrained')
    for j,w in enumerate((200,400,600)):
        with np.load(result/f'cavity_single_stop_04/{w}nm_x.npz') as data:
            e=data['rf_field'];extent=[data['x_m'][0]*1e3,data['x_m'][-1]*1e3,data['y_m'][0]*1e3,data['y_m'][-1]*1e3]
            intensity=np.sum(abs(e)**2,axis=0);intensity/=intensity.max();phase=np.angle(e[0]);phase[intensity<.02]=np.nan
            im=axes[0,j].imshow(intensity,origin='lower',extent=extent,vmin=0,vmax=1,cmap='inferno');axes[0,j].set_title(f'{w} nm / relative intensity')
            ip=axes[1,j].imshow(phase,origin='lower',extent=extent,vmin=-np.pi,vmax=np.pi,cmap='twilight');axes[1,j].set_title('Ex phase (rad), wrapped')
            for ax in axes[:,j]:ax.set(xlabel='RF x (mm)',ylabel='RF y (mm)')
    fig.colorbar(im,ax=axes[0].tolist(),shrink=.8);fig.colorbar(ip,ax=axes[1].tolist(),shrink=.8)
    fig.suptitle('Nominal commercial illumination branch / center coherent x mode\nAl proxy, actual plates; NOT an EQ99X ensemble or full-band spectrum')
    fig.savefig(out/'nominal_RF_fields.png',dpi=160);plt.close(fig)
    print(json.dumps({k:report[k] for k in ('RF_grid_512_to_1024','upstream_window_3p2_to_6p4','historical_double_stop_effect','sampled_numerical_controls_pass','fullband_generated')},indent=2))
    return 0 if report['sampled_numerical_controls_pass'] else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--results',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();sys.exit(main(a.results,a.output))
