from pathlib import Path
p=Path('work/01_simulation_models/optiland_three_routes_20261114_v1/review/audit_freeze_handoff_v1.py');s=p.read_text(encoding='utf8').replace("z['guard_statistical_weight']","z['zero_statistical_guard_weight']")
s=s.replace("assert not fail,fail","assert not fail,fail\n(O/'baseline_archive_hash_checkpoint_v2.json').write_text(json.dumps({'manifest_sha256':expected,'files_checked':len(m['files']),'hash_mismatches':fail}),encoding='utf8')")
p.with_name('audit_freeze_handoff_v2.py').write_text(s,encoding='utf8')
