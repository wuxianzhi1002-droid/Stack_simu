"""Mechanical local-helper copy only; does not change deployed v3 numerical files."""
from settings import HERE
source=(HERE/'delivery_tools.py').read_text(encoding='utf-8')
source=source.replace("QUALIFICATION='cloud_aa29ce31b1d04290b58ab94844374bb0'","QUALIFICATION=None")
source=source.replace("a=p.parse_args()","p.add_argument('--id');a=p.parse_args();QUALIFICATION=a.id\n    if a.action=='collect-qualification' and not QUALIFICATION:p.error('--id required')")
target=HERE.with_name('optical_spectrum_web_cloud_oap_20261021_v3')/'delivery_tools.py'
with target.open('x',encoding='utf-8',newline='\n') as f:f.write(source)
