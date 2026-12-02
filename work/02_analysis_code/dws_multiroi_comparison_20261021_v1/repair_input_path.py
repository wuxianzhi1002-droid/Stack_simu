"""Point immutable instrument input to its original project location."""
from pathlib import Path
p=Path(__file__).with_name('compare.py')
s=p.read_text(encoding='utf-8')
needle='source_bridge.verify_sources()\n'
add="_original_cpu_web = backend.cpu_web\ndef _cpu_web_with_original_input():\n    module = _original_cpu_web()\n    module.INPUT = ROOT / 'work/04_results_and_datasets/height_identifiability_20260915_inputs/input.npz'\n    return module\nbackend.cpu_web = _cpu_web_with_original_input\n"
s=s.replace(needle,needle+add)
p.write_text(s,encoding='utf-8')
