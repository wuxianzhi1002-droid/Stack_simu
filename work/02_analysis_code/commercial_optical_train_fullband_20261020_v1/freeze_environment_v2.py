"""Windows extended-path copy repair; failed source_freeze_01 remains intact."""
from pathlib import Path
import argparse,sys,traceback
import freeze_environment as engine
original_copy=engine.shutil.copy2
def extended(p):
    value=str(Path(p).resolve());return value if value.startswith('\\\\?\\') else '\\\\?\\'+value
def copy(src,dst,**kw):return original_copy(extended(src),extended(dst),**kw)
engine.shutil.copy2=copy
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    try:sys.exit(engine.main(a.output))
    except Exception:
        if a.output.exists():(a.output/'freeze_failure.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
