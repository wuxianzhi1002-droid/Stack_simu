"""Read-only current-stage2 progress snapshot, no solver or scheduling actions."""
from pathlib import Path
from datetime import datetime,timezone
import json,os,time
p=Path(__file__).resolve().parent.parent/"stage2"
def read(name):
 q=p/name
 if not q.exists():return None
 try:return json.loads(q.read_text(encoding="utf-8"))
 except (OSError,json.JSONDecodeError) as e:return {"read_status":"transient_or_invalid","error":str(e)}
def alive(pid):
 if os.name!="nt" or not pid:return None
 import ctypes
 from ctypes import wintypes
 k=ctypes.WinDLL("kernel32",use_last_error=True)
 k.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];k.OpenProcess.restype=wintypes.HANDLE
 k.GetExitCodeProcess.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)];k.GetExitCodeProcess.restype=wintypes.BOOL
 k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
 h=k.OpenProcess(0x1000,False,int(pid))
 if not h:return False
 try:
  code=wintypes.DWORD();ok=k.GetExitCodeProcess(h,ctypes.byref(code));return bool(ok and code.value==259)
 finally:k.CloseHandle(h)
live=read("stage2_live_checkpoint_v1.json");post=read("stage2_postprocess_status_v1.json")
done=[]
for q in p.glob("order_*_checkpoint_*p3.json"):
 try:
  d=json.loads(q.read_text(encoding="utf-8"))
  if d.get("science_valid")==18*4704 and d.get("calibration_valid")==18*480 and d.get("anchor_valid_mask_match") and d.get("anchor_max_error_mm",1)<=.00135 and d.get("holdout_max_error_mm",1)<=.000675 and d.get("science_path_unverified",1)==0:
   done.append(d["order"])
 except (OSError,json.JSONDecodeError,KeyError):continue
filtered={k:live[k] for k in ["status","current_order","last_completed_order","case_indices","attempt","updated_epoch","reason"] if k in (live or {})}
if live and "updated_epoch" in live:filtered["seconds_since_checkpoint"]=round(time.time()-live["updated_epoch"],1)
r={"observed_utc":datetime.now(timezone.utc).isoformat(),"stage":2,"completed_order_count":len(set(done)),"completed_orders":sorted(set(done)),"live_checkpoint":filtered,"postprocess":post,"runner_alive_if_pid_recorded":alive((post or {}).get("runner_pid")),"manifest_exists":(p/"stage2_manifest_v1.json").exists(),"scope":"Live execution snapshot only, no independent all-stage pass."}
print(json.dumps(r,ensure_ascii=False,indent=2))
