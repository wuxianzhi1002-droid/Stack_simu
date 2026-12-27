"""Compare the preserved first outputs, replay products, and actual-input fingerprints."""
from __future__ import annotations

import ast
from collections import Counter
import csv
import math
import os
from pathlib import Path

from replay import ANCHOR_PATH, FIRST, OLD_SEAL, OUT, REPLAY, SNAPSHOT, read, rt

ABS_TOL = 1e-9
REL_TOL = 1e-9


def field(s):
    if not isinstance(s,str):
        return s
    try:
        return float(s)
    except ValueError:
        if s.startswith(("[","{","(")) or s in ("True","False"):
            try:
                return ast.literal_eval(s)
            except (SyntaxError,ValueError):
                pass
        return s


def csv_data(path):
    with path.open(encoding="utf-8",newline="") as stream:
        return [{k:field(v) for k,v in row.items()} for row in csv.DictReader(stream)]


def normalized_json(path):
    data=read(path)
    if path.name.startswith("projection_equivalence_"):
        return {k:v for k,v in data.items() if not k.startswith("time_")}
    return data


class Difference:
    def __init__(self):
        self.maximum=0.
        self.entries=0
        self.failed=0
        self.examples=[]

    def issue(self,key,left,right):
        self.failed+=1
        if len(self.examples)<12:
            self.examples.append([key,str(left)[:200],str(right)[:200]])

    def compare(self,left,right,key=""):
        if isinstance(left,dict) and isinstance(right,dict):
            if left.keys()!=right.keys():
                self.issue(key,sorted(left.keys()-right.keys()),sorted(right.keys()-left.keys()))
            for name in left.keys() & right.keys():
                self.compare(left[name],right[name],f"{key}.{name}")
        elif isinstance(left,(tuple,list)) and isinstance(right,(tuple,list)):
            if len(left)!=len(right):
                self.issue(key,len(left),len(right))
            for i,(a,b) in enumerate(zip(left,right)):
                self.compare(a,b,f"{key}[{i}]")
        elif isinstance(left,(int,float)) and not isinstance(left,bool) and isinstance(right,(int,float)) and not isinstance(right,bool):
            self.entries+=1
            if isinstance(left,float) and isinstance(right,float) and math.isnan(left) and math.isnan(right):
                return
            if left!=right:
                if math.isfinite(left) and math.isfinite(right):
                    self.maximum=max(self.maximum,abs(left-right))
                if not math.isclose(left,right,rel_tol=REL_TOL,abs_tol=ABS_TOL):
                    self.issue(key,left,right)
        elif left!=right:
            self.issue(key,left,right)

    def result(self):
        return {"numeric_scalar_count":self.entries,"max_absolute_scalar_difference":self.maximum,
                "differences_beyond_tolerance":self.failed,"examples":self.examples}


def compare_npz(first,second):
    import numpy as np
    result={}
    with np.load(first,allow_pickle=False) as a,np.load(second,allow_pickle=False) as b:
        for k in sorted(set(a.files)|set(b.files)):
            if k not in a.files or k not in b.files:
                result[k]={"match":False,"missing":True}
                continue
            x,y=a[k],b[k]
            row={"shape":list(x.shape),"dtype":str(x.dtype)}
            same_shape=x.shape==y.shape and x.dtype==y.dtype
            numeric=x.dtype.kind in "fc"
            row["match"]=same_shape and (bool(np.allclose(x,y,rtol=REL_TOL,atol=ABS_TOL,equal_nan=True))
                                          if numeric else bool(np.array_equal(x,y)))
            if same_shape and numeric:
                diff=abs(x-y)
                row["max_abs"]=float(np.nanmax(diff,initial=0.))
            result[k]=row
    return result


def compare_artifacts():
    result={}
    for p in sorted(REPLAY.rglob("*")):
        if not p.is_file():
            continue
        ref=FIRST/p.relative_to(REPLAY)
        k=p.relative_to(REPLAY).as_posix()
        if not ref.is_file():
            result[k]={"status":"new"}
            continue
        result[k]={"bytes_equal":rt.digest(ref)==rt.digest(p)}
        if result[k]["bytes_equal"]:
            result[k]["status"]="identical"
            continue
        if p.suffix==".npz":
            result[k]["arrays"]=arrays=compare_npz(ref,p)
            result[k]["status"]="equivalent" if all(v["match"] for v in arrays.values()) else "different"
        elif p.suffix in (".csv",".json"):
            method=csv_data if p.suffix==".csv" else normalized_json
            diff=Difference()
            diff.compare(method(ref),method(p))
            result[k].update(diff.result(),status="equivalent" if not diff.failed else "different")
        elif p.suffix==".png":
            from PIL import Image,ImageChops
            with Image.open(ref) as a,Image.open(p) as b:
                a.load()
                b.load()
                same=(a.size==b.size and a.info.get("dpi")==b.info.get("dpi")
                      and ImageChops.difference(a.convert("RGB"),b.convert("RGB")).getbbox() is None)
                result[k].update(status="equivalent" if same else "different",size_px=b.size,dpi=b.info.get("dpi"))
        else:
            result[k]["status"]="text_changed"
    return result


def normalized(path):
    return os.path.normcase(str(Path(path)))


def compare_inputs(pre):
    first_lock=read(FIRST/"runtime_environment_lock.json")
    direct=rt.inventory(rt.FROZEN)
    assert direct==first_lock["before"]==first_lock["after"]
    anchors=read(ANCHOR_PATH)
    old_unanchored=set(anchors["first_v2_without_known_historical_anchor"])
    snapshots={**pre["files"],**read(OUT/"windows_native_before.json")["files"]}
    folded={normalized(k):v for k,v in snapshots.items()}
    phases={}
    actual={}
    changed_between={}
    for path in sorted((OUT/"reads").glob("*.json")):
        r=read(path)
        files=r["reads_mapped_or_imported"]
        for k,v in files.items():
            if k in actual and actual[k]!=v:
                changed_between[k]=[actual[k],v]
            actual[k]=v
        vals={normalized(k) for k in files}
        unanchored=len(vals & {normalized(x) for x in old_unanchored})
        phases[path.stem]={"entry":r["argv"],"record_count":len(files),"old_unanchored_seen":unanchored,
                          "status":r["status"],"utc_start":r["utc_start"],"utc_end":r["utc_end"]}
    before_deps={k:folded[normalized(k)] for k in actual if normalized(k) in folded}
    absent=sorted(set(actual)-set(before_deps))
    current=rt.inventory(rt.ROOT / k for k in actual)
    mismatch={k:{"before":before_deps.get(k),"during":actual.get(k),"after":current.get(k)}
              for k in actual if k in before_deps and (before_deps[k]!=actual[k] or actual[k]!=current[k])}
    anchor_current=rt.inventory(rt.ROOT/k for k in anchors["files"])
    anchor_report={k:anchor_current[k]==v["current_bytes_and_sha256"] for k,v in anchors["files"].items()}
    raw={k:{"before":before_deps.get(k),"during":actual[k],"after":current[k]} for k in actual}
    out={"phases":phases,"actual":raw,"absent_from_pre_snapshot":absent,"differences":mismatch,
         "changed_between_phases":changed_between,"target_unanchored_180_seen":sorted(old_unanchored & set(actual)),
         "target_unanchored_180_unseen":sorted(old_unanchored-set(actual)),
         "target_unanchored_180_all_pre_and_after":rt.inventory(rt.ROOT / k for k in sorted(old_unanchored)),
         "historical_anchors_current_match":anchor_report,"initial_frozen_match_count":len(direct)}
    assert all(folded[normalized(k)]==v for k,v in out["target_unanchored_180_all_pre_and_after"].items())
    if absent:
        out["absent_from_pre_snapshot_windows_count"]=sum(normalized(x).startswith(normalized(os.environ["WINDIR"])) for x in absent)
    return out


def main():
    assert rt.digest(FIRST/"manifest_sha256.json")==OLD_SEAL
    old=read(FIRST/"manifest_sha256.json")["files"]
    assert rt.inventory(rt.ROOT / k for k in old)==old
    pre=read(SNAPSHOT)
    began=rt.utc()
    inputs=compare_inputs(pre)
    computed=compare_artifacts()
    old_expected={k.removeprefix(rt.key(FIRST)+"/") for k in old if k.startswith(rt.key(FIRST)+"/")
                  and not any(s in k for s in ("execution_logs","audit_summary","runtime_environment_lock","runtime_dependencies"))}
    output_counts=Counter(x["status"] for x in computed.values())
    missing=sorted(old_expected-computed.keys())
    n_match=sum(x["before"]==x["during"]==x["after"] for x in inputs["actual"].values())
    result={"utc_start":began,"utc_end":rt.utc(),"primary_pre_sha256":rt.digest(SNAPSHOT),
            "supplementary_pre_sha256":rt.digest(OUT/"windows_native_before.json"),
            "actual_match_count":n_match,"path_count":len(inputs["actual"]),
            "initial_frozen_match_count":inputs["initial_frozen_match_count"],
            "old_manifest_unchanged":True,"compare_tolerance":{"abs":ABS_TOL,"rel":REL_TOL},
            "artifact_counts":dict(output_counts),"replay_artifacts":computed,"missing_first_outputs":missing,**inputs}
    rt.write_json(OUT/"replay_after.json",result,mode="x")
    print("INPUT",n_match,len(inputs["actual"]),"ABSENT",inputs["absent_from_pre_snapshot"])
    print("REPLAY ARTIFACTS",dict(output_counts),"FIELDS EXCEEDING TOLERANCE",
          [k for k,v in computed.items() if v["status"]=="different"])

if __name__=="__main__":
    main()
