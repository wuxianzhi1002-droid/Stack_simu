"""Independent local readback of every ZBF, intensity text and Gaussian controls.

Raw cell-power amplitudes are not SI electric fields. No resampling, fitted
quadratic phase, fitted waist or fitted normalization is used for comparisons.
Only an overall phase piston is removed from complex-field comparisons.
"""
from pathlib import Path
import argparse, hashlib, json, re, struct, sys, datetime
import numpy as np
from zbf_reader import read_zbf


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def complex_error(actual, reference):
    piston = np.angle(np.vdot(reference, actual))
    return float(np.linalg.norm(actual-reference*np.exp(1j*piston))/np.linalg.norm(reference))


def metrics(field):
    ex, ey = field['Ex'], field['Ey']
    intensity = abs(ex)**2+abs(ey)**2
    power = float(intensity.sum())
    xx, yy = np.meshgrid(field['x_m'], field['y_m'])
    cx = float(np.sum(intensity*xx)/power)
    cy = float(np.sum(intensity*yy)/power)
    return dict(power_W=power, centroid_m_xy=[cx, cy],
                waist_second_moment_m_xy=[float(2*np.sqrt(np.sum(intensity*(xx-cx)**2)/power)),
                                         float(2*np.sqrt(np.sum(intensity*(yy-cy)**2)/power))],
                Ex_power_W=float(np.sum(abs(ex)**2)), Ey_power_W=float(np.sum(abs(ey)**2)),
                max_imaginary_abs=float(max(abs(ex.imag).max(), abs(ey.imag).max())),
                max_phase_abs_rad=float(np.max(abs(np.angle(ex if np.sum(abs(ex)**2)>np.sum(abs(ey)**2) else ey)))))


def fixture_tests(folder):
    folder.mkdir()
    ex = (np.arange(32).reshape(4,8)+1)*(1+2j)
    ey = (np.arange(32).reshape(4,8)+3)*(2-1j)
    header = struct.pack('<9i',1,8,4,1,0,0,0,0,0)
    values = [0.1,0.2,0.,1.,1.,0.,1.,1.,0.0004,1.5,0.,0.]+[0.]*8
    def payload(a):
        return np.stack([a.real,a.imag],axis=-1).astype('<f8').tobytes()
    raw = header+struct.pack('<20d',*values)+payload(ex)+payload(ey)
    path=folder/'asymmetric_fixture.zbf'; path.write_bytes(raw)
    f = read_zbf(path)
    passed = np.array_equal(f['Ex'],ex) and np.array_equal(f['Ey'],ey) and abs(f['wavelength_vacuum_m']-6e-7)<1e-20
    bad = folder/'truncated_fixture.zbf'; bad.write_bytes(raw[:-8])
    try:
        read_zbf(bad)
        rejected=False
    except ValueError:
        rejected=True
    return dict(asymmetric_layout_pass=bool(passed), truncated_rejected=rejected,
                scope='Synthetic parser format test; vendor layout additionally checked against real asymmetric Gaussian and POP text')


def main(run, output):
    run=run.resolve(); output=output.resolve(); output.mkdir(parents=True,exist_ok=False)
    original=json.loads((run/'run_report.json').read_text(encoding='utf-8'))
    report=dict(run=str(run), time=datetime.datetime.now().astimezone().isoformat(),
                source_hashes={p.name:sha(p) for p in Path(__file__).parent.glob('*.py')},
                input_run_report_sha256=sha(run/'run_report.json'), python=sys.version,
                thresholds=dict(power_abs_W=1e-9, cross_pol_fraction=1e-12, waist_relative=2e-4,
                                text_peak_relative=2e-6, complex_relative_L2=2e-5), cases=[])
    report['fixtures']=fixture_tests(output/'fixtures')
    for case in original['cases']:
        row=dict(id=case['id'], files=[], checks={})
        end=None; start=None
        for item in case['files']:
            path=Path(item['local']); f=read_zbf(path); m=metrics(f)
            frow=dict(name=path.name, sha256=sha(path), hash_matches=sha(path)==item['sha256'],
                      shape=list(f['Ex'].shape), wavelength_vacuum_m=f['wavelength_vacuum_m'],
                      index=f['index'], spacing_m_xy=[f['dx_m'],f['dy_m']],
                      pilot={k:v for k,v in f.items() if k.startswith('pilot_')}, **m)
            frow['cross_pol_fraction'] = m['Ey_power_W']/m['power_W'] if case['polarization']=='x' else m['Ex_power_W']/m['power_W']
            npz_path=path.with_suffix('.npz')
            with np.load(npz_path,allow_pickle=False) as n:
                frow['npz_exact'] = all(np.array_equal(n[k],f[k]) for k in ('Ex','Ey','x_m','y_m'))
            row['files'].append(frow)
            if path.stem.endswith('_0001'): start=f
            elif not re.search(r'_\d{4}$',path.stem): end=f
        if start is None or end is None: raise ValueError('Missing paired start/end ZBF')
        active='Ex' if case['polarization']=='x' else 'Ey'
        xx,yy=np.meshgrid(end['x_m'],end['y_m'])
        wavelength=case['wavelength_nm']*1e-9; z=0.01
        wx0,wy0=0.0004,0.0005
        zrx=np.pi*wx0**2/wavelength; zry=np.pi*wy0**2/wavelength
        wx=wx0*np.sqrt(1+(z/zrx)**2); wy=wy0*np.sqrt(1+(z/zry)**2)
        rx=z*(1+(zrx/z)**2); ry=z*(1+(zry/z)**2)
        envelope=np.sqrt(2*end['dx_m']*end['dy_m']/(np.pi*wx*wy))*np.exp(-(xx/wx)**2-(yy/wy)**2)
        phase=2*np.pi/wavelength*(xx**2/(2*rx)+yy**2/(2*ry))
        a=end[active]
        row['analytic'] = dict(expected_waist_m_xy=[wx,wy],
            complex_error_exp_minus_iwt=complex_error(a,envelope*np.exp(1j*phase)),
            complex_error_exp_plus_iwt=complex_error(a,envelope*np.exp(-1j*phase)))
        sx,sy=np.meshgrid(np.fft.fftfreq(a.shape[1],end['dx_m']),np.fft.fftfreq(a.shape[0],end['dy_m']))
        # Fresnel propagation, carrier removed; check both time-sign conventions.
        spectrum=np.fft.fft2(start[active])
        row['propagation']={}
        for name,sign in (('exp_minus_iwt',-1),('exp_plus_iwt',1)):
            predicted=np.fft.ifft2(spectrum*np.exp(sign*1j*np.pi*wavelength*z*(sx**2+sy**2)))
            row['propagation'][name+'_relative_L2']=complex_error(a,predicted)
        text=(run/case['id']/'pop_report.txt').read_text(encoding='utf-16')
        lines=text.splitlines()
        numerical=[line for line in lines if len(line.split())==a.shape[1]]
        grid=np.array([[float(v) for v in line.split()] for line in numerical])
        if grid.shape!=a.shape: raise ValueError('POP text grid dimension mismatch')
        cell_power=abs(end['Ex'])**2+abs(end['Ey'])**2
        irradiance_W_mm2=cell_power/(end['dx_m']*end['dy_m']*1e6)
        row['text_grid_error_peak_relative']=float(np.max(abs(grid-irradiance_W_mm2))/irradiance_W_mm2.max())
        row['text_header']=lines[:16]
        m=metrics(end)
        row['waist_relative_errors']=list(abs(np.array(m['waist_second_moment_m_xy'])/np.array([wx,wy])-1))
        row['checks'].update(all_hashes=all(f['hash_matches'] for f in row['files']),
            all_npz_exact=all(f['npz_exact'] for f in row['files']),
            all_shapes=all(f['shape']==[512,512] for f in row['files']),
            wavelength_and_medium=all(abs(f['wavelength_vacuum_m']-wavelength)<1e-20 and f['index']==1. for f in row['files']),
            power_1W=all(abs(f['power_W']-1.)<=1e-9 for f in row['files']),
            polarization=all(f['cross_pol_fraction']<=1e-12 for f in row['files']),
            asymmetric_waists=max(row['waist_relative_errors'])<=2e-4,
            intensity_text=row['text_grid_error_peak_relative']<=2e-6)
        # Phase convention is diagnostic: both signs retained, no quadratic fit.
        row['phase_sign_control_pass']=min(row['analytic']['complex_error_exp_minus_iwt'],row['analytic']['complex_error_exp_plus_iwt'])<=2e-5
        row['propagation_control_pass']=min(row['propagation'].values())<=2e-5
        row['checks']['phase_sign_control']=row['phase_sign_control_pass']
        row['checks']['propagation_control']=row['propagation_control_pass']
        row['checks']={k:bool(v) for k,v in row['checks'].items()}
        report['cases'].append(row)
    report['six_expected_cases']=set(c['id'] for c in report['cases'])=={f'w{w}_{p}' for w in (200,400,600) for p in ('x','y')}
    report['interface_control_pass']=bool(original['exports_completed'] and report['six_expected_cases'] and all(report['fixtures'][k] for k in ('asymmetric_layout_pass','truncated_rejected')) and all(all(c['checks'].values()) for c in report['cases']))
    report['real_source_or_full_system_qualified']=False
    report['limitations']=['Only centered, near-waist, all-air 10mm free-space controls',
        'No absolute optical-path/piston registration or pilot-sphere restoration beyond the Rayleigh range',
        'No tilted/OAP/coated/window/extended-source/mode/quadrature/full-band/receiver tests',
        'No change to running/frozen CPU or GPU simulation kernels']
    (output/'verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('interface_control_pass','real_source_or_full_system_qualified')}))
    for c in report['cases']: print(c['id'],json.dumps(dict(checks=c['checks'],waists=c['waist_relative_errors'],analytic=c['analytic'],propagation=c['propagation'])))
    return 0 if report['interface_control_pass'] else 1


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--run',type=Path,required=True); p.add_argument('--output',type=Path,required=True)
    a=p.parse_args(); sys.exit(main(a.run,a.output))
