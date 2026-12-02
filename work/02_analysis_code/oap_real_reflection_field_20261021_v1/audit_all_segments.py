"""Native all-successive-surface real-path/OPL audit of the fixed OAP model.

Standalone owned API process; never touches another OpticStudio session.
All wavelengths use the same fixed 400nm mechanical alignment. No POP or fit.
"""
import argparse, datetime, traceback
import numpy as np
from common import HERE, OUT, SOURCE, save, sha
from model_v3 import connect, build, geometry, trace

def main(name):
    output=OUT/name; output.mkdir(exist_ok=False); app=None
    result={'time':datetime.datetime.now().astimezone().isoformat(),
            'source_sha256':sha(SOURCE), 'code_sha256':{p.name:sha(p) for p in HERE.glob('*.py')},
            'waves_nm':[200,400,600], 'cases':[], 'passed':False}
    try:
        Z,c,app=connect(); assert app.IsValidLicenseForAPI; s=app.PrimarySystem
        for wave in result['waves_nm']:
            build(Z,s,wave,'x'); geo,_=geometry(Z,s)
            points=[(0.,0.)]+[(r*np.cos(t),r*np.sin(t)) for r in (.4,.8,.95) for t in np.arange(16)*2*np.pi/16]
            rays={i:trace(Z,s,i,points) for i in range(1,16)}
            np.savez_compressed(output/f'w{wave}_native_rays.npz',**{f's{i}_{k}':v for i,a in rays.items() for k,v in a.items()})
            rows=[]
            for i in range(1,15):
                a,b=rays[i],rays[i+1]; displacement=b['position']-a['position']; direction=a['physical_direction']
                along=np.sum(displacement*direction,axis=1)
                transverse=np.linalg.norm(displacement-along[:,None]*direction,axis=1)
                opl=b['raw'][:,13]-a['raw'][:,13]
                coincident=bool(np.max(np.linalg.norm(displacement,axis=1))<1e-8)
                passed=bool(along.min()>=-1e-8 and transverse.max()<1e-7 and opl.min()>=-1e-8)
                rows.append({'from':i,'to':i+1,'material_after_from':str(s.LDE.GetSurfaceAt(i).Material),
                             'distance_min_mm':float(along.min()),'distance_max_mm':float(along.max()),
                             'chief_distance_mm':float(along[0]),'transverse_error_max_mm':float(transverse.max()),
                             'OPL_delta_min_mm':float(opl.min()),'OPL_delta_max_mm':float(opl.max()),
                             'coincident_reference_planes':coincident,'passed':passed})
            result['cases'].append({'wavelength_nm':wave,'geometry':geo,'successive_segments':rows,
                                     'passed':geo['passed'] and all(r['passed'] for r in rows)})
        result['passed']=all(c['passed'] for c in result['cases'])
    except Exception:
        result['error']=traceback.format_exc()
    finally:
        if app is not None: app.CloseApplication()
        result['source_unchanged']=sha(SOURCE)==result['source_sha256']; save(output/'all_segments.json',result)
    print({'passed':result['passed'],'report':str(output/'all_segments.json')},flush=True)
    return 0 if result['passed'] else 1

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--name',required=True); raise SystemExit(main(p.parse_args().name))
