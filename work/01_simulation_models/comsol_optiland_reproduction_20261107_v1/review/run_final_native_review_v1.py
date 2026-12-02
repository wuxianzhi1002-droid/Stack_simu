"""Final native reload, no re-solve. Requires the completed final delivery manifest."""
from pathlib import Path
import subprocess,json,hashlib,time,sys,argparse
P=Path(__file__).resolve().parent;T=P.parent;BIN=Path(r'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64')
a=argparse.ArgumentParser();a.add_argument('--manifest',required=True);args=a.parse_args();manifest=Path(args.manifest).resolve();assert manifest.is_file() and manifest.is_relative_to(T.resolve())
models=[T/'stage2/stage2_order_88_attempt01_representative_v4.mph',T/'stage1/stage1_full_400nm_config_v3.mph'];before={str(f.relative_to(T)):hashlib.sha256(f.read_bytes()).hexdigest() for f in models};finalsha=hashlib.sha256(manifest.read_bytes()).hexdigest()
processes=subprocess.run(['tasklist','/FO','CSV','/NH','/FI','IMAGENAME eq comsolbatch.exe'],capture_output=True,check=True);(P/'review_final_process_preflight.log').write_bytes(processes.stdout+processes.stderr)
if b'comsolbatch.exe' in processes.stdout.lower():raise RuntimeError('Existing COMSOL batch; wait rather than start another')
records=[]
for name,cmd in [('compile',[str(BIN/'comsolcompile.exe'),'ReviewFinalNativeV1.java']),('read',[str(BIN/'comsolbatch.exe'),'-np','4','-inputfile','ReviewFinalNativeV1.class','-batchlog','review_final_native_comsol.log','-batchlogout','-nosave'])]:
 out=P/f'review_final_{name}_stdout.log';err=P/f'review_final_{name}_stderr.log';assert not out.exists() and not err.exists()
 start=time.time()
 with out.open('wb') as fo,err.open('wb') as fe:r=subprocess.run(cmd,cwd=P,stdout=fo,stderr=fe,timeout=180)
 records.append({'step':name,'argv':cmd,'exit_code':r.returncode,'elapsed_s':time.time()-start});print(json.dumps(records[-1]),flush=True)
 if r.returncode:break
 if name=='compile' and not (P/'ReviewFinalNativeV1.class').is_file():raise RuntimeError('Compiler exited0 without class')
log=P/'review_final_read_stdout.log';ok=len(records)==2 and all(x['exit_code']==0 for x in records) and log.exists() and 'REVIEW_FINAL_NATIVE_PASS' in log.read_text(errors='replace') and all(hashlib.sha256((T/f).read_bytes()).hexdigest()==h for f,h in before.items()) and hashlib.sha256(manifest.read_bytes()).hexdigest()==finalsha
report={'status':'PASS_FINAL_NATIVE_RELOAD' if ok else 'FAIL_FINAL_NATIVE_RELOAD','manifest':str(manifest),'manifest_sha256':finalsha,'model_hashes':before,'model_unchanged':all(hashlib.sha256((T/f).read_bytes()).hexdigest()==h for f,h in before.items()),'steps':records,'scope':'Actual saved solution and full optical config re-opened in native COMSOL, no solve and no model save; raw endpoints audited separately.'};(P/'review_final_native_result.json').write_text(json.dumps(report,indent=2),encoding='utf-8');sys.exit(0 if ok else 1)
