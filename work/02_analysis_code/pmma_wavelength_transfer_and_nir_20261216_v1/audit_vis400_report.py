"""Audit the vis400 report separately from its producer's excluded shared wiki entries."""
from freeze import ROOT, OUT, VIS, DATA, read, digest, save

PATH = ROOT / "wiki/04_Experiments/Sparse_Wavelength_Vis400_600_K8_20261216_v1.md"

if __name__ == "__main__":
    import sys
    phase=sys.argv[1]
    if phase not in ("before","after"):
        raise ValueError(phase)
    path=OUT/"vis400_report_sha256.json"
    published=read(DATA/VIS/"manifest_sha256.json")
    key=PATH.relative_to(ROOT).as_posix()
    entries={k:v for val in published.values() if isinstance(val,dict) for k,v in val.items()}
    entries.update({k:v for k,v in published.items() if isinstance(v,str)})
    measured=digest(PATH)
    if phase=="before":
        if path.exists():
            raise FileExistsError(path)
        report={"relative_path":key,"published":entries[key],"before":measured}
    else:
        report=read(path)
        report["after"]=measured
        report["all_equal"]=report["published"]==report["before"]==measured
        if not report["all_equal"]:
            raise RuntimeError(report)
    save(path,report)
    print(phase,key,measured)

