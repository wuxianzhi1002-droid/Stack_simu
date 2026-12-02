"""Local bounded three-wave actual-field test, not full-band production."""
from pathlib import Path
import argparse,json,sys,time,traceback
import numpy as np
from nominal_train import ANALYSIS,sha
sys.path.insert(0,str(ANALYSIS/'external_beam_spectrum_bridge_20261020_v1'))
from local_runtime_v2 import runtime
from c79_cavity import cavity_class
from rf_map import register,controls

def main(series,out,grid):
    out=out.resolve();out.mkdir(parents=True,exist_ok=False)
    report={'cases':[],'input':str(series),'input_sha256':sha(series),'fullband_qualified':False,'source_ensemble_qualified':False,'map_controls':controls()}
    try:
        web,receiver,FixedReceiver,power,RFIncidentPort,attach,transform,frozen=runtime();report['frozen']=frozen
        C=cavity_class(web.Cavity)
        data=json.loads(series.read_text(encoding='utf-8'))
        if not data['exports_pass']:raise ValueError('POP export power/medium gate failed')
        for row in data['cases']:
            t=time.perf_counter();w=row['wavelength_nm'];carrier=row['medium_index']*np.asarray(row['chief'][7:9])
            theta=np.rad2deg(np.arcsin(carrier))
            c=C(w,n=grid,side_m=1.6e-3,beta_deg=(.0008,.0006),theta_deg=theta)
            print(f'CPU_SMOKE {w}nm {row["polarization"]} N{grid}',flush=True)
            e,m=register(row,c);c.incident=e
            fixed=FixedReceiver((float(np.sin(np.deg2rad(.1))),0.),.0125)
            options=dict(pupil_radial=128,pupil_azimuthal=512,roi_radial=24,roi_azimuthal=96,
                         roi_diameter_m=200e-6,roi_centers_m=[(0.,0.),(-250e-6,0.),(250e-6,0.),(0.,-250e-6),(0.,250e-6)],focus_depth_m=0.)
            response=receiver(np,transform,web.continuous_gram_many.__globals__['disk'],c,c.paths(returns=12),fixed,**options)
            v=np.exp(1j*np.arange(13)*c.phi);sample=power(np,response,v);ref=response.reference_flux
            label=f'{w:g}nm_{row["polarization"]}'
            np.savez_compressed(out/(label+'.npz'),rf_field=e,x_m=c.x[0],y_m=c.y[:,0],raw_gram=response.path_gram,
                                sample=sample,reference=ref,ratio=sample/ref,phi=c.phi,carrier=carrier)
            rec={'wave_nm':w,'pol':row['polarization'],'ratio':(sample/ref).tolist(),'sample':sample.tolist(),'reference':ref.tolist(),
                 'mapping':m,'seconds':time.perf_counter()-t}
            report['cases'].append(rec);print(json.dumps(rec),flush=True)
            (out/'smoke_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        report['finite_positive_pass']=all(np.all(np.isfinite(r['ratio'])) and min(r['sample'])>=0 and min(r['reference'])>0 for r in report['cases'])
    except Exception:report['error']=traceback.format_exc();print(report['error'],flush=True)
    (out/'smoke_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return 0 if report.get('finite_positive_pass') else 1

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--series',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--grid',type=int,default=512)
    a=p.parse_args();sys.exit(main(a.series,a.output,a.grid))
