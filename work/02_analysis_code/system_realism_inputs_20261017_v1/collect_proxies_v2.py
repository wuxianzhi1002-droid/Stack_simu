"""Authorised design proxies: PMMA (not unidentified PSS), ta-C and SiO2.

All raw datasets retained. No claim these equal the user's original stack.
"""
from pathlib import Path
import csv,hashlib,io,json,math,re,urllib.request,urllib.parse
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_inputs_20261017_v1'
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'STACK-simu-input-audit'}),timeout=30) as response:return response.read()
manifest=OUT/'proxy_materials_manifest.json'
if manifest.exists():raise RuntimeError('Preserve previous proxy collection')
repo='qmat-group/IMMAD_refractive-index'
commit=json.loads(get('https://api.github.com/repos/'+repo+'/commits/main'))['sha']
url='https://raw.githubusercontent.com/'+repo+'/'+commit+'/PMMA.txt'
raw=get(url)
original=OUT/'PMMA_Hong2023_raw.txt'
if original.exists():assert original.read_bytes()==raw,'Preserve original retrieval'
else:original.write_bytes(raw)
rows=[list(map(float,line.split())) for line in raw.decode().splitlines() if line.strip() and not line.startswith('#')]
assert all(len(row) in (9,10) for row in rows),'Only optional final upper bound column may be absent'
pmma=[(r[0]*1000,r[1],r[5],r[4],r[8]) for r in rows]
selected=[r for r in pmma if 199.999999<=r[0]<=600.000001]
assert len(selected)==401 and all(all(math.isfinite(v) for v in r) for r in selected)
stream=io.StringIO();writer=csv.writer(stream,lineterminator='\n');writer.writerow(['wavelength_nm','n','k','delta_n','delta_k']);writer.writerows(pmma)
(OUT/'PMMA_Hong2023.csv').write_text(stream.getvalue(),encoding='utf-8')
items=[dict(name='PR_proxy_PMMA',source_url=url,commit=commit,sha256=hashlib.sha256(raw).hexdigest(),rows=len(pmma),selected_rows_200_600=len(selected),
  nk_indices_zero_based=[1,5],uncertainty_indices_zero_based=[4,8],schema_note='9 or 10 columns: optional final upper-bound column; retained raw, not confused with k',wavelength_unit_original='um',negative_k_count_200_600=sum(r[2]<0 for r in selected),
  license='No explicit repository license found; original numeric supplementary data retained with attribution, not relicensed',
  paper='https://arxiv.org/abs/2305.06551',scope='Spin-coated unbaked standalone 5.8+-0.9 um PMMA; design proxy, not PSS identity or nm-film process qualification',
  boundary='Raw data begin at 200 nm; strict ILS padding below 200 nm NOT qualified. No silent extrapolation.')]
database_commit=json.loads((OUT/'materials_manifest.json').read_text(encoding='utf-8'))['commit']
for name,path,scope in [
 ('carbon_proxy_taC','database/data/main/C/nk/Larruquert.yml','Tetrahedral amorphous carbon, density 3.25 g/cm3; NOT spin-on-carbon formulation'),
 ('oxide_proxy_SiO2','database/data/main/SiO2/nk/Rodriguez-de Marcos.yml','SiO2 deposited-film optical dataset candidate, NOT process-calibrated HSQ or bulk reference flat')]:
    url='https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/'+database_commit+'/'+urllib.parse.quote(path,safe='/')
    raw=get(url);(OUT/(name+'.yml')).write_bytes(raw)
    data=[]
    for line in raw.decode().splitlines():
        if re.fullmatch(r'\s*[\d.eE+\-]+\s+[\d.eE+\-]+\s+[\d.eE+\-]+\s*',line):
            w,n,k=map(float,line.split());data.append((w*1000,n,k))
    assert len(data)>20 and all(all(math.isfinite(v) for v in r) for r in data)
    assert all(data[i+1][0]>data[i][0] for i in range(len(data)-1))
    stream=io.StringIO();writer=csv.writer(stream,lineterminator='\n');writer.writerow(['wavelength_nm','n','k']);writer.writerows(data)
    (OUT/(name+'.csv')).write_text(stream.getvalue(),encoding='utf-8')
    items.append(dict(name=name,source_url=url,commit=database_commit,sha256=hashlib.sha256(raw).hexdigest(),rows=len(data),coverage_nm=[data[0][0],data[-1][0]],license='CC0-1.0',scope=scope))
result=dict(authority='User approved investigator-selected material proxies and five-UV-MM-fiber design assumption on 2026-10-17',materials=items,
   stage1_release=False,remaining='Full-band padding, interpolation/passivity, changed-film numerical qualification and final proxy mapping required. User input no longer required merely to select a proxy.')
manifest.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(result,indent=2,ensure_ascii=True))
