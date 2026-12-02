"""Bounded public-source metadata/access probe; no optical constants inferred."""
from pathlib import Path
import datetime, hashlib, json, platform, sys, urllib.request, urllib.error

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'work/04_results_and_datasets/system_realism_material_review_20261018_v1'
URLS = {
    'crossref_roychowdhury': 'https://api.crossref.org/works/10.1116/1.5095422',
    'publisher_roychowdhury': 'https://pubs.aip.org/avs/sss/article/27/1/016002/366983/Polymethyl-methacrylate-Optical-properties-from',
}

def main():
    report = OUT/'roychowdhury_access.json'
    assert OUT.is_dir() and not report.exists(), 'Preserve prior evidence'
    rows = []
    for name, url in URLS.items():
        row = dict(name=name, url=url)
        try:
            with urllib.request.urlopen(url, timeout=25) as r:
                body=r.read(4_000_001)
                assert len(body)<=4_000_000
                row.update(status=r.status, final_url=r.url, content_type=r.headers.get('Content-Type'))
        except urllib.error.HTTPError as e:
            body=e.read(100_000)
            row.update(status=e.code, error=str(e))
        except Exception as e:
            body=b''
            row.update(status='UNKNOWN', error=repr(e))
        path=OUT/(name+'.response')
        assert not path.exists()
        path.write_bytes(body)
        row.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
        rows.append(row)
    data=dict(timestamp=datetime.datetime.now().astimezone().isoformat(), python=sys.version,
              platform=platform.platform(), script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              requests=rows, stage1_release=False,
              limit='Metadata or successful access is not usable numeric n/k or material validation')
    report.write_text(json.dumps(data,indent=2),encoding='utf-8')
    print(json.dumps(data,indent=2))

if __name__=='__main__':
    main()
