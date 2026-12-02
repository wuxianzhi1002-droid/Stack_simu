"""Read the site-maintained four-partition cache; survive its truncate/write.

This is not a numerical workload and does not submit anything. Directly reads
the same file printed by the actual /usr/bin/sinfo wrapper inspected this run.
"""
import re,time
from pathlib import Path
if __name__=='__main__':
    path=Path('/data/apps/sinfo/sinfo.log');start=time.monotonic()
    while time.monotonic()-start<15:
        raw=path.read_text(encoding='utf-8');stamp=path.stat().st_mtime;now=time.time()
        rows={m.group(1) for line in raw.splitlines() if (m:=re.fullmatch(r'\s*(gpu_5090|hp_5090|gpu_4090|hp_4090)\s+(\d+)\s+(\d+)\s*',line))}
        if len(rows)==4 and -2<now-stamp<180:
            print(raw,flush=True);print(f'CAPACITY_AGE_SECONDS={now-stamp:.6f}',flush=True);break
        time.sleep(.5)
    else:raise SystemExit('Four-row recent capacity cache unavailable; UNKNOWN')
