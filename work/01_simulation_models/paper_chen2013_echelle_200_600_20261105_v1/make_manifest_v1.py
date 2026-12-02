from pathlib import Path
import hashlib,json,ast
ROOT=Path(__file__).resolve().parent
final_codes=['design_model_v3.py','validate_model_v3.py','final_checks_v1.py','material_check_v1.py','extract_paper_v1.py','inspect_material_pdf_v1.py','make_manifest_v1.py']
files=[ROOT/f for f in final_codes]+[ROOT/'REPRODUCE.md',ROOT/'material_caf2_2014.json',ROOT/'sources/Chen2013_1030001.pdf',ROOT/'sources/Corning_Code9575_CaF2_2014.pdf']+sorted((ROOT/'results_v3').glob('*'))
manifest={}
for f in files:
 if f.suffix=='.py':ast.parse(f.read_text(encoding='utf-8'))
 if f.is_file():manifest[f.relative_to(ROOT).as_posix()]=dict(bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
(ROOT/'manifest_v1.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('final_manifest_files',len(manifest))
