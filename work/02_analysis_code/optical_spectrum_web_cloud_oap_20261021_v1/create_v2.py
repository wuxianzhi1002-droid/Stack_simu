"""Preserve preflight-blocked v1; create independently frozen shared-GPU-safe v2."""
import shutil,ast
from settings import HERE,ROOT
target=HERE.with_name('optical_spectrum_web_cloud_oap_20261021_v2');target.mkdir(exist_ok=False)
for p in HERE.iterdir():
    if p.is_file() and p.suffix in ('.py','.sh','.js') and p.name!='create_v2.py':
        text=p.read_text(encoding='utf-8').replace('web_oap8769_20261021_v1','web_oap8769_20261021_v2').replace('cloud-oap8769-20261021-v1','cloud-oap8769-20261021-v2')
        (target/p.name).write_text(text,encoding='utf-8',newline='\n')
shutil.copytree(HERE/'static',target/'static')
p=target/'static/index.html';p.write_text(p.read_text(encoding='utf-8').replace('cloud-oap-20261021-v1','cloud-oap-20261021-v2'),encoding='utf-8')
p=target/'ops.py';text=p.read_text(encoding='utf-8')
text=text.replace(' && test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"','')
p.write_text(text,encoding='utf-8',newline='\n')
p=target/'launch_job.sh';text=p.read_text(encoding='utf-8')
old='while ! flock -n 9; do\n'
new='while true; do\n  if flock -n 9; then\n    if test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"; then break; fi\n    flock -u 9\n  fi\n'
assert text.count(old)==1;text=text.replace(old,new);p.write_text(text,encoding='utf-8',newline='\n')
p=target/'remote_control.py';text=p.read_text(encoding='utf-8')
old="    if not job.exists():return {'state':'absent','id':jid}"
new="""    ready=False
    if (ROOT/'qualification.json').exists():
        q=json.loads((ROOT/'qualification.json').read_text());ready=q.get('pass') and q.get('release_sha256')==sha(ROOT/'code.sha256')
    if not job.exists():return {'state':'absent','id':jid,'release_ready':bool(ready)}"""
assert text.count(old)==1;text=text.replace(old,new);p.write_text(text,encoding='utf-8',newline='\n')
p=target/'app.py';text=p.read_text(encoding='utf-8')
text=text.replace("def create(kind,p=None,pair=None,bounds=None):\n", "def ensure_ready():\n    if not control('status','cloud_'+'0'*32).get('release_ready'):raise ValueError('云端新内核尚未完成GPU核对；保留已有排队测试，不提交重复任务')\ndef create(kind,p=None,pair=None,bounds=None):\n    ensure_ready()\n")
needle="@app.get('/api/inverse/contract')"
text=text.replace(needle,"@app.get('/api/gpu/readiness')\ndef readiness():\n    return jsonify(ready=bool(control('status','cloud_'+'0'*32).get('release_ready')))\n"+needle)
p.write_text(text,encoding='utf-8',newline='\n')
p=target/'test_contract.py';text=p.read_text(encoding='utf-8').replace("with patch.object(web.pool,'submit') as submit:","with patch.object(web.pool,'submit') as submit, patch.object(web,'ensure_ready'):")
p.write_text(text,encoding='utf-8',newline='\n')
for p in target.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'))
print(target)
