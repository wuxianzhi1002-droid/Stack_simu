"""Use the read-only, hash-verified historical CPU source snapshot."""
from pathlib import Path
p=Path(__file__).with_name('compare.py')
s=p.read_text(encoding='utf-8')
s=s.replace("from backend import SpatialBackend\n", "import source_bridge\nimport backend\nfrom backend import SpatialBackend\nFROZEN_ANALYSIS = ROOT / 'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v4_scxm685/frozen_dependencies_01/frozen_snapshot/work/02_analysis_code'\nsource_bridge.ANALYSIS = FROZEN_ANALYSIS\nbackend.ANALYSIS = FROZEN_ANALYSIS\nsource_bridge.verify_sources()\n")
s=s.replace("if args.output.exists(): raise SystemExit('Preserve prior result: choose a fresh output directory')", "if args.output.exists() and any(args.output.iterdir()): raise SystemExit('Preserve prior result: choose a fresh output directory')")
p.write_text(s,encoding='utf-8')
