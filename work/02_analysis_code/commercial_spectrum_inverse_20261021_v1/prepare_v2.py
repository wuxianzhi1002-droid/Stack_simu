"""UTF-8 recovery; preserve failed prepare.py and its two exact input files."""
import ast
import numpy as np
from common import HERE,ROOT,OUT,sha,save

old=ROOT/'work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5'
source=old/'fullband_20261020_2158_utf8_collection/output/fullband_job_fullband_20261020_2158_utf8/fullband_GH5.npz'
with np.load(source) as s, np.load(OUT/'data/observations.npz') as o, np.load(OUT/'data/reference_calibration.npz') as r:
    assert np.array_equal(o['wavelength_nm'],s['wavelength_nm'])
    assert np.array_equal(o['spectra'],s['roi_spectra'])
    assert np.array_equal(r['reference_raw'],s['raw_reference'])
text=(HERE/'prepare.py').read_text(encoding='utf-8')
text=text.replace('    OUT.mkdir(exist_ok=False)','    assert OUT.is_dir()')
first=text.index("    data=OUT/'data';data.mkdir()")
last=text.index("    snapshot=",first)
text=text[:first]+"    data=OUT/'data'\n"+text[last:]
text=text.replace('.read_text())',".read_text(encoding='utf-8'))")
text=text.replace("'cloud_runtime.py':ROOT", "'array_namespace.py':ROOT/'work/02_analysis_code/multi_roi_gpu_20261010/source_bridge.py',\n             'cloud_runtime.py':ROOT")
text=text.replace("node.module='inverse_backend'","node.module='inverse_backend_v2'")
text=text.replace("    with (HERE/'run_inverse.py').open", "    assert 'global_started = time.perf_counter()' in text and 'local_started = time.perf_counter()' in text\n    with (HERE/'run_inverse.py').open")
text=text.replace("'input_and_algorithm_audit.json'","'input_and_algorithm_audit_v2.json'")
exec(compile(text,str(HERE/'prepare.py')+' [UTF-8 recovery v2]','exec'),{'__name__':'__main__'})
backend=(HERE/'inverse_backend.py').read_text(encoding='utf-8')
backend=backend.replace("        material_ns={'np':xp}","        adapter_ns={}\n        definitions('array_namespace.py',{'ArrayNamespace'},adapter_ns)\n        material_ns={'np':adapter_ns['ArrayNamespace'](xp)}")
with (HERE/'inverse_backend_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(backend)
qualification=(HERE/'qualification.py').read_text(encoding='utf-8').replace('from inverse_backend import','from inverse_backend_v2 import')
with (HERE/'qualification_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(qualification)
runner=(HERE/'run_inverse.py').read_text(encoding='utf-8').replace('from qualification import','from qualification_v2 import')
with (HERE/'run_inverse_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(runner)
for name in ('inverse_backend_v2.py','qualification_v2.py','run_inverse_v2.py'):
    ast.parse((HERE/name).read_text(encoding='utf-8'))
print('Recovery completed; no local optical model executed')
