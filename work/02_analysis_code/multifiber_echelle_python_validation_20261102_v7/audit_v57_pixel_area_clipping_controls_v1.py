from __future__ import annotations
import importlib.util,json,hashlib
from pathlib import Path
root=Path.cwd(); rel='work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/extract_v57_node_fixed_strip_profile_v1.py'; p=root/rel
spec=importlib.util.spec_from_file_location('extractor',p);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
box=[(-4.5,-4.5),(4.5,-4.5),(4.5,4.5),(-4.5,4.5)]
full=mod.area(box)
half=mod.area(mod.clip(mod.clip(box,0.,1.,-2.25,True),0.,1.,2.25,False))
# Partition by a 45-degree dispersion coordinate. The two half-planes must sum to the full square.
s=2**-0.5; left=mod.area(mod.clip(box,s,s,0.,False));right=mod.area(mod.clip(box,s,s,0.,True));split=left+right
res={'schema':'v57-pixel-area-clipping-controls-v1','extractor':rel,'extractor_sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'expected_um2':{'full_pixel':81.0,'half_width_4p5_strip':40.5,'rotated_two_bin_sum':81.0},'actual_um2':{'full_pixel':full,'half_width_4p5_strip':half,'rotated_two_bin_sum':split},'absolute_errors_um2':{'full_pixel':abs(full-81.),'half_width_4p5_strip':abs(half-40.5),'rotated_two_bin_sum':abs(split-81.)},'status':'PASS' if max(abs(full-81.),abs(half-40.5),abs(split-81.))<1e-10 else 'FAIL'}
out=root/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_w90_pilot_v2/pixel_area_clip_control.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print(json.dumps(res,separators=(',',':')))