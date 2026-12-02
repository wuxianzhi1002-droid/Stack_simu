import json,sys,argparse
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v2';p=argparse.ArgumentParser();p.add_argument('--wavelength',type=int,required=True);w=p.parse_args().wavelength;a=json.loads((O/f'field_interface_{w}.json').read_text());rows=a['rows'];q=np.fft.fftfreq(1024,3.125e-6)*w*1e-9;observed=[]
for z in rows:
 f=np.load(O/z['output'])['field_bs'];f=np.roll(f[:,:,::-1],1,axis=-1).copy();f[0]*=-1;F=np.fft.fft2(f,axes=(-2,-1));P=np.sum(abs(F)**2,axis=0);observed.append([(P.sum(axis=0)*q).sum()/P.sum(),(P.sum(axis=1)*q).sum()/P.sum()])
observed=np.array(observed);reports=[]
for pol in (0,1):
 ids=[i for i,x in enumerate(rows) if x['polarization']==pol];center=next(i for i in ids if rows[i]['id']=='2_2');
 for i in ids:
  desired=np.array(rows[i]['direction_delta'])*np.array([-1,1]);actual=observed[i]-observed[center];reports.append(dict(id=rows[i]['id'],polarization=pol,expected=desired.tolist(),observed=actual.tolist(),error=float(np.linalg.norm(actual-desired))))
out={'wavelength_nm':w,'max_angular_centroid_error':max(v['error'] for v in reports),'median_angular_centroid_error':float(np.median([v['error'] for v in reports])),'mode_count':len(reports),'rows':reports,'note':'power angular centroid after physical stop and 30 mm; finite-window clipping can shift centroid; not an independent off-axis POP simulation'};(O/f'angle_right_handed_v3_{w}.json').write_text(json.dumps(out,indent=2));print('wave',w,'max q error',out['max_angular_centroid_error'],flush=True)
