"""Expose unchanged runtime dependencies alongside hash-verified frozen sources."""
from pathlib import Path
p=Path(__file__).with_name('compare.py')
s=p.read_text(encoding='utf-8')
needle="source_bridge.ANALYSIS = FROZEN_ANALYSIS\n"
add="sys.path.insert(0, str(ROOT / 'work/02_analysis_code/gpu_acc'))\nsys.path.insert(0, str(ROOT / 'work/02_analysis_code/open_optics_validation_20261002'))\nsys.path.insert(0, str(FROZEN_ANALYSIS / 'open_optics_validation_20261002'))\n"
s=s.replace(needle,add+needle)
p.write_text(s,encoding='utf-8')
