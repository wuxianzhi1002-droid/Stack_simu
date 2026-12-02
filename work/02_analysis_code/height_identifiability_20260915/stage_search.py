"""One full-bounds nuisance-stage search, reusing completed global work if present.

After nonuniqueness has already been disproved constructively, this bounded
search checks distant spectral basins; it does not claim a maximum certificate.
"""
import argparse,json,time,os
from pathlib import Path
import numpy as np
from run import inputs,global_search,design_anchors,freeze_parameters,ACTIVE,SCALE,dump,sha,progress

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--stage',choices=['material_axis','geometry'],required=True);p.add_argument('--reuse-global',type=Path)
    p.add_argument('--threads',type=int,default=6);p.add_argument('--global-iterations',type=int,default=40)
    a=p.parse_args();a.device='cpu_numba';a.chunk=8
    from cpu_kernels import configure
    configure(a.threads);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);m=inputs(a)
    stage=a.stage;tag=stage+'_00';anchor=freeze_parameters(stage,design_anchors(4)[0]);anchor[12]=.8
    if stage=='geometry':anchor[18]=.003;anchor[20]=100
    y,J=m.jacobian(anchor,stage);Jw=J/m.sigma[:,None]*SCALE[ACTIVE[stage]]
    _,s,Vt=np.linalg.svd(Jw,full_matrices=False)
    dump(out/(tag+'_svd.json'),{'anchor':anchor,'singular_values':s,'right_singular_vectors':Vt,'scope':'local diagnostic only'})
    meta={'status':'running','stage':stage,'PID':os.getpid(),'source_sha256':sha(__file__),'core_hashes':{n:sha(Path(__file__).parent/n) for n in ['model.py','run.py','cpu_kernels.py']},'scope':'one anchor with all active parameter bounds; original strict global_search routine; no noise truth injected into candidate starts'}
    dump(out/'stage_manifest.json',meta);tick=time.perf_counter()
    try:
        if a.reuse_global:
            g=json.loads(a.reuse_global.read_text(encoding='utf-8'))
            if g['stage']!=stage or g['tag']!=tag:raise ValueError('Wrong reused search target')
            meta['reused_global_source']=str(a.reuse_global.resolve());meta['reused_global_sha256']=sha(a.reuse_global)
            found=g['fits'];dump(out/(tag+'_global.json'),g)
        else:
            found=global_search(m,y,stage,2026091600+100*list(ACTIVE).index(stage),out,tag,a.global_iterations)
        best=min(found,key=lambda r:r['q']);candidate=np.asarray(best['parameters'])
        qcheck=float(np.sum(((m.predict(candidate,stage)[0]-y)/m.sigma)**2))
        dump(out/(tag+'_coverage_seed.json'),{'parameters':candidate,'q':qcheck,'success':best['success'],'anchor':anchor,'scope':'global-fit branch seed; no claim of unique physical nuisance parameters'})
        meta.update(status='complete',best_q_rechecked=qcheck,conditional_coverage_seed_gate=qcheck<=.001)
    except Exception as e:
        meta.update(status='failed',error=str(e));raise
    finally:
        meta.update(runtime_s=time.perf_counter()-tick,backend=m.audit());dump(out/'stage_manifest.json',meta)
    progress(out,'stage_complete',stage=stage,best_q=qcheck)

if __name__=='__main__':main()
