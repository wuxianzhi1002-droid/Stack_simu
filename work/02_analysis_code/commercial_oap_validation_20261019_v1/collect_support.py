"""Download only support files listed in the observed manufacturer Documents response."""
from pathlib import Path
import argparse, hashlib, json, sys, urllib.parse
from collect_vendor_assets import fetch


def main(models,output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False)
    report={'files':[],'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    data=json.loads((models/'model_manifest.json').read_text(encoding='utf-8'))
    for product in data['products']:
        if 'DUV' not in product['name']:continue
        folder=output/product['name'];folder.mkdir()
        for item in product['all_document_links']:
            label=item['label'].strip()
            if label not in ('Curve','PDF Drawing'):continue
            url=urllib.parse.urljoin(product['product_url'],item['href'])
            raw,info=fetch(url)
            suffix='.pdf' if raw.startswith(b'%PDF') else '.xlsx' if raw.startswith(b'PK') else '.txt'
            target=folder/(('reflectance_curve' if label=='Curve' else 'drawing')+suffix)
            target.write_bytes(raw)
            report['files'].append(dict(product=product['name'],label=label,url=url,local=str(target),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),http=info))
            print(product['name'],label,len(raw),suffix,flush=True)
        (output/'support_manifest.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    return 0


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--models',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();sys.exit(main(a.models,a.output))
