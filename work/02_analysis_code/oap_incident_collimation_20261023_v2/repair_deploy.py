"""Complete unlaunched v2 input-directory creation, then record one launch PID.

v2 archive has no binary input members, so tar did not create inputs/. No
scientific code change; both prior deployment error receipts remain intact.
"""
import json
from prepare import OUT, REMOTE, SSH, run

records = json.loads((OUT/'input_manifest.json').read_text(encoding='utf-8'))
links = []
for row in records:
    name = row['name']
    base = ('/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data'
            if name.startswith('field_') else
            '/mnt/stack_simu_data/STACK_simu/oap_incident_collimation_20261023_v1/inputs')
    links.append(f'ln -s {base}/{name} inputs/{name}')
run(SSH+[f'cd {REMOTE} && test ! -e started.txt && test ! -d inputs && mkdir inputs && '
         +' && '.join(links)+' && sha256sum -c code.sha256 && sha256sum -c inputs.sha256'], 'repair_directory_verify_01')
command = f'''cd {REMOTE} || exit 1
test ! -e started.txt && test ! -e launch_receipt.txt || exit 2
nohup bash code/launch.sh > launch.stdout 2> launch.stderr < /dev/null &
task_pid=$!
printf '%s\n' "$task_pid" > launch_receipt.txt
cat launch_receipt.txt
'''
run(SSH+[command], 'launch_pid_01')
