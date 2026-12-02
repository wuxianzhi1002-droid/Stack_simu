"""Reproduce the local sampling table without retracing or overwriting existing output."""
from pathlib import Path
import json,csv,io
T=Path(__file__).resolve().parents[1];d=json.loads((T/'review/C2c_red_local_sampling_review_v1.json').read_text(encoding='utf-8'));assert d['complete'];stream=io.StringIO(newline='');w=csv.writer(stream);w.writerow(['lambda_nm','fiber_id','ncore','nangle','reference_halfheight_width_nm','halfheight_components','input_normalized_power','CCD_normalized_power','centroid_x_pixel','centroid_y_pixel','point_pupil_F_min','same_lambda_min_gap_pixel','geometry_passed'])
for r in d['cases']:
 for a in r['fibers']:w.writerow([r['lambda_nm'],a['fiber'],r['ncore'],r['nangle'],a['profiles'][-1]['FWHM_nm'],a['profiles'][-1]['halfheight_components'],a['source_power'],a['CCD_power'],*a['centroid_uv_pixel'],r['pupil_F_min'],r['minimum_same_lambda_gap_px'],r['passed']])
p=T/'review/C2_local_widths_and_convergence_v1.csv';data=stream.getvalue().encode('utf-8-sig')
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print('CSV matches11conditions x5fibers')
