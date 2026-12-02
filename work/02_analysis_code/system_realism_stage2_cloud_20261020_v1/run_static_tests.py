"""Persist pure-local metadata tests and their exact source hashes."""
import datetime as dt
import platform
import subprocess
import sys
import cloud_ops as ops

if __name__=='__main__':
    target=ops.OUT/('static_tests_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    target.mkdir()
    result=subprocess.run([sys.executable,str(ops.HERE/'test_cloud_static.py')],capture_output=True)
    (target/'stdout.txt').write_bytes(result.stdout);(target/'stderr.txt').write_bytes(result.stderr)
    ops.save(target/'report.json',dict(passed=result.returncode==0,returncode=result.returncode,
             python=sys.version,platform=platform.platform(),network_calls=0,numerical_model_calls=0,
             sources={p.name:ops.sha(p) for p in ops.HERE.iterdir() if p.is_file()}))
    print(target);print(result.stderr.decode(errors='replace'))
    raise SystemExit(result.returncode)
