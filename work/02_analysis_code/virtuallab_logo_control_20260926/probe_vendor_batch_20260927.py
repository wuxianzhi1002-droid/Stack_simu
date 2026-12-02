"""Run the GUI-exported VirtualLab batch command once, preserving evidence.

Only processes launched for this run are stopped on timeout. Existing GUI sessions
are not modified. The vendor-generated files remain untouched.
"""
from pathlib import Path
from datetime import datetime
import hashlib
import json
import os
import subprocess
import time
import psutil

ROOT = Path(__file__).resolve().parent
OFFICIAL = Path(r"C:\Users\wuxianzhi\Documents\VirtualLab_batch_diagnostic_20260927\official_export")
INSTALL = Path(r"C:\Program Files\Wyrowski Photonics\VirtualLab Fusion (7.5.0) Trial")
EXCEPTION = Path(r"C:\ProgramData\Wyrowski Photonics\VirtualLab Fusion\Exception.log")
TIMEOUT = 100.0

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def vlf_pids():
    return {p.pid for p in psutil.process_iter(['name']) if (p.info['name'] or '').lower() == 'virtuallab.exe'}

def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')

def main():
    bat = OFFICIAL / 'sample_batch.bat'
    system = OFFICIAL / 'system.os'
    xml = OFFICIAL / 'parameters.xml'
    for path in (bat, system, xml, INSTALL / 'VirtualLab.exe'):
        if not path.is_file(): raise FileNotFoundError(path)
    command_text = bat.read_text(encoding='utf-8-sig')
    if '-engine 2 -subfolder' not in command_text or '-parameters' not in command_text:
        raise ValueError('Unexpected vendor batch command')
    stamp = datetime.now().strftime('%Y%m%dT%H%M%S')
    out = ROOT / 'runs' / (stamp + '_vendor_batch')
    out.mkdir(parents=True, exist_ok=False)
    baseline = vlf_pids()
    original = Path(r'D:\Users\wuxianzhi\Desktop\test.os')
    report = {'status':'starting', 'start':datetime.now().isoformat(), 'official_dir':str(OFFICIAL),
              'batch_sha256':digest(bat), 'system_sha256':digest(system),
              'original_sha256':digest(original), 'parameters_sha256':digest(xml),
              'preexisting_vlf_pids':sorted(baseline), 'timeout_seconds':TIMEOUT}
    save(out/'result.json', report)
    exception_before = EXCEPTION.read_bytes() if EXCEPTION.exists() else b''
    environment = os.environ.copy()
    environment['VirtualLab_AppDir'] = str(INSTALL)
    with (out/'stdout.log').open('wb') as log:
        proc = subprocess.Popen(['cmd.exe','/d','/c',str(bat)], cwd=str(OFFICIAL),
                                env=environment, stdout=log, stderr=subprocess.STDOUT)
        report['cmd_pid'] = proc.pid
        save(out/'result.json', report)
        deadline = time.monotonic() + TIMEOUT
        while proc.poll() is None and time.monotonic() < deadline:
            current = vlf_pids() - baseline
            report['new_vlf_pids'] = sorted(current)
            report['elapsed_seconds'] = round(TIMEOUT - (deadline - time.monotonic()), 2)
            save(out/'result.json', report)
            print(f"elapsed={report['elapsed_seconds']} new_vlf_pids={sorted(current)}", flush=True)
            time.sleep(5)
        if proc.poll() is None:
            report['status'] = 'timeout'
            current = vlf_pids() - baseline
            for pid in sorted(current):
                try: psutil.Process(pid).terminate()
                except psutil.NoSuchProcess: pass
            try: proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.terminate()
                try: proc.wait(timeout=5)
                except subprocess.TimeoutExpired: pass
        else:
            report['status'] = 'exited'
        report['returncode'] = proc.poll()
    report['end'] = datetime.now().isoformat()
    report['output_files'] = [{'name':p.name,'size':p.stat().st_size} for p in OFFICIAL.iterdir() if p.is_file()]
    exception_after = EXCEPTION.read_bytes() if EXCEPTION.exists() else b''
    if exception_after.startswith(exception_before) and len(exception_after)>len(exception_before):
        (out/'vendor_exception_delta.log').write_bytes(exception_after[len(exception_before):])
        report['vendor_exception_delta_bytes'] = len(exception_after)-len(exception_before)
    else:
        report['vendor_exception_delta_bytes'] = None
    save(out/'result.json', report)
    print(json.dumps({'result':str(out/'result.json'),'status':report['status'],'returncode':report['returncode']},ensure_ascii=False),flush=True)

if __name__ == '__main__':
    main()
