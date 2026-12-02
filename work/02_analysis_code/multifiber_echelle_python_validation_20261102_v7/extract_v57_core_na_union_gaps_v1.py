from pathlib import Path
import json,hashlib,mmap
ROOT=Path.cwd(); RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
SPECS={"interior16":(RES/"v57_core_na_handoff_edge_screen_v1/core_na_geometry.json","candidate_schedule_joint_union","tasks"),"rho1_exact":(RES/"v57_core_na_direction_boundary_screen_v1/boundary_geometry.json","candidate_schedule_boundary_union","tasks")}
OUT=RES/"v57_core_na_union_gap_audit_v1"; OUT.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def iter_objects(path,key):
    marker=("\""+key+"\":").encode()
    with path.open("rb") as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
        pos=mm.find(marker)
        if pos<0:raise KeyError(key)
        pos+=len(marker)
        while pos<len(mm) and mm[pos] in b" \r\n\t":pos+=1
        if mm[pos]!=ord("["):raise ValueError("target is not array")
        pos+=1; dec=json.JSONDecoder()
        while pos<len(mm):
            while pos<len(mm) and mm[pos] in b" \r\n\t,":pos+=1
            if mm[pos]==ord("]"):break
            if mm[pos]!=ord("{"):raise ValueError(f"expected object at {pos}")
            start=pos;depth=0;instr=False;escape=False
            while pos<len(mm):
                c=mm[pos]
                if instr:
                    if escape:escape=False
                    elif c==ord("\\"):escape=True
                    elif c==ord("\""):instr=False
                else:
                    if c==ord("\""):instr=True
                    elif c==ord("{"):depth+=1
                    elif c==ord("}"):
                        depth-=1
                        if depth==0:
                            pos+=1; raw=mm[start:pos].decode("utf-8");obj,_=dec.raw_decode(raw);yield obj;break
                pos+=1
            else:raise ValueError("unclosed object")
def key_union(x):return (int(x["fiber"]),float(x["wavelength_nm"]),x["role"],x["source_mode"],float(x["na"]))
def main():
    out={}; gapkeys_by_screen={}
    for label,(path,union_key,tasks_key) in SPECS.items():
        gaps={key_union(x):x for x in iter_objects(path,union_key) if not x.get("all_sampled_core_na_directions_in_array",x.get("all_node_boundary_samples_in_array",False))}
        gapkeys_by_screen[label]=gaps
        tasks={}
        for r in iter_objects(path,tasks_key):
            k=(int(r["fiber"]),float(r["wavelength_nm"]),r["role"],r["source_mode"],float(r["na"]))
            if k not in gaps or not r.get("assigned_schedule_order",False):continue
            tasks.setdefault(k,{})[int(r["order"])]=r
        records=[]
        for k,g in sorted(gaps.items()):
            perorder=tasks.get(k,{})
            orders=sorted(perorder)
            bynode={}
            for m,r in perorder.items():
                for nr in r.get("node_results",[]):
                    n=int(nr["node"]);mmapn=bynode.setdefault(n,{})
                    for dr in nr["direction_results"]:
                        d=dr.get("direction_index",dr.get("direction",{}).get("label","unknown"));mmapn.setdefault(str(d),{})[m]=dr.get("state") in ("in_array","in_array")
            missed=[]
            for n,ds in sorted(bynode.items()):
                for d,ms in sorted(ds.items(),key=lambda kv:str(kv[0])):
                    if not any(ms.values()):missed.append({"node":n,"direction":d,"candidate_order_states":{str(m):v.get(m,"missing_task") for m,v in sorted(ds.items())}})
            records.append({"fiber":k[0],"wavelength_nm":k[1],"role":k[2],"source_mode":k[3],"na":k[4],"orders_tested":orders,"joint_union_fraction":g.get("joint_order_union_accept_fraction",g.get("joint_candidate_order_accept_fraction")),"node_count":g.get("nodes"),"missing_sample_count":sum(1 for z in missed),"missing_samples":missed,"per_order_group_accept_fraction":{str(m):perorder[m].get("equal_area_node_direction_accept_fraction",perorder[m].get("sampled_accept_fraction")) for m in orders},"direction_set_n":(next(iter(perorder.values())).get("n_source_direction_rays",next(iter(perorder.values())).get("n_node_direction_samples")) if perorder else None)})
        out[label]={"path":str(path.relative_to(ROOT)),"sha256":sha(path),"union_gap_count":len(gaps),"records":records}
    a=set(gapkeys_by_screen["interior16"]);b=set(gapkeys_by_screen["rho1_exact"]);out["comparison"]={"same_gap_keys":len(a&b),"interior_only":len(a-b),"rho1_only":len(b-a),"matched_gap_keys":[{"fiber":k[0],"wavelength_nm":k[1],"role":k[2],"source_mode":k[3],"na":k[4],"interior_union_fraction":gapkeys_by_screen["interior16"][k].get("joint_order_union_accept_fraction"),"rho1_union_fraction":gapkeys_by_screen["rho1_exact"][k].get("joint_candidate_order_accept_fraction")} for k in sorted(a&b)]}
    p=OUT/"gap_manifest.json";p.write_text(json.dumps(out,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8");print(json.dumps({"output":str(p),"sha256":sha(p),"interior_gaps":out['interior16']['union_gap_count'],"rho1_gaps":out['rho1_exact']['union_gap_count'],"comparison":{k:v for k,v in out['comparison'].items() if k!="matched_gap_keys"}},ensure_ascii=False))
if __name__=="__main__":main()
