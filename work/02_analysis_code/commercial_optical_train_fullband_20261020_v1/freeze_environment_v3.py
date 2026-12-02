"""Extend readback paths as well as copy paths; retain both earlier failures."""
import argparse,hashlib,sys,traceback
from pathlib import Path
import freeze_environment_v2 as previous
engine=previous.engine
engine.sha=lambda p:hashlib.sha256(Path(previous.extended(p)).read_bytes()).hexdigest()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    try:sys.exit(engine.main(a.output))
    except Exception:
        if a.output.exists():(a.output/'freeze_failure.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
