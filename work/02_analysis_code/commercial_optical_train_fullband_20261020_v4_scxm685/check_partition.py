"""Validate the skill's literal gpu partition without creating a job."""
from preflight import query

if __name__ == '__main__':
    query('''set -e
source /etc/profile
test "$(whoami)" = scxm685
date -Is
type -a sinfo
timeout 10s scontrol show partition
timeout 10s sacctmgr -nP show assoc where user=scxm685 format=Cluster,Account,User,Partition,QOS,DefaultQOS,MaxSubmitJobs
set +e
timeout 15s sbatch --test-only --partition=gpu --account=scxm685 --gres=gpu:1 --cpus-per-task=8 --time=01:00:00 --job-name=commercial-v4-access-only --wrap='true'
check_rc=$?
echo "GPU_TEST_ONLY_RETURN_CODE=$check_rc"
exit "$check_rc"
''', 'literal_gpu_test_only', 60)
