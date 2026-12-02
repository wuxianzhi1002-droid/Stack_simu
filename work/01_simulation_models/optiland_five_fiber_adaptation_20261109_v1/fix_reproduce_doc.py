from pathlib import Path
p=Path('work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/REPRODUCE_REVIEW_FIX.md')
s=p.read_text(encoding='utf8')
s=s.replace("& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/update_review_metadata_docs.py'", "& $py 'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/finalize_review_docs.py'")
s=s.replace("Both scripts only construct/index source coordinates and compare direction cosines; neither traces optical surfaces.", "The v2/v3 sidecar scripts only construct/index source coordinates and compare direction cosines; neither traces optical surfaces. The document and manifest finalizers only write metadata.")
p.write_text(s,encoding='utf8')
