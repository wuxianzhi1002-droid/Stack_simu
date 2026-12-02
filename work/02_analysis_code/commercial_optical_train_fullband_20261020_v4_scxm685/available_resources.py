"""Use actual new-account partitions after explicit user permission; dry run only."""
from preflight import query

if __name__ == '__main__':
    query('''set -e
source /etc/profile
test "$(whoami)" = scxm685
date -Is
timeout 10s scontrol ping
timeout 10s scontrol show partition
timeout 10s squeue -u scxm685 -h -o '%i|%j|%T|%r'
set +e
for candidate in gpu_5090 hp_5090 gpu_4090 hp_4090; do
    if [[ "$candidate" == *5090 ]]; then cores=8; else cores=6; fi
    echo "TEST_PARTITION=$candidate CORES=$cores"
    timeout 12s sbatch --test-only --partition="$candidate" --gres=gpu:1 --cpus-per-task="$cores" --time=01:00:00 --job-name=commercial-v4-access-only --wrap='true'
    echo "TEST_RETURN_CODE=$?"
done
module load miniforge3/25.11.0-1 cuda/12.8
python --version
module list 2>&1
''', 'actual_partition_access', 110)
