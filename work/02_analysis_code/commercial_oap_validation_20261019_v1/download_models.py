"""Resolve the product's observed Documents endpoint and archive optical models."""
from pathlib import Path
from html.parser import HTMLParser
import argparse, hashlib, html, json, re, sys, traceback, urllib.parse
from collect_vendor_assets import fetch


class Anchors(HTMLParser):
    def __init__(self): super().__init__();self.links=[];self.current=None
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='a':self.current={'href':attrs.get('href',''),'label':'','attributes':attrs}
    def handle_data(self,data):
        if self.current is not None:self.current['label']+=data
    def handle_endtag(self,tag):
        if tag=='a' and self.current is not None:self.links.append(self.current);self.current=None


def main(collection,output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False)
    manifest=json.loads((collection/'collection_manifest.json').read_text(encoding='utf-8'))
    report={'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'products':[]}
    for page in manifest['pages']:
        if not page['name'].startswith('EO_'):continue
        row={'name':page['name'],'product_url':page['requested'],'downloads':[]}
        try:
            raw=Path(page['local']).read_text(encoding='utf-8')
            # These parameters are extracted from the site's inline loader, not guessed.
            match=re.search(r'data-url="([^"]+_Documents[^"]*)"',raw)
            material=re.search(r'"\?materialNumber="\s*\+\s*\x27(\d+)\x27',raw)
            part=re.search(r'"&partNumberID="\s*\+\s*\x27(\d+)\x27',raw)
            if not(match and material and part):raise ValueError('Document loader schema missing')
            endpoint=urllib.parse.urljoin(page['requested'],match.group(1))+'?'+urllib.parse.urlencode({'materialNumber':material.group(1),'partNumberID':part.group(1)})
            data,info=fetch(endpoint);folder=output/page['name'];folder.mkdir()
            (folder/'documents.html').write_bytes(data);row['document_endpoint']=endpoint
            parser=Anchors();parser.feed(data.decode('utf-8'))
            row['all_document_links']=parser.links
            for index,link in enumerate(parser.links):
                label=link['label']+' '+str(link['attributes'])
                if not any(w in label.lower() for w in ('zemax','.zmx','.zar')):continue
                url=urllib.parse.urljoin(endpoint,html.unescape(link['href']))
                if not url.startswith('https://') or 'edmundoptics' not in urllib.parse.urlparse(url).hostname:raise ValueError('Unapproved asset host')
                payload,meta=fetch(url)
                suffix='.zmx' if 'zmx' in label.lower() else '.zar' if 'zar' in label.lower() else '.bin'
                target=folder/f'optical_model_{index:02}{suffix}';target.write_bytes(payload)
                row['downloads'].append(dict(label=link['label'].strip(),url=url,local=str(target),sha256=hashlib.sha256(payload).hexdigest(),bytes=len(payload),http=meta))
            print(row['name'],'models',len(row['downloads']),flush=True)
        except Exception:row['error']=traceback.format_exc();print(row['name'],'FAILED',row['error'].splitlines()[-1],flush=True)
        report['products'].append(row)
        (output/'model_manifest.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    return 0 if all(row['downloads'] for row in report['products']) else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--collection',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();sys.exit(main(a.collection,a.output))
