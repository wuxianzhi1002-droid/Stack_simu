from pathlib import Path
import hashlib, json

OUT=Path(__file__).resolve().parent
ROOT=Path(__file__).resolve().parents[4]
TASK_ID="TASK_OPTILAND_FIVE_FIBER_M1_FIXED_OPTICS_20261112_01"
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
# Verify the bound baseline and the eight frozen source inputs before making the archive manifest.
base_dir=ROOT/"work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/dispatch"
base=json.loads((base_dir/"baseline_M1_fixed_v1.json").read_text(encoding="utf-8"))
frozen=json.loads((base_dir/"frozen_inputs_v1.json").read_text(encoding="utf-8"))
assert sha(base_dir/"baseline_M1_fixed_v1.json")==frozen["new_baseline"]["sha256"]
for item in frozen["inputs"]:
 p=ROOT/item["path"]; assert p.is_file() and p.stat().st_size==item["bytes"] and sha(p)==item["sha256"],item["path"]
formal=sorted((OUT/"raw").glob("M1_m*_formal_v1.npz")); virtual=sorted((OUT/"raw").glob("M1_m*_virtual_v1.npz"))
orders=[int(p.name.split("_m")[1].split("_")[0]) for p in formal]
assert len(formal)==88 and len(virtual)==88 and orders==list(range(44,132))
# Preserve old manifests; exclude only this version and its digest sidecar from its own inventory.
manifest_path=OUT/"manifest_M1_v4.json"; sidecar=OUT/"manifest_M1_v4.sha256"
files=[]
for p in sorted(x for x in OUT.rglob("*") if x.is_file() and x not in (manifest_path,sidecar)):
 b=p.read_bytes(); files.append({"path":p.relative_to(OUT).as_posix(),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
manifest={"task_id":TASK_ID,"supersedes":"manifest_M1_v3.json for archive integrity; v1-v3 retained unchanged","baseline_sha256":sha(base_dir/"baseline_M1_fixed_v1.json"),"formal_orders":88,"virtual_orders":88,"corrected_total_native_ray_histories":25651200,"file_count":len(files),"files":files}
manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
digest=sha(manifest_path); sidecar.write_text(digest+"  "+manifest_path.name+"\n",encoding="ascii")
# Independent self-check against the just-written inventory.
bad=[]
for item in files:
 p=OUT/item["path"]
 if not p.is_file() or p.stat().st_size!=item["bytes"] or sha(p)!=item["sha256"]: bad.append(item["path"])
actual={p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file() and p not in (manifest_path,sidecar)}
listed={x["path"] for x in files}
sidecar_ok=sidecar.read_text(encoding="ascii").split()[0]==sha(manifest_path)
print(json.dumps({"manifest":"manifest_M1_v4.json","listed_files":len(files),"bad_files":bad,"unlisted_files":sorted(actual-listed),"sidecar_ok":sidecar_ok,"baseline_and_8_inputs_ok":True,"formal_orders":len(formal),"virtual_orders":len(virtual),"orders_44_to_131":orders==list(range(44,132)),"manifest_sha256":digest},ensure_ascii=False))
if bad or actual!=listed or not sidecar_ok: raise SystemExit(1)
