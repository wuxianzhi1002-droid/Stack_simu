"""Preserved-copy repair of stalled GNU tar metadata, never a second live unpack."""
from pathlib import Path
import datetime as dt
import json
import subprocess
import ops
import run_node_v3


def main():
    assert not run_node_v3.RECEIPT.exists()
    command=['powershell','-NoProfile','-Command',
        "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -like '*system_realism_stage2_scxm685_migration_20261020_v1/finish_deployment_v4.py*' } | Select-Object ProcessId,CommandLine | ConvertTo-Json -Compress"]
    result=subprocess.run(command,capture_output=True,timeout=20,check=True)
    old=json.loads(result.stdout.decode('utf-8-sig')) if result.stdout.strip() else None
    assert not isinstance(old,list),'Multiple local waiters: investigate'
    ops.save(ops.OUT/'deployment_fast_v5_authority.json',dict(
        local_waiter=old,source_sha256=ops.sha(Path(__file__)),no_gpu_cancellation=True,
        original_deployment_started='2026-10-20T16:34:19.562170+08:00',
        deadline='2026-10-20T17:34:19.562170+08:00'))
    if old:
        assert 'finish_deployment_v4.py' in old['CommandLine']
        subprocess.run(['powershell','-NoProfile','-Command','Stop-Process -Id '+str(int(old['ProcessId']))],check=True,timeout=15)
    ops.query(f'''set -e
test "$(id -un)" = scxm685
test ! -f {ops.REMOTE}/PACKAGE_READY
if test -d /proc/3428191; then
 test "$(ps -p 3428191 -o user= | xargs)" = scxm685
 test "$(readlink /proc/3428191/cwd)" = {ops.REMOTE}
 command=$(tr '\\0' ' ' < /proc/3428191/cmdline)
 case "$command" in
  "tar -xzf bundle.tar.gz --keep-old-files "*) kill -TERM 3428191;;
  *) echo 'Tar identity changed'; exit 23;;
 esac
fi
sleep 1
if test -d /proc/3428191; then
 state=$(ps -p 3428191 -o stat=)
 case "$state" in Z*) true;; *) echo 'Original tar still active'; exit 24;; esac
fi
mkdir -p {ops.REMOTE}/code
''','retire_exact_stalled_tar',timeout=30)
    base=ops.read(ops.OUT/'bundle_manifest.json')
    files={**base['files'],'package_hashes.sha256':ops.sha(ops.OUT/'payload/package_hashes.sha256')}
    manifest=ops.OUT/'deployment_expected_v5.json'
    ops.save(manifest,dict(files=files,bundle_sha256=base['bundle_sha256'],
        bundle_manifest_sha256=ops.sha(ops.OUT/'bundle_manifest.json')))
    ops.upload_file(manifest,ops.REMOTE+'/deployment_expected_v5.json','repair_manifest_upload')
    source=ops.HERE/'repair_archive_v5.py'
    ops.upload_file(source,ops.REMOTE+'/code/repair_archive_v5.py','repair_metadata_helper_upload')
    deadline=dt.datetime.fromisoformat('2026-10-20T17:34:19.562170+08:00').timestamp()
    remaining=deadline-dt.datetime.now().timestamp()
    assert remaining>0,'Do not reset original deployment waiting deadline'
    ops.query(f'''set -e
cd {ops.REMOTE}
printf '%s  code/repair_archive_v5.py\\n' '{ops.sha(source)}' | sha256sum -c -
timeout -k 10s {int(min(remaining,600))}s /usr/bin/python3 code/repair_archive_v5.py --root {ops.REMOTE} --manifest-sha {ops.sha(manifest)}
''','validated_data_only_extraction_v5',timeout=min(remaining,630))
    run_node_v3.deploy()


if __name__=='__main__':main()
