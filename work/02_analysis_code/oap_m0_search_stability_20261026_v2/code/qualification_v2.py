"""Off-truth strict response/population/Jacobian checks, only on the cloud host."""
import json
import numpy as np
from inverse_backend_v2 import UnknownFilm,FD,SCALE
def qualify(g,out):
    cpu=UnknownFilm(g.b.p,backend='numpy-diagnostic',chunk=1)
    points=np.array([[98.27,.0037,-.0021,26.,16.,47.,33.],
                     [102.61,-.018,.027,36.,5.,32.,48.],[96.83,0.,0.,23.,14.,45.,35.]])
    errors=[];closures=[]
    for u in points:
        a=g.b.host(g.predict(u[None])[0]);b=cpu.predict(u[None])[0]
        errors.append(float(np.max(abs(a-b))));closures.append(float(np.max(abs(b-cpu.scalar_prediction(u)))))
    cpu.b.set_observations(g.b.host(g.b.observed))
    ce=cpu.energies(points);ge=g.energies(points)
    cr,cj=cpu.evaluate_local(points[0]/SCALE);gr,gj=g.evaluate_local(points[0]/SCALE)
    relative=float(np.linalg.norm(cj-gj)/np.linalg.norm(cj))
    result={'passed':max(errors)<1e-9 and max(closures)<1e-9 and relative<1e-6 and
            np.array_equal(np.argsort(ce),np.argsort(ge)) and np.allclose(ce,ge,atol=1e-10,rtol=1e-8) and bool(np.isfinite(gj).all()),
            'CPU_GPU_max_abs':errors,'scalar_TMM_closure_max_abs':closures,'Jacobian_relative_L2':relative,
            'population_CPU':ce.tolist(),'population_GPU':ge.tolist(),'test_parameters':points.tolist(),
            'physical_steps':FD.tolist(),'detector_closure':g.b.detector_closure,
            'limits':'Callback implementation qualification only; not matched full-spatial model, uniqueness, or experimental precision'}
    (out/'qualification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    if not result['passed']:raise RuntimeError('Callback qualification failed: '+json.dumps(result))
    return result
