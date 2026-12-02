"""Archive CC0 optical-constant tables at a specific upstream Git commit.

Data qualification only: no substitution into the user's actual sample.
"""
from pathlib import Path
import urllib.request,hashlib,json,datetime,re,csv,io
HERE=Path(__file__).resolve().parent
OUT=HERE.parents[2]/'work/04_results_and_datasets/system_realism_inputs_20261017_v1'
OUT.mkdir(parents=True,exist_ok=True)
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'STACK-simu-input-audit'}),timeout=30) as response:return response.read()
if (OUT/'materials_manifest.json').exists():raise RuntimeError('Preserve existing provenance')
repo='polyanskiy/refractiveindex.info-database'
commit=json.loads(get('https://api.github.com/repos/'+repo+'/commits/main'))['sha']
items=[('Cu_Johnson1972','database/data/main/Cu/nk/Johnson.yml','https://doi.org/10.1103/PhysRevB.6.4370','Room-temperature literature film, not this sample'),
       ('TiO2_Siefke2016','database/data/main/TiO2/nk/Siefke.yml','https://doi.org/10.1002/adom.201600250','ALD 350 nm film; not automatically valid for present 30–50 nm film')]
rows=[]
for name,path,doi,scope in items:
    url='https://raw.githubusercontent.com/'+repo+'/'+commit+'/'+path
    raw=get(url);(OUT/(name+'.yml')).write_bytes(raw)
    text=raw.decode('utf-8');assert 'CC0' in text
    data=[]
    for line in text.splitlines():
        if re.fullmatch(r'\s*[\d.eE+\-]+\s+[\d.eE+\-]+\s+[\d.eE+\-]+\s*',line):
            w,n,k=map(float,line.split());data.append((w*1000,n,k))
    assert len(data)>20 and all(data[i+1][0]>data[i][0] for i in range(len(data)-1))
    assert all(w>0 and n>0 and k>=0 for w,n,k in data)
    stream=io.StringIO();writer=csv.writer(stream,lineterminator='\n');writer.writerow(['wavelength_nm','n','k']);writer.writerows(data)
    (OUT/(name+'.csv')).write_text(stream.getvalue(),encoding='utf-8')
    rows.append(dict(name=name,url=url,doi=doi,license='CC0-1.0',sha256=hashlib.sha256(raw).hexdigest(),rows=len(data),coverage_nm=[data[0][0],data[-1][0]],covers_200_600=data[0][0]<=200 and data[-1][0]>=600,scope=scope,interpolation_policy='piecewise linear in wavelength for n and k; no extrapolation; interpolation convergence not yet qualified'))
manifest=dict(commit=commit,retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),materials=rows,
 missing=['HSQ process-specific UV n,k','PSS unambiguous chemical formulation and n,k','SOC formulation, cure and n,k','actual source spectrum, optical throughput and detector QE'],stage1_release=False)
(OUT/'materials_manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(manifest,indent=2,ensure_ascii=True))
