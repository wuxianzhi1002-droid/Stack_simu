"""Inspect or recover a bounded input unpack; never submit or touch science code."""
import argparse
from build import REMOTE
from preflight import query

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('inspect', 'recover', 'verify'))
    args = parser.parse_args()
    if args.action == 'inspect':
        query(f'''test "$(whoami)" = scxm685
date -Is
cd {REMOTE} || exit 2
for item in data/field_199.000000.npz data/field_400.000000.npz data/field_601.000000.npz full_input_01.sha256; do
    if test -e "$item"; then stat -c '%s %y %n' "$item"; fi
done
ps -u scxm685 -o pid,ppid,comm,etime,args | awk '$3 == "tar" {{print}}'
''', 'full_input_unpack_progress')
    elif args.action == 'verify':
        query(f'cd {REMOTE} && sha256sum -c full_input_01.sha256', 'full_inputs_reconciled_hashes', 180)
    else:
        query(f'''set -e
test "$(whoami)" = scxm685
cd {REMOTE}
if pgrep -u scxm685 -f '^tar -xf full_inputs_01.tar$' >/dev/null; then
    echo 'Original unpack still active; no overlapping extraction' >&2
    exit 75
fi
test ! -e batch_submit_001_receipt.txt
echo 'RECOVER_UNPACK_BEGIN'
timeout 540s tar -xf full_inputs_01.tar
echo 'RECOVER_UNPACK_END'
sha256sum -c full_input_01.sha256
''', 'full_inputs_unpack_recovery', 600)
