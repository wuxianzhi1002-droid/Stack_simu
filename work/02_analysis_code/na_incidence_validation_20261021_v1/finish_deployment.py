"""First deployment failed BEFORE upload: data-root owned by root. No science change."""
import subprocess
from cloud_ops import HERE, OUT, REMOTE, OLD, query, transport, digest, record

query('create_scoped_directory', 'set -e\ntest ! -e '+REMOTE+'\n'
    'test "$(findmnt -no UUID -T /mnt/stack_simu_data)" = f6a39a1f-2c71-43c1-af42-23c865183f5d\n'
    'sudo -n mkdir '+REMOTE+'\nsudo -n chown ubuntu:ubuntu '+REMOTE+'\n')
archive = OUT/'bundle.tar.gz'
command = transport.ssh()+['set -e; set -C; cat > '+REMOTE+'/bundle.tar.gz']
with archive.open('rb') as stream:
    result = subprocess.run(command, stdin=stream, capture_output=True, timeout=120)
record(OUT/'upload_after_permission_repair.json', dict(command=command,
    sha256=digest(archive), returncode=result.returncode, stderr=result.stderr.decode(errors='replace')))
assert result.returncode == 0
query('unpack', 'set -e\ncd '+REMOTE+'\nprintf "%s  %s\\n" '+digest(archive)+' bundle.tar.gz | sha256sum -c -\n'
    'tar -xzf bundle.tar.gz\n'+OLD+'/environment/bin/python - <<\'PY\'\n'
    'import json,hashlib,pathlib\np=pathlib.Path(".")\nm=json.loads((p/"manifest.json").read_text())\n'
    'assert all(hashlib.sha256((p/k).read_bytes()).hexdigest()==v for k,v in m.items())\nprint("ALL_FILES_VERIFIED",len(m))\nPY\n')
