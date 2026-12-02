from pathlib import Path
import json,numpy as np
OUT=Path(__file__).resolve().parent;E=OUT.parent/'executor';m=json.loads((E/'results_refinement_v2.json').read_text());rows=[]
for case in m['levels']['32x4096']['runs']:
 with np.load(E/'raw'/case['raw_file']) as z:
  w=z['weight_by_surface'];f=z['fiber_id'];inside=z['ccd_inside']
  for fi in range(1,6):
   sel=f==fi
   if w[sel,-1].sum()!=0:continue
   cam=w[sel,4];rows.append({'condition':case['condition'],'fiber':fi,'camera_power_fraction':float(cam.sum()),'camera_weight_projected_inside_finite_CCD':float((cam*inside[sel]).sum()),'camera_weight_return_prism':float((cam*z['return_prism_intersection'][sel]).sum()),'camera_weight_return_entrance_OAP':float((cam*z['entrance_OAP_return_intersection'][sel]).sum()),'camera_weight_early_CCD':float((cam*z['early_CCD_intersection'][sel]).sum()),'conclusion':'CCD active area excludes all sampled camera-transmitted power' if (cam*inside[sel]).sum()==0 else 'Some camera power projects inside CCD; structural segment masks remove it; inspect masks','CCD_UV_all_camera_alive_minmax_mm':[z['ccd_uv_mm'][sel][cam>0].min(0).tolist(),z['ccd_uv_mm'][sel][cam>0].max(0).tolist()]})
res={'rows':rows,'scope':'Fine 32core x4096mirror cached native geometry; no new native tracing or PSF.'};(OUT/'zero_CCD_diagnosis_v2.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps(rows,indent=2))
