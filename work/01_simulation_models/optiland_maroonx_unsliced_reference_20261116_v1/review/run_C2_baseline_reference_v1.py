from pathlib import Path
import json,importlib.util
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2];sp=importlib.util.spec_from_file_location('a',T/'review/analyze_C2_native_reference_v1.py');A=importlib.util.module_from_spec(sp);sp.loader.exec_module(A)
rows=A.P.read(T/'executor/c1b_full17/results/C1b_case_index_v1.json')['cases'];row=next(r for r in rows if r['arm']=='red' and r['order']==41 and r['node_index_17']==0);cal=A.P.chief_calibration(rows,'red',41);out=A.analyze(ROOT/row['native_B3_raw'],'red',row['actual_lambda_nm'],32,48,cal);(T/'review/C2_baseline32_48_reference_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k not in ['fibers','same_lambda_gaps']}));assert out['passed']
