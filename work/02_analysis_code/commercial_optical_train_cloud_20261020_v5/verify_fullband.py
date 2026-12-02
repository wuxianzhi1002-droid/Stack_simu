"""Read every returned full-spectrum array and distinguish generation from qualification."""
import argparse,json
from pathlib import Path
import numpy as np
from collect_nodes import OUT,sha,save
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--collection',type=Path,required=True);p.add_argument('--run-id',required=True);a=p.parse_args()
    stage=a.collection/'output'/('fullband_job_'+a.run_id)
    report=json.loads((stage/'fullband_report.json').read_text())
    assert (a.collection/'logs'/f'{a.run_id}.exit').read_text().split()[0]=='0'
    assert report['generated'] and report['full_ILS'] and report['output_shape']==[5,20001]
    instrument=OUT/'immutable_nodes_1718321_v2/data/instrument.npz'
    with np.load(instrument,allow_pickle=False) as d:axis=d['axis_nm'].copy();internal=d['internal_nm'].copy()
    results={};checks={}
    for order in (3,5,7):
        path=stage/f'fullband_GH{order}.npz'
        if not path.exists():continue
        with np.load(path,allow_pickle=False) as d:
            assert set(d.files)=={'wavelength_nm','roi_spectra','internal_wavelength_nm','raw_sample','raw_reference',
                                 'detected_sample','detected_reference','knots_nm','raw_node_Gram','raw_node_reference'}
            arrays={}
            for name in d.files:
                x=d[name];assert np.isfinite(x).all()
                assert x.dtype==('complex128' if name=='raw_node_Gram' else 'float64'),(name,x.dtype)
                arrays[name]={'shape':list(x.shape),'dtype':str(x.dtype)}
            assert np.array_equal(d['wavelength_nm'],axis) and len(axis)==20001
            assert np.array_equal(d['internal_wavelength_nm'],internal)
            assert np.all(np.diff(axis)>0) and abs(axis[0]-200)<1e-10 and abs(axis[-1]-600)<1e-10
            assert d['roi_spectra'].shape==d['detected_sample'].shape==d['detected_reference'].shape==(5,20001)
            assert d['raw_sample'].shape==d['raw_reference'].shape==(5,len(internal))
            n=len(d['knots_nm']);assert d['raw_node_Gram'].shape==(n,5,13,13) and d['raw_node_reference'].shape==(n,5)
            assert np.all(d['raw_reference']>0) and np.all(d['detected_reference']>0)
            assert np.all(d['raw_sample']>=0) and np.all(d['detected_sample']>=0)
            closure=float(np.max(abs(d['roi_spectra']-d['detected_sample']/d['detected_reference'])))
            assert closure<1e-10
            results[order]=d['roi_spectra'].copy()
        check=report['spectral_checks'][str(order)]
        assert len(check['holdouts'])==8 and check['holdout_max_abs_R']==max(r['max_abs_R'] for r in check['holdouts'])
        assert check['spectral_pass']==(check['holdout_max_abs_R']<2e-5)
        checks[str(order)]={'sha256':sha(path),'arrays':arrays,'detected_power_ratio_closure':closure,
                            'holdout_max_abs_R':check['holdout_max_abs_R'],'holdout_pass':check['spectral_pass']}
    assert 5 in results and report['selected_order']==max(results)
    csv=np.loadtxt(stage/'spectrum.csv',delimiter=',',skiprows=1)
    assert csv.shape==(20001,6) and np.array_equal(csv[:,0],axis)
    assert np.array_equal(csv[:,1:].T,results[report['selected_order']])
    if 3 in results:
        delta=float(np.max(abs(results[3]-results[5])))
        assert abs(delta-report['quadrature']['3_to_5']['max_abs_R'])<1e-14
    complete7=7 in results
    assert report['finite_source_convergence_pass']==bool(complete7 and np.max(abs(results[5]-results[7]))<2e-5)
    verified={'array_readback_pass':True,'checks':checks,'CSV_readback_pass':True,'output_shape':[5,20001],
              'full_spectrum_generated':True,'nominal_spectral_holdout_pass':checks['5']['holdout_pass'],
              'finite_source_convergence_pass':report['finite_source_convergence_pass'],
              'actual_apparatus_qualified':False,'experimental_precision_qualified':False,
              'scientific_qualification_pass':checks['5']['holdout_pass'] and report['finite_source_convergence_pass'],
              'run_id':a.run_id,'engineering_approximations':report['approximations']}
    save(OUT/(a.run_id+'_readback.json'),verified)
    print(json.dumps(verified),flush=True)
