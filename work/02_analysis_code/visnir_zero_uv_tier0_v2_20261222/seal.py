"""Role capsule, frozen-input snapshots and tamper checks."""
from public import *
import hashlib
import json
import platform
import scipy

ROLE_CODE=("public.py","seal.py","observer.py","calibrated.py","solver.py","scorer.py")
FIT=OUT/"fits"
OBS=OUT/"observations"
PRIVATE=OUT/"scoring_only"
OLD_REVIEW_SHA="1a3077a3e74e054fcacccb0807405c1dee0b624ec9d3dc88b501a937fb62f5f1"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def stable(data):
    return json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")


def file_match(path,expected):
    if file_sha256(path)!=expected:
        raise ValueError(f"SHA-256 mismatch: {path.name}")


def audit_historical():
    summary={}
    seeds={}
    for key,folder in (("old",OLD_OUT),("a_v1",V1_OUT)):
        path=folder/"manifest_sha256.json"
        file_match(path,SCIENTIFIC_REFERENCE[key])
        rows=read_json(path)["files"]
        for n,h in rows.items():
            file_match(ROOT/n,h)
        summary[key]={"count":len(rows),"manifest":file_sha256(path)}
        seeds.update(rows)
        seeds[path.relative_to(ROOT).as_posix()]=file_sha256(path)
    parent=read_json(V1_OUT/"scientific_frozen_inputs.json")["before"]["scientific"]
    for rel,h in parent.items():
        file_match(ROOT/rel,h)
    seeds.update(parent)
    # The V1 code/data/reports are immutable historical evidence even when not solver-readable.
    return summary,seeds


def snapshot(which):
    OUT.mkdir(exist_ok=True)
    audit,scientific=audit_historical()
    data=dict(scientific=scientific,shared={k:file_sha256(ROOT/k) for k in REGISTRY},
              review_attachment_sha256=file_sha256(ATTACHMENT), historical=audit)
    p=OUT/"scientific_frozen_inputs.json"
    if which=="before":
        if p.exists():
            p0=read_json(p)["before"]
            if p0["scientific"]!=data["scientific"] or p0["review_attachment_sha256"]!=data["review_attachment_sha256"]:
                raise ValueError("Frozen science differs")
            return
        atomic_json(p,dict(before=data))
    else:
        result=read_json(p)
        baseline=result["before"]
        result.update(after=data,scientific_match=data["scientific"]==baseline["scientific"],
                      shared_match=data["shared"]==baseline["shared"],
                      review_match=data["review_attachment_sha256"]==baseline["review_attachment_sha256"])
        assert result["scientific_match"] and result["review_match"]
        atomic_json(p,result)


def environment():
    import contextlib
    import io
    conf=io.StringIO()
    with contextlib.redirect_stdout(conf):
        np.show_config()
    return dict(python=sys.version,os=platform.platform(),numpy=np.__version__,scipy=scipy.__version__,
                blas_config=conf.getvalue(), pycache=sys.dont_write_bytecode,
                threads={k:os.environ[k] for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS",
                                                       "BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS")})


def capsule():
    frozen=read_json(OUT/"scientific_frozen_inputs.json")["before"]
    identity=dict(code={name:file_sha256(HERE/name) for name in ROLE_CODE},environment=environment(),
                  frozen_science_sha256=sha(stable(frozen["scientific"])),
                  review_attachment_sha256=frozen["review_attachment_sha256"])
    identity["run_id"]=sha(stable(identity))
    dest=OUT/"capsule_public.json"
    if dest.exists() and read_json(dest)!=identity:
        raise ValueError("Public capsule changed; use a new output version")
    atomic_json(dest,identity)
    return identity


def checked_seals():
    identity=read_json(OUT/"capsule_public.json")
    present={name:file_sha256(HERE/name) for name in ROLE_CODE}
    if identity["code"]!=present or identity["environment"]!=environment():
        raise ValueError("Code or environment does not match capsule")
    frozen=read_json(OUT/"scientific_frozen_inputs.json")["before"]
    if sha(stable(frozen["scientific"]))!=identity["frozen_science_sha256"]:
        raise ValueError("Scientific digest mismatch")
    for rel,h in frozen["scientific"].items():
        file_match(ROOT/rel,h)
    q=read_json(OUT/"observation_seal.json")
    assert q["capsule_sha256"]==file_sha256(OUT/"capsule_public.json")
    if "observer_run_id" in q:
        io=OUT/"capsule_public_observer.json"; so=OUT/"observation_seal_observer.json"
        file_match(io,q["observer_initial_capsule_sha256"])
        file_match(so,q["observer_initial_seal_sha256"])
        witness=read_json(io); orig=read_json(so)
        assert witness["run_id"]==q["observer_run_id"] and orig["capsule_sha256"]==file_sha256(io)
        assert witness["code"]["observer.py"]==identity["code"]["observer.py"]
        assert all(orig[k]==q[k] for k in ("records","plan_sha256","calibration_sha256","truth_commitment_sha256"))
    file_match(OUT/"plan_public.json",q["plan_sha256"])
    file_match(OUT/"calibration_public.json",q["calibration_sha256"])
    for key, row in q["records"].items():
        file_match(OBS/f"{key}.npz",row["npz"])
    for k,row in q["records"].items():
        file_match(OBS/f"{k}.json",row["diagnostic"])
    f=read_json(FIT/"fit_seal.json")
    file_match(FIT/"isolation_probe.json",f["policy_probe_sha256"])
    file_match(OUT/"observation_seal.json",f["observation_seal_sha256"])
    assert q["records"].keys()==f["fits"].keys()==read_json(OUT/"plan_public.json").keys()
    for key,h in f["fits"].items():
        path=FIT/f"{key}.json"
        file_match(path,h)
        expected=dict(obs=q["records"][key]["npz"],capsule=q["capsule_sha256"],plan=q["plan_sha256"],calibration=q["calibration_sha256"])
        assert read_json(path)["inputs"]==expected
    return q,f


if __name__=="__main__":
    snapshot(sys.argv[1])
