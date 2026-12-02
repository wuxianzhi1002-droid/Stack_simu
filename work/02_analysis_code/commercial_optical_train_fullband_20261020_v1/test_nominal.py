"""Persisted analytic RF-registration and non-mutating material-variant controls."""
from pathlib import Path
from types import SimpleNamespace
import argparse,json,struct,sys
import numpy as np
from nominal_train import ANALYSIS,sha
from nominal_train_v2 import index
from rf_map import register
from c79_cavity import cavity_class
sys.path.insert(0,str(ANALYSIS/'external_beam_spectrum_bridge_20261020_v1'))
from local_runtime_v2 import runtime

def main(out):
    out=out.resolve();out.mkdir(parents=True,exist_ok=False);N=64;w=400.;n=float(index(w));dx=3.125e-6
    # A known plane wave in its own perpendicular native beam frame.
    raw=np.zeros((2,N,N),complex);raw[0]=np.sqrt(n*dx*dx/(2*376.730313668))
    head=struct.pack('<9i',1,N,N,1,0,0,0,0,0)
    values=[dx*1e3,dx*1e3,0.,10000.,8.,0.,10000.,8.,w*1e-6/n,n,1.,1.]+[0.]*8
    beam=out/'known_plane_wave.zbf'
    with beam.open('xb') as stream:stream.write(head);stream.write(struct.pack('<20d',*values));stream.write(np.stack((raw.real,raw.imag),axis=-1).astype('<f8').tobytes())
    a=.03;d=[np.sin(a),0.,np.cos(a)];center=[.013,-.017,0.]
    row={'wavelength_nm':w,'chief':[0.]*7+d,'downstream':{'final':{'path':str(beam)},'beam_center_local_mm':center}}
    c=SimpleNamespace(n=N,w=w,nr=n,dx=dx);field,meta=register(row,c)
    x=(np.arange(N)-N//2)*dx;X,Y=np.meshgrid(x,x)
    expected=np.cos(a)*np.exp(1j*2*np.pi/(w*1e-9)*n*np.sin(a)*(X-center[0]*1e-3))
    error=float(np.max(abs(field[0]-expected)))
    web,*_=runtime();formal=web.Cavity;unchanged=formal.__init__.__globals__['indices']
    C=cavity_class(formal);new=C(w,n=64,side_m=.2e-3);old=formal(w,n=64,side_m=.2e-3)
    delta=float(abs(new.nr-old.nr))
    report={'analytic_tilted_plane_field_max_abs':error,'analytic_tilted_plane_pass':error<1e-9,
            'original_indices_object_unchanged':formal.__init__.__globals__['indices'] is unchanged,
            'explicit_C79_medium_index':float(new.nr),'legacy_medium_index':float(old.nr),'index_difference':delta,
            'new_material_is_not_legacy_identity':delta>0.,'native_POP_axes_qualified':False,
            'source_hashes':{p.name:sha(p) for p in Path(__file__).parent.glob('*.py')}}
    report['pass']=bool(report['analytic_tilted_plane_pass'] and report['original_indices_object_unchanged'] and delta>0.)
    np.savez_compressed(out/'plane_registration.npz',actual=field,expected=expected,x_m=x,y_m=x)
    (out/'tests.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report),flush=True)
    return 0 if report['pass'] else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);sys.exit(main(p.parse_args().output))
