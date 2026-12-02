"""Correct the additional readback check's units; preserve first failed audit.

Absolute electron-count rounding is NOT a dimensionless ratio tolerance.
Retain <1e-9 for CPU/GPU normalized detector ratio, and additionally require
each raw detected count's relative error <1e-12. No optical/fit gate changes.
"""
from pathlib import Path
source=Path(__file__).with_name('readback_and_plot.py')
text=source.read_text(encoding='utf-8')
needle='    assert max(detector_errors.values())<1e-9'
replacement="""    detector_relative={k:float(np.max(abs(detect(f['raw_'+k])-f['detected_'+k])/np.maximum(abs(f['detected_'+k]),np.finfo(float).tiny))) for k in ('sample','reference')}
    detector_ratio_error=float(np.max(abs(instrument['exposure_ratio']*detect(f['raw_sample'])/detect(f['raw_reference'])-obs)))
    print('Detector absolute count rounding:',detector_errors,'relative:',detector_relative,'ratio:',detector_ratio_error,flush=True)
    assert max(detector_relative.values())<1e-12 and detector_ratio_error<1e-9"""
assert text.count(needle)==1;text=text.replace(needle,replacement)
text=text.replace("'ratio_closure_max_abs':ratio_error,", "'detector_count_relative_max_abs':detector_relative,'detector_CPU_GPU_ratio_max_abs':detector_ratio_error,'ratio_closure_max_abs':ratio_error,")
exec(compile(text,str(source)+' [unit-correct detector readback v2]','exec'),
     {'__name__':'__main__','__file__':__file__})
