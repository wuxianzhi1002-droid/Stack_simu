from pathlib import Path
import csv,json,numpy as np
P=Path(__file__).resolve().parent;root=P.parents[3];old=root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';lines=list(csv.DictReader((old/'truth_lines_phys_v2step002g64.csv').open(encoding='utf-8-sig')));segs=sorted((max(200.,float(r['center_nm'])-.22),min(600.,float(r['center_nm'])+.22)) for r in lines);merged=[]
for a,b in segs:
 if merged and a<=merged[-1][1]:merged[-1][1]=max(b,merged[-1][1])
 else:merged.append([a,b])
windows=[{'id':i,'lo_nm':float(np.floor(a*1000)/1000),'hi_nm':float(np.ceil(b*1000)/1000)} for i,(a,b) in enumerate(merged)];(P/'fine_windows_v1.json').write_text(json.dumps(windows,indent=2));print('window count',len(windows))
