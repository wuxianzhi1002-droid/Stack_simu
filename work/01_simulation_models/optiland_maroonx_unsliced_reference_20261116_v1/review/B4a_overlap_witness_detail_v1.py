from pathlib import Path
import numpy as np,json,importlib.util
from scipy.spatial import ConvexHull,cKDTree
T=Path(__file__).resolve().parents[1];s=importlib.util.spec_from_file_location('k',T/'review/angular_reference_kernel_v2.py');K=importlib.util.module_from_spec(s);s.loader.exec_module(K);G=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));cat=json.loads((T/'review/B3b_final_case_q_catalog_v1.json').read_text(encoding='utf-8'))['rows'];rows=[]
for r in cat:
 if r['arm']!='red' or r['q']!=-1:continue
 with np.load(T/r['raw']) as d:
  if int(d['echelle_order'][0])!=41:continue
  a=next(x for x in G['arms'] if x['name']=='red');dr=d['directions'][:,-1];xy=G['f_mm']*(dr@np.column_stack([a['x_axis_global'],a['y_axis_global']]))/(dr@a['nominal_axis_global'])[:,None];alive=d['valid'][:,-1].astype(bool);P=xy[alive&(d['fiber_id']==4)];Q=xy[alive&(d['fiber_id']==5)];h=P[ConvexHull(P).vertices];h2=Q[ConvexHull(Q).vertices];gap=K.hull_gap(h,h2);near=cKDTree(P).query(Q,k=1)[0].min();rows.append(dict(case_id=r['case_id'],lambda_nm=float(d['source_lambda_nm'][0]),finite_same_lambda_hull_gap_px=gap/.015,nearest_discrete_ray_separation_px=float(near/.015)))
out=dict(task_id=G['task_id'],red_m41_fibers4_5=rows,scope='Same-lambda finite spot hull and sampled point distance only. Positive distance here does not exclude different-lambda trace overlap; zero hull gap alone cannot prove continuous-image overlap.')
(T/'review/B4a_overlap_witness_detail_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
