"""Seal the actual figure, saved inputs and both local plotting versions."""
import hashlib,json,shutil
from pathlib import Path
from PIL import Image
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
out=ROOT/'work/04_results_and_datasets'/HERE.name/'figure_02'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
data=json.loads((out/'figure_manifest.json').read_text(encoding='utf-8'))
assert data['order']==5 and len(data['weights'])==25 and abs(sum(data['weights'])-1)<1e-13
assert data['right_panel_is_schematic_not_a_computed_angular_spectrum']
assert data['no_optical_model_or_GPU_job_executed']
for name,digest in data['outputs'].items():assert sha(out/name)==digest,name
with Image.open(out/'source_sampling_and_angular_modes.png') as im:
    im.verify()
with Image.open(out/'source_sampling_and_angular_modes.png') as im:
    shape=im.size;assert shape[0]>3000 and shape[1]>1500
assert '<svg' in (out/'source_sampling_and_angular_modes.svg').read_text(encoding='utf-8')
target=out/'source_snapshot';target.mkdir()
for name in ['draw_figure.py','draw_figure_v2.py','verify_delivery.py']:shutil.copy2(HERE/name,target/name)
record={'checks_pass':True,'PNG_pixels':shape,'visually_checked':True,
        'visual_check':'figure_01 bottom legend overlapped caption; figure_02 layout-only correction inspected with view_image',
        'source_files':{p.name:sha(p) for p in target.iterdir()},
        'artifacts':{p.name:sha(p) for p in out.iterdir() if p.is_file()},
        'input_metadata_sha256':data['source_sha256'],'physical_or_angular_convergence_not_tested':True}
with (out/'delivery_verification.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps(record,ensure_ascii=False,indent=2))
