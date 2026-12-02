from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parent;state=json.loads((P/'stage4_state_v1.json').read_text());rows=[]
for m in state['affected_orders']:
 a=np.load(P/f'order_{m:03d}_g64_lines_v1.npz');b=np.load(P/f'order_{m:03d}_g128_lines_v1.npz');ids=np.union1d(a['pixel_id'],b['pixel_id']);va=np.zeros(len(ids));vb=np.zeros(len(ids));va[np.searchsorted(ids,a['pixel_id'])]=a['expected_electrons'];vb[np.searchsorted(ids,b['pixel_id'])]=b['expected_electrons'];rows.append({'order':m,'g64_e':float(va.sum()),'g128_e':float(vb.sum()),'relative_integrated_change':float((vb.sum()-va.sum())/va.sum()),'pixel_l1_relative':float(np.abs(vb-va).sum()/va.sum()),'pixel_linf_e':float(np.max(abs(vb-va)))})
(P/'line_gauss_convergence_v1.json').write_text(json.dumps({'order_comparison':rows,'method':'64 vs 128 Gauss-Legendre nodes, identical finite 7-sigma Gaussian and native-kernel PCHIP; nearest-pixel deposition','max_integrated_relative':max(abs(x['relative_integrated_change']) for x in rows),'max_pixel_l1_relative':max(x['pixel_l1_relative'] for x in rows)},indent=2));print(json.dumps(rows,indent=2))
