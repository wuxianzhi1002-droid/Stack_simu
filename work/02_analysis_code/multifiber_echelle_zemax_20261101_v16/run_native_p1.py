"""v16 accepts the frozen builder's positional surface type, preserving v15 failure."""
from pathlib import Path
import importlib.util
C=Path(__file__).resolve().parent;ROOT=C.parents[2]
P=C.with_name('multifiber_echelle_zemax_20261101_v15')/'run_native_p1.py'
sp=importlib.util.spec_from_file_location('v15_frozen',P);v15=importlib.util.module_from_spec(sp);sp.loader.exec_module(v15)
base=v15.base;base.CODE=C;base.OUT=ROOT/'work/04_results_and_datasets'/C.name;base.MODELS=ROOT/'work/01_simulation_models'/C.name
realbuild=v15.oldbuild
def positional_adapter(Z,s,c,seed):
    layout_surface=base.Builder.surface
    def surface(self,name,P,R,*args,**kw):
        if args:
            if len(args)!=1:raise TypeError('unexpected additional native surface arguments')
            kw['typ']=args[0]
        return layout_surface(self,name,P,R,**kw)
    base.Builder.surface=surface
    try:return realbuild(Z,s,c,seed)
    finally:base.Builder.surface=layout_surface
v15.oldbuild=positional_adapter
if __name__=='__main__':raise SystemExit(base.main())
