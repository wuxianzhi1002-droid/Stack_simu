"""Package six validated air controls, explicit phase/units, hashes and environment.

This does NOT import fields into the cavity model. Absolute optical phase is
unregistered. SI scaling is the paraxial transverse control convention only.
"""
from pathlib import Path
import argparse, datetime, hashlib, importlib.metadata, json, platform, shutil, sys
import numpy as np
from zbf_reader import read_zbf
from verify_outputs_v2 import complex_error

Z0=376.730313668


def main(run, readback, output):
    run=run.resolve(); readback=readback.resolve(); output=output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    verification=json.loads((readback/'verification.json').read_text(encoding='utf-8'))
    original=json.loads((run/'run_report.json').read_text(encoding='utf-8'))
    if not verification['interface_control_pass']:
        raise ValueError('Original controls did not pass')
    code=Path(__file__).resolve().parent
    for filename, expected in original['source_hashes'].items():
        if hashlib.sha256((code/filename).read_bytes()).hexdigest()!=expected:
            raise ValueError('Executed source changed: '+filename)
    bundle=output/'source_snapshot'; bundle.mkdir()
    source_hashes={}
    for source in sorted(code.iterdir()):
        if source.suffix.lower() not in ('.py','.ps1','.json'):
            continue
        shutil.copy2(source,bundle/source.name)
        source_hashes[source.name]=hashlib.sha256(source.read_bytes()).hexdigest()
    environment=dict(python=sys.version, executable=sys.executable, platform=platform.platform(),
                     opticstudio_version=original['version'], api_license=original['license_status'],
                     packages={n:importlib.metadata.version(n) for n in ('numpy','pythonnet','clr_loader')})
    records=[]
    for case in original['cases']:
        primary=next(Path(f['local']) for f in case['files'] if Path(f['local']).stem=='codex_'+run.name+'_'+case['id'])
        start_path=primary.with_stem(primary.stem+'_0001')
        f=read_zbf(primary); f0=read_zbf(start_path)
        if f['index']!=1. or abs(f['pilot_zx_m'])>=f['pilot_rayleigh_x_m'] or abs(f['pilot_zy_m'])>=f['pilot_rayleigh_y_m']:
            raise ValueError('Only this air/near-waist control convention is allowed')
        # Native POP sign was established against two independent Gaussian/FFT
        # controls. Conjugate to the required exp(-i*omega*t) convention.
        factor=np.sqrt(2*Z0/(f['dx_m']*f['dy_m']))
        ex=np.conj(f['Ex'])*factor; ey=np.conj(f['Ey'])*factor
        power=float(np.sum(abs(ex)**2+abs(ey)**2)*f['dx_m']*f['dy_m']/(2*Z0))
        active='Ex' if case['polarization']=='x' else 'Ey'
        frequencies=np.meshgrid(np.fft.fftfreq(ex.shape[1],f['dx_m']),np.fft.fftfreq(ex.shape[0],f['dy_m']))
        h=np.exp(-1j*np.pi*f['wavelength_vacuum_m']*0.01*(frequencies[0]**2+frequencies[1]**2))
        reference=np.fft.ifft2(np.fft.fft2(np.conj(f0[active])*factor)*h)
        error=complex_error(ex if active=='Ex' else ey,reference)
        target=output/(case['id']+'_air_control.npz')
        np.savez_compressed(target,Ex_V_m=ex,Ey_V_m=ey,x_m=f['x_m'],y_m=f['y_m'],
                            wavelength_vacuum_m=f['wavelength_vacuum_m'],index=1.,
                            origin_global_m=np.array([0.,0.,0.01]),local_to_global=np.eye(3),
                            direction_global=np.array([0.,0.,1.]),power_W=power)
        metadata=dict(id=case['id'],status='CONTROL_ONLY_NOT_RF_INPUT',file=str(target),
            native_zbf=str(primary),native_sha256=hashlib.sha256(primary.read_bytes()).hexdigest(),
            npz_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
            time_convention='exp(-i omega t)',conversion='conjugate native samples; multiply sqrt(2 Z0 / cell_area_m2)',
            power_definition='sum (|Ex|^2+|Ey|^2) dx dy / (2 Z0), paraxial transverse air control',
            absolute_piston_registered=False,reference_plane='10mm after the independent Gaussian start, not RF z=0',
            source_identity='synthetic Gaussian control; configured 1W, not EQ-99X absolute source flux',
            converted_power_W=power,converted_propagation_L2_piston_removed=error,
            pass_control=bool(abs(power-1.)<=1e-9 and error<=2e-5))
        target.with_suffix('.json').write_text(json.dumps(metadata,indent=2,ensure_ascii=False),encoding='utf-8')
        records.append(metadata)
    manifest=dict(status='AIR_INTERFACE_CONTROL_PASS' if all(r['pass_control'] for r in records) else 'FAIL',
                  real_source_or_full_system_qualified=False, created=datetime.datetime.now().astimezone().isoformat(),
                  original_run=str(run),verification=str(readback/'verification.json'),environment=environment,
                  source_hashes=source_hashes,controls=records,
                  native_warning='FRU__delta_init(): Attempt to start when running! printed at application shutdown; preserved, not interpreted as a numerical failure',
                  excluded=['RF medium/frame interface','absolute optical path phase','far-from-waist pilot sphere restoration',
                            'real EQ-99X statistics/flux','OAP optics/coatings/windows','full spectral or mode convergence','existing cavity/GPU integration'])
    (output/'delivery_manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(dict(status=manifest['status'],controls=len(records),
                         max_power_error_W=max(abs(r['converted_power_W']-1) for r in records),
                         max_propagation_error=max(r['converted_propagation_L2_piston_removed'] for r in records))))
    return 0 if manifest['status']=='AIR_INTERFACE_CONTROL_PASS' else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--readback',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();sys.exit(main(a.run,a.readback,a.output))
