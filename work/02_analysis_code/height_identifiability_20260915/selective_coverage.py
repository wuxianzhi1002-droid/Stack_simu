"""Run independently saved, branch-conditional coverage for one completed stage.

This makes detector-noise coverage resumable without repeating global searches.
The unchanged run.coverage routine and 150-evaluation local budgets are used.
"""
import argparse,json,time
from pathlib import Path
import run

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--search',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--stage',choices=list(run.ACTIVE),required=True)
    p.add_argument('--count',type=int,default=20);p.add_argument('--threads',type=int,default=2)
    a=p.parse_args();a.device='cpu_numba';a.chunk=8;a.coverage=a.count
    from cpu_kernels import configure
    configure(a.threads);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    seedpath=a.search/(a.stage+'_00_coverage_seed.json')
    run.dump(out/seedpath.name,json.loads(seedpath.read_text(encoding='utf-8')))
    run.ACTIVE={a.stage:run.ACTIVE[a.stage]}
    m=run.inputs(a);started=time.perf_counter();meta={'status':'running','stage':a.stage,'count':a.count,'seed_source':str(seedpath.resolve()),'seed_sha256':run.sha(seedpath),'source_sha256':run.sha(__file__),'scope':'conditional local branch, not a blind global inversion per noise draw'}
    run.dump(out/'coverage_manifest.json',meta)
    try:
        run.coverage(a,m,out);meta['status']='complete'
    except Exception as e:
        meta.update(status='failed',error=str(e));raise
    finally:
        meta.update(runtime_s=time.perf_counter()-started,backend=m.audit());run.dump(out/'coverage_manifest.json',meta)

if __name__=='__main__':main()
