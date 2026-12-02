"""Read-only setup diagnostics: never rerun an in-progress installer."""
from build import REMOTE
from preflight import query

if __name__ == '__main__':
    query(f'''test "$(whoami)" = scxm685
date -Is
cd {REMOTE} || exit 2
for item in ENVIRONMENT_STARTED ENVIRONMENT_READY environment.txt .venv_gpu .venv_gpu/bin/python .venv_gpu/bin/pip; do
    if test -e "$item"; then stat -c '%s %y %n' "$item"; fi
done
ps -u scxm685 -o pid,ppid,comm,etimes
df -h .
''', 'environment_progress')
