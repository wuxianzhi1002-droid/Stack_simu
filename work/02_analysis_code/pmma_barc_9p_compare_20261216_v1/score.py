"""Unseal truth only after all blinded solutions have been fingerprinted."""
from physics import *
from design import csv_rows
from run_cases import check_plan_seal, path_pair, FULL
import collections
import math

CUTS={.5:'p5',1.:'1',1.5:'1p5',2.:'2'}


def score_case(key,task,truth,fit,prior,obs,centers,method,condition):
    result=fit['results'][method]
    actual=np.asarray(truth['theta'])
    est=np.asarray(result['parameters'])
    _,lo,hi,_=dimensions(task['stack'])
    lo[[0,-1]]=[90.,-10.]
    hi[[0,-1]]=[110.,10.]
    assert len(actual)==len(est)==len(lo)
    names=['L0','beta_x','beta_y',*[x for x in LAYERS if task['stack']!='four' or x!='BARC'],'dz_arm']
    conv=np.ones(len(est))
    conv[[0,-1]]=1e3
    errors=(est-actual)*conv
    delta_roi=errors[0]+centers@(np.tan(np.deg2rad(est[1:3]))-np.tan(np.deg2rad(actual[1:3])))
    max_roi=float(np.max(np.abs(delta_roi)))
    bound_tol=np.array([1e-4,1e-6,1e-6,*([cb.BOUNDARY_TOL_NM]*(len(est)-4)),1e-4])
    near=(np.abs(est-lo)<=bound_tol)|(np.abs(est-hi)<=bound_tol)
    fringe=bool(abs(errors[0])>cb.FRINGE_SKIP_NM)
    successful=bool(result['success'] and not result['fallback'] and np.all(np.isfinite(est)))
    film_ok=successful and not (fringe or near[3:-1].any())
    row=dict(key=key,stage=task['stage'],stack=task['stack'],K=task['K'],condition=condition,
             method=method,case=task['case'],seed=task['seed'],delta_T_K=truth['delta_T_K'],
             fit_seconds=fit['seconds'],solver_success=successful,solver_status=result['status'],
             fallback=result['fallback'],saturation=int(obs['saturation_count']),
             rmse=result['rmse'],chi2=result['chi2'],fringe_skip=fringe,
             boundary_hit=bool(near.any()),film_boundary_hit=bool(near[3:-1].any()),
             geometry_roi_max_nm=max_roi,pass_geometry_roi_1nm=bool(successful and max_roi<1.),
             pass_geometry_v4=bool(successful and abs(errors[0])<1.
                                    and np.max(np.abs(errors[1:3]))<.002),
             pass_dz_1nm=bool(successful and abs(errors[-1])<1.),
             max_film_error_nm=float(np.max(np.abs(errors[3:-1]))))
    for i,roi_error in enumerate(delta_roi):
        row[f'roi{i}_signed_nm']=float(roi_error)
    for i,name in enumerate(names):
        row[f'true_{name}']=float(actual[i])
        row[f'est_{name}']=float(est[i])
        row[f'signed_{name}']=float(errors[i])
        row[f'abs_{name}']=float(abs(errors[i]))
        row[f'bound_{name}']=bool(near[i])
    for threshold,suffix in CUTS.items():
        row[f'pass_abs_only_films_{suffix}nm']=bool(row['max_film_error_nm']<threshold)
        row[f'pass_films_{suffix}nm']=bool(film_ok and row['max_film_error_nm']<threshold)
        row[f'pass_joint_v4_{suffix}nm']=row[f'pass_films_{suffix}nm'] and row['pass_geometry_v4']
        for name in names[3:-1]:
            row[f'pass_{name}_{suffix}nm']=bool(successful and not (fringe or row[f'bound_{name}'])
                                               and row[f'abs_{name}']<threshold)
    if method=='A11':
        for i,name in enumerate(names[3:-1]):
            row[f'prior_{name}']=float(prior[i])
            row[f'prior_minus_true_{name}']=float(prior[i]-actual[3+i])
        row['prior_uses_truth_in_generator']=task['stage']=='M4'
    if task['stage']=='M2':
        row['closure_pass']=bool(successful and result['rmse']<1e-8 and
                                 max_roi<1e-3 and np.max(np.abs(errors[3:]))<1e-3)
        trial=fit['results']['A00']
        approx=np.asarray(trial['parameters'])
        row.update(analytic_envelope_rmse=trial['rmse'],
                   analytic_envelope_signed_L0_nm=float((approx[0]-actual[0])*1000.),
                   analytic_envelope_max_film_nm=float(np.max(np.abs(approx[3:-1]-actual[3:-1]))))
    return row


def distribution(values):
    a=np.asarray(values,dtype=float)
    return dict(n=len(a),median=float(np.median(a)),q95=float(np.quantile(a,.95)),
                maximum=float(a.max()),mean=float(a.mean()))


def group_rows(rows):
    groups=collections.defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in ('stage','stack','K','condition'))].append(row)
    summary=[]
    for (stage,stack,k,condition),cases in sorted(groups.items()):
        flags=[name for name in cases[0] if name.startswith('pass_') or name in
               ('solver_success','fallback','fringe_skip','boundary_hit','film_boundary_hit','closure_pass')]
        stats=[name for name in cases[0] if name.startswith('abs_') or name in
               ('max_film_error_nm','geometry_roi_max_nm','rmse','fit_seconds')]
        counts={}
        for name in flags:
            count=sum(bool(r[name]) for r in cases)
            counts[name]={'k':count,'n':len(cases),'wilson95':cb.wilson_ci_95(count,len(cases))}
        summary.append(dict(stage=stage,stack=stack,K=k,condition=condition,n=len(cases),
                            counts=counts,distributions={a:distribution([r[a] for r in cases]) for a in stats}))
    return summary


def paired_checks(plan):
    checks=[]
    for key,task in plan.items():
        if task['stack']!='five':
            continue
        other=key.replace('__five__','__four__')
        with np.load(path_pair(key)[0],allow_pickle=False) as a, np.load(path_pair(other)[0],allow_pickle=False) as b:
            names=['wave_nm','opd_nom_nm','opd_true_nm','rel_dk','abs_dk','ppm_cav','ppm_ref','centers_nm',
                   'e2_field_factor','lamp_gray','lamp_color']
            equality={k:bool(np.array_equal(a[k],b[k])) for k in names if k in a or k in b}
            equality['common_theta_drift']=bool(np.array_equal(np.delete(a['theta_drift'],4),b['theta_drift']))
            if 'monitor_codes' in a:
                for z in (a,b):
                    assert np.all((z['monitor_codes']>=0)&(z['monitor_codes']<=65535))
            if not all(equality.values()):
                raise ValueError(f'Pair inputs diverge: {key} {equality}')
            checks.append(dict(five=key,four=other,checks=equality))
    return checks


def main():
    plan=read(OUT/'plan.json')
    check_plan_seal(solver_only=True)
    observed=read(OUT/'observation_seal.json')
    assert set(plan)==set(observed)
    # All solutions are present, then written to an independent index before score_truth is read.
    sol_hash={key:cb.file_sha256(path_pair(key)[1]) for key in plan}
    seal=OUT/'solution_seal_before_score.json'
    if seal.exists():
        assert read(seal)==sol_hash
    else:
        write(seal,sol_hash)
    check_plan_seal()
    truth=read(OUT/'score_truth.json')
    priors=read(OUT/'a11_prior_centers.json')
    geom=cb.load_frozen_bundle()['geometry']
    rows=[]
    for key,task in sorted(plan.items()):
        obs_path,fit_path=path_pair(key)
        if cb.file_sha256(obs_path)!=observed[key]:
            raise ValueError(f'Observation changed: {key}')
        fit=read(fit_path)
        if fit['observation_sha256']!=observed[key] or fit['trace']['profile']['gap_evaluations']!=102400:
            raise ValueError(f'Invalid fit evidence: {key}')
        with np.load(obs_path,allow_pickle=False) as obs:
            for method,condition in task['variants'].items():
                rows.append(score_case(key,task,truth[key],fit,priors.get(key),obs,
                                       np.asarray(geom['centers_nm']),method,condition))
    pairs=paired_checks(plan)
    verify_upstream(OUT/'frozen_input_hashes.json')
    counts=collections.Counter(row['stage'] for row in rows)
    assert counts=={'M2':4,'M3':400,'M4':60},counts
    for stage in counts:
        csv_rows(OUT/f'{stage.lower()}_cases.csv',[r for r in rows if r['stage']==stage])
    write(OUT/'all_scored_cases.json',rows)
    groups=group_rows(rows)
    write(OUT/'group_summary.json',groups)
    summary_rows=[]
    for grp in groups:
        for metric,datum in grp['counts'].items():
            summary_rows.append({**{x:grp[x] for x in ('stage','stack','K','condition')},'metric':metric,
                                 'count':datum['k'],'n':datum['n'],'ci_lower':datum['wilson95'][0],
                                 'ci_upper':datum['wilson95'][1]})
    csv_rows(OUT/'wilson_summary.csv',summary_rows)
    keyed={(r['stage'],r['K'],r['condition'],r['case'],r['stack']):r for r in rows}
    pair_scores=[]
    for r in rows:
        if r['stack']!='five':
            continue
        k=(r['stage'],r['K'],r['condition'],r['case'],'four')
        other=keyed[k]
        compare={f'delta_abs_{name}_five_minus_four':r[f'abs_{name}']-other[f'abs_{name}']
                 for name in ('L0','PMMA','PSS','SOC','TiO2','dz_arm')}
        pair_scores.append({**dict(zip(('stage','K','condition','case'),k[:4])),**compare,
                            'five_film_max_error_nm':r['max_film_error_nm'],
                            'four_film_max_error_nm':other['max_film_error_nm'],
                            'five_solver_success':r['solver_success'],
                            'four_solver_success':other['solver_success'],
                            'five_fringe_skip':r['fringe_skip'],'four_fringe_skip':other['fringe_skip']})
    csv_rows(OUT/'paired_errors.csv',pair_scores)
    write(OUT/'paired_perturbations.json',pairs)
    print('Scored',dict(counts),'paired',len(pairs),flush=True)


if __name__=='__main__':
    main()
