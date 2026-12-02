from pathlib import Path
import json,hashlib,mmap,collections
ROOT=Path.cwd(); RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"; BASE=RES/"v57_core_na_union_gap_audit_v1/gap_manifest.json"; OUT=RES/"v57_core_na_union_gap_audit_v2";OUT.mkdir(parents=True,exist_ok=True)
SPECS={"interior16":(RES/"v57_core_na_handoff_edge_screen_v1/core_na_geometry.json","tasks"),"rho1_exact":(RES/"v57_core_na_direction_boundary_screen_v1/boundary_geometry.json","tasks")}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def iter_objects(path,key):
 marker=("\""+key+"\":").encode()
 with path.open("rb") as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
  pos=mm.find(marker)
  if pos<0:raise KeyError(key)
  pos+=len(marker)
  while pos<len(mm) and mm[pos] in b" \r\n\t":pos+=1
  if mm[pos]!=91:raise ValueError("not array")
  pos+=1;dec=json.JSONDecoder()
  while pos<len(mm):
   while pos<len(mm) and mm[pos] in b" \r\n\t,":pos+=1
   if mm[pos]==93:break
   if mm[pos]!=123:raise ValueError(f"expected object at {pos}")
   start=pos;depth=0;instr=False;esc=False
   while pos<len(mm):
    c=mm[pos]
    if instr:
     if esc:esc=False
     elif c==92:esc=True
     elif c==34:instr=False
    else:
     if c==34:instr=True
     elif c==123:depth+=1
     elif c==125:
      depth-=1
      if depth==0:
       pos+=1; yield dec.raw_decode(mm[start:pos].decode("utf-8"))[0];break
    pos+=1
   else:raise ValueError("unterminated object")
def gkey(r):return (int(r["fiber"]),float(r["wavelength_nm"]),r["role"],r["source_mode"],float(r["na"]))
def summarize_screen(label,path,taskskey,gaps):
 target={gkey(r):r for r in gaps}; found={k:{} for k in target}
 for r in iter_objects(path,taskskey):
  k=(int(r["fiber"]),float(r["wavelength_nm"]),r["role"],r["source_mode"],float(r["na"]))
  if k in found and r.get("assigned_schedule_order",False):found[k][int(r["order"])]=r
 out=[]
 for k,base in sorted(target.items()):
  om=found[k]; orders=sorted(om); dirs_by_node={}; firstloss=collections.Counter();states=collections.Counter();order_acc={}; margins=[]
  for m,r in om.items():
   acc=0;tot=0
   for nr in r.get("node_results",[]):
    n=int(nr["node"]); dmap=dirs_by_node.setdefault(n,{})
    for dr in nr.get("direction_results",[]):
     d=dr.get("direction_index",dr.get("direction",{}).get("label","unknown")); st=dr.get("state"); dmap.setdefault(str(d),{})[m]=st
     states[st]+=1;firstloss[str(dr.get("first_loss","none"))]+=1
     if st=="in_array":acc+=1
     tot+=1
     if dr.get("edge_margin_px") is not None:margins.append(float(dr["edge_margin_px"]))
   order_acc[str(m)]={"accept_fraction":(acc/tot if tot else None),"accepted":acc,"total":tot}
  misses=[]
  for n,dm in sorted(dirs_by_node.items()):
   for d,ms in sorted(dm.items(),key=lambda z:str(z[0])):
    if not any(v=="in_array" for v in ms.values()):misses.append({"node":n,"direction":d,"states_by_order":{str(m):ms.get(m,"no_candidate_task") for m in orders}})
  out.append({"fiber":k[0],"wavelength_nm":k[1],"role":k[2],"source_mode":k[3],"na":k[4],"candidate_orders":orders,"union_fraction":base.get("joint_union_fraction"),"per_order":order_acc,"total_ray_state_counts":dict(states),"first_loss_counts":dict(firstloss),"minimum_tested_margin_px":min(margins) if margins else None,"missing_node_direction_count":len(misses),"missing_node_directions":misses})
 return {"union_gap_count":len(target),"found_gap_task_groups":sum(bool(found[k]) for k in target),"records":out,"input_sha256":sha(path)}
def main():
 old=json.loads(BASE.read_text(encoding="utf-8")); result={"status":"STREAMED_GAP_TASK_AUDIT","source_manifest_sha256":sha(BASE)}
 for lab,(p,k) in SPECS.items():result[lab]=summarize_screen(lab,p,k,old[lab]["records"])
 a={ (r["fiber"],r["wavelength_nm"],r["role"],r["source_mode"],r["na"]) for r in result["interior16"]["records"]};b={(r["fiber"],r["wavelength_nm"],r["role"],r["source_mode"],r["na"]) for r in result["rho1_exact"]["records"]};result["comparison"]={"same_keys":len(a&b),"interior_only":len(a-b),"rho1_only":len(b-a)}
 p=OUT/"gap_details.json";p.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8");print(json.dumps({"output":str(p),"sha256":sha(p),"interior_groups":result['interior16']['found_gap_task_groups'],"rho1_groups":result['rho1_exact']['found_gap_task_groups'],"comparison":result['comparison']},ensure_ascii=False))
if __name__=="__main__":main()
