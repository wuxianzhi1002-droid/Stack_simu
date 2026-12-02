"""Find actual upstream public data filenames before choosing resist proxies."""
from pathlib import Path
import json,urllib.request
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_inputs_20261017_v1'
commit=json.loads((OUT/'materials_manifest.json').read_text(encoding='utf-8'))['commit']
url='https://api.github.com/repos/polyanskiy/refractiveindex.info-database/git/trees/'+commit+'?recursive=1'
with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'STACK-simu-input-audit'}),timeout=30) as response:tree=json.load(response)
rows=[r['path'] for r in tree['tree'] if '/nk/' in r['path'] and ('methacrylate' in r['path'].lower() or 'styrene' in r['path'].lower() or '/C/' in r['path'] or 'HSQ' in r['path'])]
(OUT/'proxy_database_candidates.json').write_text(json.dumps(dict(commit=commit,url=url,paths=rows,truncated=tree.get('truncated')),indent=2),encoding='utf-8')
print('\n'.join(rows))
