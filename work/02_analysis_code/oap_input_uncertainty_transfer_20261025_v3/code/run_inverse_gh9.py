"""Fresh two-seed M0 inversion for GH9 only."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def atomic(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);t=p.with_suffix(p.suffix+".tmp")
 t.write_text(json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8");t.replace(p)
def complete(folder,oh,seed):
 m=folder/"manifest.json";s=folder/"summary.json"
 if not (m.is_file() and s.is_file()): return False
 md=json.loads(m.read_text());sm=json.loads(s.read_text())
 if md.get("observation_sha256")!=oh or md.get("seed")!=seed: raise RuntimeError(f"Inverse identity mismatch: {folder}")
 return sm.get("stage")=="completed"
def choose(parent,seed):
 parent.mkdir(parents=True,exist_ok=True);b=parent/f"seed_{seed}"
 if not b.exists(): return b
 i=2
 while (parent/f"seed_{seed}_attempt{i:02d}").exists(): i+=1
 return parent/f"seed_{seed}_attempt{i:02d}"
def main():
 p=argparse.ArgumentParser();p.add_argument("--baseline-data",type=Path,required=True);p.add_argument("--observations",type=Path,required=True);p.add_argument("--max-seconds",type=int,default=3300)
 a=p.parse_args();start=time.monotonic();run=os.environ.get("CLOUD_RUN_ID","")
 if not run: raise RuntimeError("CLOUD_RUN_ID required")
 data=a.baseline_data.resolve();obs=a.observations.resolve();known=data/"known.json";instrument=data/"instrument.json"
 if not all(x.is_file() for x in (known,instrument,obs)): raise FileNotFoundError("M0 input missing")
 if sha(instrument)!=sha(ROOT/"data/instrument.json"): raise RuntimeError("Baseline instrument differs from frozen local M0 input")
 k=json.loads(known.read_text());bad={"gap_um","beta_x_deg","beta_y_deg","hsq_nm","pss_nm","soc_nm","tio2_nm","case","truth","film_nm"}
 if bad.intersection(k): raise RuntimeError("Unknown truth leaked into inverse input")
 with np.load(obs,allow_pickle=False) as z:
  if z["spectra"].shape!=(5,20001) or not np.isfinite(z["spectra"]).all(): raise RuntimeError("GH9 observation invalid")
 oh=sha(obs);parent=ROOT/"output/inverse/FQ_GH9";done=[];ledger=ROOT/"output/inverse_GH9_continuation.json"
 for seed in (2026102503,2026102504):
  base=parent/f"seed_{seed}"
  candidates=[base]+sorted(parent.glob(f"seed_{seed}_attempt*")) if parent.exists() else []
  finished=next((q for q in candidates if complete(q,oh,seed)),None)
  if finished:
   done.append({"seed":seed,"observation_sha256":oh,"output":str(finished),"reused_same_case":True});continue
  out=choose(parent,seed)
  command=[sys.executable,"-u",str(ROOT/"code/run_inverse_fresh_m0.py"),"--observations",str(obs),"--instrument",str(instrument),"--output",str(out),"--generations","40","--local-nfev","100","--seed",str(seed)]
  rem=int(a.max_seconds-(time.monotonic()-start))
  if rem<15: atomic(ledger,{"state":"needs_continuation","run_id":run,"done":done,"next_seed":seed});return 75
  atomic(ledger,{"state":"running","run_id":run,"done":done,"current_seed":seed,"output":str(out),"argv":command})
  out.parent.mkdir(parents=True,exist_ok=True)
  with (out.parent/(out.name+".stdout")).open("xb") as so,(out.parent/(out.name+".stderr")).open("xb") as se: r=subprocess.run(command,stdout=so,stderr=se,timeout=rem,check=False)
  if r.returncode: raise RuntimeError(f"M0 returned {r.returncode}; inspect stderr")
  if not complete(out,oh,seed): raise RuntimeError(f"M0 did not seal result: {out}")
  done.append({"seed":seed,"observation_sha256":oh,"output":str(out),"reused_same_case":False});atomic(ledger,{"state":"running","run_id":run,"done":done})
 result={"state":"complete","run_id":run,"done":done,"optimizer":{"model":"unchanged M0","generations":40,"local_nfev":100,"fresh_seeds":[2026102503,2026102504]},"elapsed_seconds":time.monotonic()-start}
 atomic(ledger,result);print(json.dumps(result,ensure_ascii=False),flush=True);return 0
if __name__=="__main__": raise SystemExit(main())
