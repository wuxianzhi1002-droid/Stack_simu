"""Preserve deployed v2; create v3 for bounds excluding zero tilt."""
import ast,shutil
from settings import HERE
target=HERE.with_name('optical_spectrum_web_cloud_oap_20261021_v3');target.mkdir(exist_ok=False)
for p in HERE.iterdir():
    if p.is_file() and p.suffix in ('.py','.sh','.js','.cmd') and p.name not in ('create_v3.py','delivery_tools.py'):
        text=p.read_text(encoding='utf-8').replace('web_oap8769_20261021_v2','web_oap8769_20261021_v3').replace('cloud-oap8769-20261021-v2','cloud-oap8769-20261021-v3')
        (target/p.name).write_text(text,encoding='utf-8',newline='\n')
shutil.copytree(HERE/'static',target/'static')
p=target/'static/index.html';p.write_text(p.read_text(encoding='utf-8').replace('cloud-oap-20261021-v2','cloud-oap-20261021-v3'),encoding='utf-8')
p=target/'inverse_entry.py';text=p.read_text(encoding='utf-8')
needle="exec(compile(text,str(source)+' [explicit user bounds]'"
assert text.count(needle)==1
insert="""assert text.count('np.zeros((501, 2))')==1
text=text.replace('np.zeros((501, 2))','np.clip(np.zeros((501, 2)), LO[1:3], HI[1:3])')
"""
text=text.replace(needle,insert+needle);p.write_text(text,encoding='utf-8',newline='\n')
for p in target.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'))
print(target)
