from pathlib import Path
import json,hashlib,argparse
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  for b in iter(lambda:f.read(8*1024*1024),b""): h.update(b)
 return h.hexdigest()
def key(exact): return hashlib.sha256(json.dumps(exact,sort_keys=True).encode()).hexdigest()
def verify_cache(cache,exact):
 marker=cache/"complete.json"
 if not marker.is_file(): return False
 m=json.loads(marker.read_text(encoding="utf-8"))
 if m.get("inputs")!=exact: raise RuntimeError(f"cache identity mismatch: {cache}")
 arr=cache/m["array_file"]
 if not arr.is_file() or sha(arr)!=m.get("array_sha256"): raise RuntimeError(f"cache array hash mismatch: {arr}")
 return True
def audit(data,baseline,gh7,out):
 data=Path(data);baseline=Path(baseline);gh7=Path(gh7);out=Path(out);code=ROOT/"code"
 if sha(code/"config.json")!=sha(baseline/"code/config.json"): raise RuntimeError("F0 config differs")
 if sha(ROOT/"frozen_forward_manifest/code.sha256")!=sha(baseline/"frozen_forward_manifest/code.sha256"): raise RuntimeError("forward fingerprint differs")
 manifest=data/"inputs_initial_01.json";rows=json.loads(manifest.read_text(encoding="utf-8"))["records"]
 if len(rows)!=93 or len({r["wavelength_nm"] for r in rows})!=93: raise RuntimeError("Expected 93 unique native fields")
 baseline_exit=(baseline/"exit_code.txt").read_text().strip()
 if baseline_exit!="0": raise RuntimeError("F0 generation did not exit zero")
 config_sha=sha(code/"config.json");fingerprint=sha(ROOT/"frozen_forward_manifest/code.sha256")
 counts={"fields_checked":0,"cache_GH3":0,"cache_GH5":0,"cache_GH7":0};missing=[]
 for row in rows:
  fp=data/row["file"];mp=data/row["metadata"]
  if not fp.is_file() or not mp.is_file(): raise FileNotFoundError(str(fp if not fp.is_file() else mp))
  if sha(fp)!=row["sha256"] or sha(mp)!=row["metadata_sha256"]: raise RuntimeError(f"native input hash mismatch: {row['wavelength_nm']}")
  meta=json.loads(mp.read_text(encoding="utf-8"))
  if meta.get("actual_API_position_error_mm",1)>=1e-9 or meta.get("actual_API_carrier_error",1)>=1e-11: raise RuntimeError(f"native frame mismatch: {row['wavelength_nm']}")
  counts["fields_checked"]+=1
  for order,folder in ((3,baseline/"output/node_cache"),(5,baseline/"output/node_cache"),(7,gh7/"output/node_cache")):
   exact={"wave":row["wavelength_nm"],"order":order,"field_sha256":row["sha256"],"metadata_sha256":row["metadata_sha256"],"config_sha256":config_sha,"code_fingerprint":fingerprint}
   if not verify_cache(folder/key(exact),exact): missing.append({"wave":row["wavelength_nm"],"order":order})
   else: counts[f"cache_GH{order}"]+=1
 if missing: raise RuntimeError(f"required old cache missing: {missing[:5]}")
 known=json.loads((data/"known.json").read_text(encoding="utf-8"))
 forbidden={"gap_um","beta_x_deg","beta_y_deg","hsq_nm","pss_nm","soc_nm","tio2_nm","case","truth","film_nm"}
 if forbidden.intersection(known): raise RuntimeError("known instrument file leaks fitted truth")
 report={"state":"preflight_pass","native_manifest_sha256":sha(manifest),"config_sha256":config_sha,"frozen_forward_manifest_sha256":fingerprint,
 "input_counts":counts,"baseline_exit_code":baseline_exit,"known_truth_keys_absent":True,
 "cache_origins":{"GH3":"read-only F0 cache","GH5":"read-only F0 cache","GH7":"read-only prior FQ output"},
 "GH9":"will be newly evaluated at all 93 native wavelengths; 81 source positions per wavelength","qualification_gates_relaxed":False}
 out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
 return report
def main():
 p=argparse.ArgumentParser();p.add_argument("--data",required=True);p.add_argument("--baseline",required=True);p.add_argument("--gh7",required=True);p.add_argument("--output",required=True)
 a=p.parse_args();print(json.dumps(audit(a.data,a.baseline,a.gh7,a.output),ensure_ascii=False),flush=True)
if __name__=="__main__": main()
