#!/usr/bin/env python3
"""Read-only audit binding the frozen v57 ZMX, V53 surface table, and native material data."""
import hashlib, json, math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
MODEL=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'
TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/surface_table.json'
BINDING=BASE/'input_binding.json'
PRESCRIPTION=BASE/'prescription_table_v57.json'
REP41=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41/native_biconic_replay.json'
OUT=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_surface_material_binding_audit_v1/summary.json'
EXPECTED={'model':'ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb',
          'table':'66a10d25b4e2bfb9087c9f9c5e86a0f0724cd7a2dd57fb1413787c96cc8ed6e5'}
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 return h.hexdigest()
def max_abs(a,b):
 if a is None or b is None: return 0.0 if a is None and b is None else float('inf')
 if isinstance(a,(int,float)) and isinstance(b,(int,float)): return abs(float(a)-float(b))
 if isinstance(a,list) and isinstance(b,list): return max((max_abs(x,y) for x,y in zip(a,b)),default=0.0) if len(a)==len(b) else float('inf')
 return 0.0 if a==b else float('inf')
model_sha=sha(MODEL); table_sha=sha(TABLE)
binding=json.loads(BINDING.read_text(encoding='utf-8'))
pt=json.loads(PRESCRIPTION.read_text(encoding='utf-8'))
st=json.loads(TABLE.read_text(encoding='utf-8'))
rep=json.loads(REP41.read_text(encoding='utf-8'))
assert model_sha==EXPECTED['model'], f'Unexpected v57 ZMX SHA {model_sha}'
assert table_sha==EXPECTED['table'], f'Unexpected V53 surface table SHA {table_sha}'
assert pt['model_sha256'].lower()==model_sha and pt['surface_table_sha256'].lower()==table_sha
assert binding['model_files']['v57']['sha256'].lower()==model_sha
assert binding['v53_surface_table']['sha256'].lower()==table_sha
source={x['name']:x for x in st}
seq=binding['surface_sequence_v57']
assert seq==list(pt['surfaces']) and set(seq)==set(source)
rows=[]
for name in seq:
 s=source[name]; q=pt['surfaces'][name]
 dpos=max_abs(s['P'],q['position_global_mm'])
 drot=max_abs(s['R'],q['rotation_global_from_local'])
 drx=max_abs(s.get('XRadius',s.get('radius')),q['radius_x_mm'])
 dry=max_abs(s.get('YRadius',s.get('radius')),q['radius_y_mm'])
 dcx=max_abs(s.get('XConic',s.get('conic')),q['conic_x'])
 dcy=max_abs(s.get('YConic',s.get('conic')),q['conic_y'])
 mat_equal=s['material']==q['material_native_table']
 # Surface/table aperture dictionaries are encoded in the same native convention.
 aperture_equal=(s['aperture']==q['aperture'])
 rows.append({'name':name,'surface_index':q['index'],'position_max_abs_delta_mm':dpos,
              'rotation_max_abs_delta':drot,'radius_x_delta_mm':drx,'radius_y_delta_mm':dry,
              'conic_x_delta':dcx,'conic_y_delta':dcy,'material_matches':mat_equal,
              'aperture_matches':aperture_equal,'material_native_table':q['material_native_table']})
mat=rep['geometry']['material']
entries=[n for n in ('P1_entry','P2_entry','P3_entry')]
assert all(pt['surfaces'][n]['material_native_table']=='SUPRASIL_1_2A' for n in entries)
assert all(pt['surfaces'][n]['material_native_table'] in ('AIR','') for n in ('P1_exit','P2_exit','P3_exit'))
valid=mat['valid_wavelength_um']; band=[0.2,0.6]
assert valid[0] <= band[0] and valid[1] >= band[1]
assert mat['name']=='SUPRASIL_1_2A'
# The material coefficients used by the Python propagation code are imported from this REP41 record.
# Check the same ten-term Sellmeier coefficient vector against the native catalog block CD row.
cd_line=next(line for line in mat['native_catalog_block'].splitlines() if line.startswith('CD '))
cd=[float(x) for x in cd_line.split()[1:]]
coeff_delta=max_abs(mat['coefficients'],cd)
assert coeff_delta < 1e-9
catalog=Path(mat['catalog_path'])
catalog_audit={'path_as_recorded':mat['catalog_path'],'exists':catalog.exists(),'expected_sha256':mat['catalog_sha256']}
if catalog.exists():
 catalog_audit['actual_sha256']=sha(catalog)
 assert catalog_audit['actual_sha256']==mat['catalog_sha256'], 'Glass catalog SHA does not match native replay record'
result={'status':'PASS_L1_BINDING_AUDIT','scope':'v57 prescription identity and surface/material data binding only; not a fullband or physical-obscuration pass',
 'sha256':{'v57_zmx':model_sha,'v53_surface_table':table_sha,'v57_input_binding':sha(BINDING),'v57_prescription_table':sha(PRESCRIPTION),'v41_native_material_record':sha(REP41)},
 'surface_count':len(rows),'surface_sequence':seq,'max_position_delta_mm':max(r['position_max_abs_delta_mm'] for r in rows),
 'max_rotation_element_delta':max(r['rotation_max_abs_delta'] for r in rows),'all_material_labels_match':all(r['material_matches'] for r in rows),
 'all_aperture_records_match':all(r['aperture_matches'] for r in rows),'surface_comparison':rows,
 'material':{'name':mat['name'],'formula':mat['formula'],'coefficients':mat['coefficients'],'coefficients_vs_native_block_max_delta':coeff_delta,
             'valid_wavelength_um':valid,'taskband_um':band,'taskband_covered':True,'native_catalog_sha256':mat['catalog_sha256'],'catalog_file':catalog_audit,
             'entry_surfaces_using_glass':entries},
 'limitations':['The v57 prescription binds sequential surface poses, clear apertures, and material labels; it does not uniquely define prism solid thickness, mount/support bodies, or mechanical obstruction.',
                'Material coefficients are carried from the native V41 replay record and its glass-catalog hash; this audit proves matching metadata/coefficient range, not a new independent glass-dispersion fit.',
                'This is an input identity audit only; it does not establish fullband detector coverage, diffraction efficiency, fixed-extraction FWHM, or continuous-NA convergence.']}
assert result['max_position_delta_mm'] < 1e-6
assert result['max_rotation_element_delta'] < 1e-11
assert result['all_material_labels_match'] and result['all_aperture_records_match']
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps({'output':str(OUT),'status':result['status'],'surface_count':len(rows),
                  'max_position_delta_mm':result['max_position_delta_mm'],'max_rotation_element_delta':result['max_rotation_element_delta'],
                  'catalog_file_exists':catalog.exists(),'summary_sha256':sha(OUT)},indent=2))
