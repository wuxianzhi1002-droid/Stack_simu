from pathlib import Path
import runpy,json,hashlib,numpy as np
ROOT=Path(__file__).resolve().parents[5];TASK=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1';EX=TASK/'executor';B2=EX/'b2';RUN=B2/'run_b2_upstream_pilot_v5.py';OUT=B2/'checkpoints/source_audit_v1.json'
ns=runpy.run_path(str(RUN),run_name='b2_source_audit_import');r,ids=ns['sample_case'](591.8918898202788);w=ids['source_weight'];ctrl=ids['is_geometry_control'];sci=~ctrl;fib=ids['fiber_id'];M=ns['M'];
assert len(w)==23445 and int(ctrl.sum())==8085 and int(sci.sum())==15360
A=ns['unit'](np.array([ns['OFF'],0.,ns['OFF']**2/(4*ns['F'])])-np.array([0.,0.,ns['F']]));ex=ns['unit'](np.cross(np.array([0.,1.,0.]),A));ey=np.array([0.,1.,0.]);d=ids['source_direction'];recovered=np.column_stack([d@ex,d@ey])*M
rel=ids['source_position']-np.array([0.,0.,ns['F']]);core_world=np.column_stack([rel@ex,rel@ey])/M;expected=ids['source_core_input_xy_mm'].copy();expected[:,1]+=(fib-3)*ns['PARAM']['fiber_pitch_mm']
assert np.max(np.abs(recovered-ids['source_angle_input_sine_xy']))<2e-15 and np.max(np.abs(core_world-expected))<1e-12
rows=[]
for k in range(1,6):
 m=(fib==k);sm=m&sci;cm=m&ctrl;rows.append({'fiber':k,'source_count':int(sm.sum()),'control_count':int(cm.sum()),'science_weight':float(w[sm].sum()),'accepted_weight':float(w[sm&ids['accepted_branch']].sum()),'rejected_weight':float(w[sm&~ids['accepted_branch']].sum()),'control_weight':float(w[cm].sum()),'control_trace_intensity_min':float(np.min(np.asarray(r.i)[cm])),'input_core_boundary_radius_mm':float(np.max(np.linalg.norm(ids['source_core_input_xy_mm'][cm],axis=1)))})
result={'task_id':'TASK_OPTILAND_MAROONX_UNSLICED_20261116_01','stage':'B2 source-only audit','script_sha256':hashlib.sha256(RUN.read_bytes()).hexdigest(),'lambda_test_nm':591.8918898202788,'total_records':len(w),'science_records':int(sci.sum()),'control_records':int(ctrl.sum()),'control_grid_per_fiber':'33x49 full Cartesian product','max_input_angle_projection_error':float(np.max(np.abs(recovered-ids['source_angle_input_sine_xy']))),'max_input_core_world_reconstruction_error_mm':float(np.max(np.abs(core_world-expected))),'rejected_physical_rays_have_zero_trace_intensity':bool(np.all(np.asarray(r.i)[sci&~ids['accepted_branch']]==0)),'per_fiber':rows,'pass':True}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
