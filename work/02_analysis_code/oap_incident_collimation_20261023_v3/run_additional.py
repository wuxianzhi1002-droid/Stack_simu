"""Post-exit independent control, preserving production freeze and failed runs."""
import json
from pathlib import Path
import subprocess
from prepare import HERE, OUT, ROOT, REMOTE, SSH, run, sha

run(SSH+[f'cd {REMOTE} && test "$(cat exit_code.txt)" = 0 && '
         'cat started.txt finished.txt; pgrep -af "python.*diagnostic.py" || true'], 'before_additional_01')
launch = (HERE/'launch.sh').read_text(encoding='utf-8')
launch = launch.replace('started.txt', 'additional_started.txt').replace('finished.txt', 'additional_finished.txt')
launch = launch.replace('exit_code.txt', 'additional_exit_code.txt')
launch = launch.replace('code/diagnostic.py', 'code/additional_checks.py')
launch = launch.replace('3400', '120').replace('stdout.log', 'additional.stdout.log').replace('stderr.log', 'additional.stderr.log')
(OUT/'additional_launch.sh').write_text(launch, encoding='utf-8', newline='\n')
run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
     str(HERE/'additional_checks.py'), str(OUT/'additional_launch.sh'),
     'GPU-cloud4090:'+REMOTE+'/code/'], 'additional_upload_01', 60)
command = f'''cd {REMOTE} || exit 1
test "$(sha256sum code/additional_checks.py | cut -d' ' -f1)" = {sha(HERE/'additional_checks.py')} || exit 2
test "$(sha256sum code/additional_launch.sh | cut -d' ' -f1)" = {sha(OUT/'additional_launch.sh')} || exit 3
test ! -e additional_started.txt || exit 4
bash code/additional_launch.sh
cat additional_exit_code.txt additional.stdout.log additional.stderr.log
'''
run(SSH+[command], 'additional_run_01', 30)
run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
     'GPU-cloud4090:'+REMOTE+'/additional_checks.json', str(OUT/'additional_checks.json')], 'additional_collect_01', 30)
# Preserve failed v2 actual GPU startup error; read-only retrieval, no retry.
failed = OUT/'failed_v2'
failed.mkdir(exist_ok=False)
for name in ('environment.json',):
    run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
         'GPU-cloud4090:/mnt/stack_simu_data/STACK_simu/oap_incident_collimation_20261023_v2/output/'+name,
         str(failed/name)], 'failed_v2_'+name.replace('.', '_'), 30)
for name in ('stderr.log', 'stdout.log', 'exit_code.txt', 'failure.txt', 'started.txt', 'finished.txt', 'launch_receipt.txt'):
    run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
         'GPU-cloud4090:/mnt/stack_simu_data/STACK_simu/oap_incident_collimation_20261023_v2/'+name,
         str(failed/name)], 'failed_v2_'+name.replace('.', '_'), 30)
