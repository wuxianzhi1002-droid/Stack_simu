from pathlib import Path
import json,csv
ROOT=Path(__file__).resolve().parents[5]
TASK=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1'
B2=TASK/'executor/b2'
ind=json.loads((TASK/'review/B2_all33_native_body_pupil_audit_v1.json').read_text(encoding='utf-8'))
cat=json.loads((TASK/'review/B2_case_catalog_audit_v1.json').read_text(encoding='utf-8'))
param=json.loads((B2/'stageB_b2_parameters_v1.json').read_text(encoding='utf-8'))
case_list=json.loads((B2/'case_list_v1.json').read_text(encoding='utf-8'))['cases']
records={x['file'].split('\\')[-1]:x for x in ind['cases']}
requirements={}
# Aperture demands on the fixed native aperture centers and axes.
for key,label in [('primary','primary_OAP_forward'),('primary_return','primary_OAP_return'),('relay','relay_OAP')]:
    row=max(((v['footprints'][key]['max_radius_about_aperture_center_mm'],fn) for fn,v in records.items()),key=lambda x:x[0])
    requirements[label]={'sampled_required_radius_mm':row[0],'witness_file':row[1],'fixed_clear_radius_mm':param['parent_oap_radius_mm'] if key!='relay' else param['relay_oap_radius_mm'],'margin_mm':(param['parent_oap_radius_mm'] if key!='relay' else param['relay_oap_radius_mm'])-row[0]}
for key,label,half_u,half_v in [('echelle','echelle',param['echelle_half_groove_mm'],param['echelle_half_cross_mm']),('fold','fold',param['fold_half_u_mm'],param['fold_half_v_mm'])]:
    ru=max(((max(abs(v['footprints'][key]['min_uv_mm'][0]),abs(v['footprints'][key]['max_uv_mm'][0])),fn) for fn,v in records.items()),key=lambda x:x[0])
    rv=max(((max(abs(v['footprints'][key]['min_uv_mm'][1]),abs(v['footprints'][key]['max_uv_mm'][1])),fn) for fn,v in records.items()),key=lambda x:x[0])
    requirements[label]={'sampled_required_half_u_mm':ru[0],'witness_u_file':ru[1],'fixed_half_u_mm':half_u,'margin_u_mm':half_u-ru[0],'sampled_required_half_v_mm':rv[0],'witness_v_file':rv[1],'fixed_half_v_mm':half_v,'margin_v_mm':half_v-rv[0]}
rows=[]
for fn,v in records.items():
    case=next(c for c in case_list if fn.startswith('B2_'+c['case_id']+'_'))
    for surface,key in [('primary_OAP_forward','primary'),('echelle','echelle'),('primary_OAP_return','primary_return'),('fold','fold'),('relay_OAP','relay')]:
        fp=v['footprints'][key]
        rows.append({'case_id':case['case_id'],'lambda_nm':case['wavelength_nm'],'m':case['order'],'surface':surface,'sampled_min_u_mm':fp['min_uv_mm'][0],'sampled_max_u_mm':fp['max_uv_mm'][0],'sampled_min_v_mm':fp['min_uv_mm'][1],'sampled_max_v_mm':fp['max_uv_mm'][1],'sampled_radius_about_fixed_aperture_center_mm':fp['max_radius_about_aperture_center_mm']})
out=B2/'results_footprints_and_fixed_margins_v3.csv'
with out.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
summary={'task_id':'TASK_OPTILAND_MAROONX_UNSLICED_20261116_01','stage':'B2_ONLY','case_count':len(case_list),'K_mm_nm':case_list[0].get('K_mm_nm',24563.513427541573),'source_and_geometry_controls_per_case':{'science_records':15360,'geometry_control_records':8085,'records_total':23445,'control_grid_per_fiber':'33 core points x 49 accepted-angle points','per_fiber_science_weights':{'full_source':1.0,'accepted':0.4,'rejected':0.6},'control_physical_weight':0.0},'case_catalog_all_33_reviewed':bool(len(cat['cases'])==33 and all(x['passed'] for x in cat['cases'])),'native_and_body_independent_review':{'file':'review/B2_all33_native_body_pupil_audit_v1.json','native_subset_pass':ind['native_subset_pass'],'all_declared_body_paths_clear':ind['all_declared_body_paths_clear']},'current_fixed_clear_apertures':{'primary_OAP_radius_mm':param['parent_oap_radius_mm'],'echelle_half_uv_mm':[param['echelle_half_groove_mm'],param['echelle_half_cross_mm']],'fold_half_uv_mm':[param['fold_half_u_mm'],param['fold_half_v_mm']],'opaque_backing_thickness_mm':param['opaque_backing_thickness_mm'],'relay_OAP_radius_mm':param['relay_oap_radius_mm']},'sampled_support_requirements_and_margins':requirements,'joint_observation_plane':ind['joint_pupil_plane'],'scope':'Finite discrete B2 pilot only. Sampled support is not a continuous aperture minimum. Joint plane is a one-plane pilot centroid criterion, not converged full-band true-white-pupil proof. No grism, camera, CCD, F2, PSF, resolution or physical efficiency qualification.'}
(B2/'summary_B2_pilot_v4.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'case_count':len(case_list),'catalog_pass':summary['case_catalog_all_33_reviewed'],'body_pass':ind['all_declared_body_paths_clear'],'requirements':requirements},ensure_ascii=False))
