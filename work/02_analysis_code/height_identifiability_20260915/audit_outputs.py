"""Audit persisted final spectra, source preservation, bounds and coverage records."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from scipy.stats import norm
from scipy.stats import qmc
from model import ACTIVE,LOW,HIGH,NAMES
from run import dump,csvout,sha

def read(p):return json.loads(p.read_text(encoding='utf-8'))

def main():
    p=argparse.ArgumentParser();p.add_argument('--input-dir',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    p.add_argument('--coverage',type=Path,nargs='*',default=[]);p.add_argument('--search',type=Path,nargs='*',default=[])
    a=p.parse_args();root=Path(__file__).resolve().parents[3];out=a.report.resolve()
    source=read(a.input_dir/'design_manifest.json');protected=[]
    for rel,old in source['source_hashes'].items():
        actual=sha(root/rel);protected.append({'path':rel,'expected':old,'actual':actual,'unchanged':old==actual})
    winners=read(out/'largest_verified_witnesses.json');pairchecks=[];parameters=[];theory=[]
    for r in winners:
        path=Path(r['source']);npz=path.with_name(path.name.replace('_pair.json','_spectra.npz'))
        active=ACTIVE[r['stage']];pa=np.array([r['parameters_a'][n] for n in NAMES]);pb=np.array([r['parameters_b'][n] for n in NAMES])
        with np.load(npz,allow_pickle=False) as f:
            w=f['wavelength_nm'];ra=f['spectrum_a'];rb=f['spectrum_b'];rr=f['residual'];ss=f['sigma'];white=f['whitened_residual']
            rho=float(np.linalg.norm((rb-ra)/ss))
            check={'stage':r['stage'],'spectral_points':len(w),'wavelength_first_nm':w[0],'wavelength_last_nm':w[-1],
                   'finite':bool(all(np.all(np.isfinite(v)) for v in [w,ra,rb,rr,ss,white])),
                   'active_bounds_ok':bool(np.all(pa[active]>=LOW[active]-1e-10) and np.all(pb[active]>=LOW[active]-1e-10) and np.all(pa[active]<=HIGH[active]+1e-10) and np.all(pb[active]<=HIGH[active]+1e-10)),
                   'rho_recomputed':rho,'rho_matches':abs(rho-r['rho'])<1e-10,
                   'residual_identity_max_abs':float(np.max(abs(rr-(rb-ra)))),
                   'whitened_identity_max_abs':float(np.max(abs(white-rr/ss))),
                   'grid_guard_pass':r.get('feasible_all_grids',False),'spectra_sha256':sha(npz)}
        cp=path.with_name(path.name.replace('_pair.json','_full_residual.csv'))
        with cp.open(encoding='utf-8-sig',newline='') as f:count=sum(1 for _ in csv.DictReader(f))
        check.update(csv_rows=count,csv_matches_spectral_points=count==len(w));pairchecks.append(check)
        for k in active:parameters.append({'stage':r['stage'],'parameter':NAMES[k],'A':pa[k],'B':pb[k],'lower':LOW[k],'upper':HIGH[k]})
        error=float(norm.cdf(-rho/2))
        theory.append({'stage':r['stage'],'Dh_nm':r['Dh_nm'],'rho':rho,'optimal_equal_prior_two_point_error':error,
            'uniform95_point_accuracy_disproved':{str(d):bool(r['Dh_nm']>2*d and error>.05) for d in [.3,1.,3.]},
            'proof':'If both states admit >=95% probability of point error <=delta and Dh>2delta, nearest-state classification would have <=5% average error, contradicting Phi(-rho/2). No estimator choice is assumed.',
            'assumptions':'Both nuisance vectors physically allowed; common known Gaussian detector covariance; no calibration prior fabricated.'})
    cases=[];coverage_meta=[]
    for folder in a.coverage:
        meta=read(folder/'coverage_manifest.json');coverage_meta.append({'source':str(folder.resolve()),**meta})
        cp=folder/'coverage_cases.json'
        if cp.exists():cases.extend(read(cp))
    if cases:
        if len({(r['stage'],r['realization']) for r in cases})!=len(cases):raise ValueError('Duplicate noise coverage records')
        dump(out/'coverage_cases.json',cases)
    searches=[];seen=set();svd=[];height_bins=[]
    for folder in a.search:
        for path in folder.glob('*_global.json'):
            g=read(path)
            if g['tag'] in seen:continue
            seen.add(g['tag']);searches.append({'tag':g['tag'],'stage':g['stage'],'candidate_evaluations':g['strict_candidate_evaluations'],
                'generations':g['generations'],'full_bounds_except_seed_slab':g['slab'],'local_starts':len(g['fits']),
                'locally_terminated':sum(f['success'] for f in g['fits']),'best_q':min(f['q'] for f in g['fits']),
                'different_target_note':'Each anchor has its own target spectrum; q values across different targets are not a common profile.'})
            # Deterministically reconstruct the actually submitted first DE
            # population from the saved seed and the unchanged SciPy design.
            u=qmc.LatinHypercube(len(ACTIVE[g['stage']]),seed=g['seed']).random(g['population'])[:,0]
            lo,hi=g['slab'] if g['slab'] is not None else (95000.,105000.)
            heights=lo+(hi-lo)*u;edges=np.linspace(95000,105000,11);counts,_=np.histogram(heights,bins=edges)
            for j,n in enumerate(counts):height_bins.append({'tag':g['tag'],'stage':g['stage'],'Air_lower_nm':edges[j],'Air_upper_nm':edges[j+1],'initial_candidates':int(n),
                'scope':'Initial LHS search coverage, NOT exhaustive exclusion of every point in the bin; local refinement may leave seed slab.'})
        for path in folder.glob('*_svd.json'):
            z=read(path);stage=path.name.split('_00')[0] if '_00' in path.name else None
            if stage not in ACTIVE:continue
            active=ACTIVE[stage];v=np.asarray(z['right_singular_vectors']);s=np.asarray(z['singular_values'])
            modes=[]
            for j in [-1,-2,-3]:
                ii=np.argsort(abs(v[j]))[-5:][::-1]
                modes.append({'singular_value':s[j],'top_scaled_parameter_components':[{NAMES[active[i]]:v[j,i]} for i in ii]})
            svd.append({'stage':stage,'source':str(path.resolve()),'weakest_modes':modes,'scope':'scaled local diagnostic only; pair feasibility is the actual decision test'})
    core=[]
    for folder in a.search:
        original=folder/'run_manifest_all.json'
        if original.exists():
            saved=read(original)['source_hashes']
            for name in ['model.py','run.py','cpu_kernels.py']:
                current=sha(Path(__file__).parent/name);core.append({'name':name,'initial':saved[name],'current':current,'unchanged':saved[name]==current})
    audit={'protected_sources':protected,'executed_core_freeze':core,'pair_checks':pairchecks,'coverage_runs':coverage_meta,
           'unique_global_runs':searches,'global_candidate_evaluations_total':sum(g['candidate_evaluations'] for g in searches),
           'final_code_hashes':{p.name:sha(p) for p in Path(__file__).parent.glob('*.py')},
           'passed':all(p['unchanged'] for p in protected+core) and all(p['finite'] and p['active_bounds_ok'] and p['rho_matches'] and p['grid_guard_pass'] and p['csv_matches_spectral_points'] for p in pairchecks),
           'note':'Audit pass is data/numeric provenance, NOT a certified global maximum, full-wave geometry validation or hardware accuracy.'}
    dump(out/'final_audit.json',audit);dump(out/'two_point_accuracy_limits.json',theory);dump(out/'svd_weak_modes.json',svd)
    csvout(out/'worst_pair_parameters.csv',parameters);csvout(out/'height_domain_coverage.csv',height_bins)
    counts={stage:sum(r['stage']==stage for r in cases) for stage in ACTIVE}
    complete=(counts=={'structure':50,'material_axis':10,'geometry':10} and len(searches)==16 and all(r['status']=='complete' for r in coverage_meta) and audit['passed'])
    dump(out/'campaign_manifest.json',{'status':'completed_bounded_campaign_with_scientific_limitations' if complete else 'partial',
         'coverage_draw_counts':counts,'global_runs':len(searches),'global_candidate_evaluations':audit['global_candidate_evaluations_total'],
         'original_all_run_was_replaced':True,'original_stop_audit':str((a.search[0]/'campaign_stop_audit.json').resolve()) if a.search else None,
         'core_physics_freeze_passed':all(r['unchanged'] for r in protected+core),'final_pair_audit_passed':audit['passed'],
         'not_certified':['global maximum Dh','first-layer global uniqueness','nominal 95% coverage of nuisance models','real-system or full-wave wedge accuracy'],
         'resource_note':'GPU jobs canceled before execution; strict CPU batch implementation used. No source/result files deleted.'})
    print(json.dumps({'audit_passed':audit['passed'],'pairs':len(pairchecks),'global_runs':len(searches),'global_candidates':audit['global_candidate_evaluations_total'],'coverage_records':len(cases)},indent=2))

if __name__=='__main__':main()
