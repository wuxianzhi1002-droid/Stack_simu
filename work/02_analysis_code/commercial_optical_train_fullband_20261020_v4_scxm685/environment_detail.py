"""Inspect only this version's installer chain and pip metadata; read-only."""
from build import REMOTE
from preflight import query

if __name__ == '__main__':
    query(f'''test "$(whoami)" = scxm685
date -Is
cd {REMOTE} || exit 2
ps -p 2776448,2777575,2778220,2778387 -o pid,ppid,comm,etime,stat,wchan:25,args
for item in .venv_gpu/lib/python3.12/site-packages/pip .venv_gpu/lib/python3.12/site-packages/pip-25.0.1.dist-info .venv_gpu/bin/pip ENVIRONMENT_READY; do
    if test -e "$item"; then stat -c '%s %y %n' "$item"; fi
done
''', 'environment_detail')
