"""Fetch a primary paper and render Fig. 6 for source review; no simulation."""
from pathlib import Path
import datetime, hashlib, json, platform, subprocess, sys, urllib.request

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'work/04_results_and_datasets/system_realism_material_review_20261018_v1'
URL = 'https://scholars.lib.ntu.edu.tw/server/api/core/bitstreams/0f396a23-f969-4adb-8e78-56115c01a793/content'
POPPLER = Path('C:/Users/wuxianzhi/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe')

def main():
    OUT.mkdir(parents=True, exist_ok=False)
    meta = dict(url=URL, doi='10.1295/polymj.32.67', timestamp=datetime.datetime.now().astimezone().isoformat(),
                python=sys.version, platform=platform.platform(), command=sys.argv,
                script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                purpose='Primary-source visual review only; not digitized optical constants',
                stage1_release=False)
    try:
        with urllib.request.urlopen(URL, timeout=40) as response:
            data = response.read(12_000_001)
        assert data.startswith(b'%PDF-') and len(data) <= 12_000_000
        pdf = OUT / 'chen_lee_2000.pdf'
        pdf.write_bytes(data)
        meta.update(pdf_sha256=hashlib.sha256(data).hexdigest(), pdf_bytes=len(data))
        command = [str(POPPLER), '-f', '6', '-l', '6', '-scale-to', '2400', '-png', '-singlefile', str(pdf), str(OUT/'page_6')]
        p = subprocess.run(command, capture_output=True, timeout=40)
        (OUT/'render.stdout').write_bytes(p.stdout)
        (OUT/'render.stderr').write_bytes(p.stderr)
        meta.update(render_command=command, render_returncode=p.returncode)
        assert p.returncode == 0 and (OUT/'page_6.png').is_file()
    finally:
        (OUT/'source_review_manifest.json').write_text(json.dumps(meta, indent=2), encoding='utf-8')
    print(json.dumps(meta, indent=2))

if __name__ == '__main__':
    main()
