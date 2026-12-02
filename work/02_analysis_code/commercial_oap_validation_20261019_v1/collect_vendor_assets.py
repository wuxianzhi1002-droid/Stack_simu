"""Archive public manufacturer product pages; identify, never invent, asset URLs."""
from pathlib import Path
import argparse, datetime, hashlib, json, re, sys, traceback, urllib.request, urllib.parse

PAGES={
 'EO_25469_DUV_203p2':'https://www.edmundoptics.com/p/254mm-dia-x-2032mm-efl-enhanced-deep-uv-duv-90-off-axis-mirror/51231/',
 'EO_25468_DUV_101p6':'https://www.edmundoptics.com/p/254mm-dia-x-1016mm-efl-enhanced-deep-uv-duv-90-off-axis-mirror/51230/',
 'EO_37269_UV_203p2_geometry_only':'https://www.edmundoptics.com/p/127mm-dia-x-2032mm-efl-uv-enhanced-aluminum-50-90-deg-off-axis-mirror/38575/',
 'Energetiq_FAQ':'https://www.energetiq.com/faq',
 'Energetiq_EQ99X':'https://www.energetiq.com/eq99x-high-brightness-broadband-light-source'
}


def fetch(url):
    request=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 scientific optical-model verification'})
    with urllib.request.urlopen(request,timeout=30) as response:
        data=response.read(12_000_001)
        if len(data)>12_000_000: raise ValueError('Asset exceeds explicit size cap')
        return data,dict(url=response.url,status=response.status,content_type=response.headers.get('Content-Type'))


def main(output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False)
    report=dict(time=datetime.datetime.now().astimezone().isoformat(),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),pages=[])
    for name,url in PAGES.items():
        row=dict(name=name,requested=url)
        try:
            data,info=fetch(url);row.update(info);target=output/(name+'.html');target.write_bytes(data)
            row.update(local=str(target),sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))
            html=data.decode('utf-8',errors='replace')
            links=[]
            for match in re.finditer(r'(?:href|src)\s*=\s*["\']([^"\']+)["\']',html,re.I):
                link=urllib.parse.urljoin(url,match.group(1))
                if any(word in link.lower() for word in ('download','document','zemax','.zar','.zmx','.step','.pdf')):
                    links.append(link)
            row['candidate_urls']=sorted(set(links))
            snippets=[]
            for match in re.finditer(r'zemax|download|productresources|resourcefiles',html,re.I):
                snippets.append(html[max(0,match.start()-160):match.end()+240])
            (output/(name+'_download_snippets.json')).write_text(json.dumps(snippets,indent=2,ensure_ascii=False),encoding='utf-8')
            print(name,len(data),'candidates',len(row['candidate_urls']),flush=True)
        except Exception:
            row['error']=traceback.format_exc();print(name,'FAILED',row['error'].splitlines()[-1],flush=True)
        report['pages'].append(row)
        (output/'collection_manifest.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    return 0 if all('sha256' in p for p in report['pages']) else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();sys.exit(main(a.output))
