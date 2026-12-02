"""Retire only the timed-out own installer, then exact offline Python setup."""
from pathlib import Path
import datetime
import ops
import offline_python


def main():
    records=sorted(ops.OUT.glob('environment_bootstrap_*.json'))
    assert records and ops.read(records[-1])['returncode']=='UNKNOWN_TIMEOUT'
    ops.save(ops.OUT/'environment_recovery_authority.json',dict(
        reason='600s SIGTERM did not finish; local 680s bootstrap timeout; no Python prefix created',
        original_bootstrap_record=str(records[-1]),original_bootstrap_sha256=ops.sha(records[-1]),
        exact_installer_pid=2744964,scope='Only own conda installer; not GPU/other project processes',
        source_sha256=ops.sha(Path(__file__)),timestamp=datetime.datetime.now().astimezone().isoformat()))
    ops.query(f'''set -e
test "$(id -un)" = scxm685
test ! -e {ops.REMOTE}/environment
if test -d /proc/2744964; then
 test "$(ps -p 2744964 -o user= | xargs)" = scxm685
 command=$(tr '\\0' ' ' < /proc/2744964/cmdline)
 printf 'EXACT_TIMED_OUT_INSTALLER %s\\n' "$command"
 case "$command" in
  *"conda create --yes --prefix {ops.REMOTE}/environment python=3.11 pip"*) kill -KILL 2744964;;
  *) printf 'PID identity changed; do not stop anything\\n'; exit 23;;
 esac
fi
sleep 1
if pgrep -u scxm685 -af 'conda create.*system_realism_stage2_scxm685_migration_20261020_v1/environment'; then
 printf 'Installer still active; no overlapping install\\n'; exit 24
fi
''','retire_exact_timed_out_installer',timeout=25)
    offline_python.install()


if __name__=='__main__':main()
