"""Bind native calibration-path diagnostics not kept as separate cached arrays."""
from pathlib import Path
import json,hashlib,argparse
p=Path(__file__).resolve().parent;s=p.parent/'stage2'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);a=ap.parse_args();out=p/a.output
 if out.parent!=p or out.exists():raise ValueError('new scoped output required')
 records=[];checks={}
 for m in range(44,132):
  v='v2' if m==45 else 'v4';f=s/f'order_{m:03d}_{v}_stdout.log';h=hashlib.sha256();counts={i:0 for i in range(18)};bad=[]
  with f.open('rb') as stream:
   for b in stream:
    h.update(b)
    if not b.startswith(b'RAY,'):continue
    first=b.split(b',',4);ci=int(first[2]);rid=int(first[3]);is_cal=(m==44 and ci in [0,16]) or rid>=4704
    if is_cal:
     counts[ci]+=1
     if int(b.rsplit(b',',1)[1])!=1:bad.append([ci,rid])
  checks[f'm{m}:calibration_480_each']=set(counts.values())=={480}
  checks[f'm{m}:calibration_native_OAP_turn']=not bad
  records.append({'order':m,'raw':f.name,'sha256':h.hexdigest(),'calibration_native_rows':sum(counts.values()),'bad':bad})
 checks={k:bool(v) for k,v in checks.items()};ok=all(checks.values())
 r={'status':'PASS_NATIVE_CALIBRATION_PATH_DIAGNOSTICS' if ok else 'FAIL_NATIVE_CALIBRATION_PATH_DIAGNOSTICS','checks':checks,'records':records,'scope':'Sampled native OAP turn flag for all 18x480x88 calibration rays. This flag is not an interaction event log. CCD conditions and coordinates checked in separate raw/cache audits.'}
 out.write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps({'status':r['status'],'checks':len(checks),'failed':[k for k,v in checks.items() if not v]}));raise SystemExit(0 if ok else 1)
if __name__=='__main__':main()
