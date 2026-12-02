set -e
date -Is
id -un
hostname
printf '\nPARTITIONS_NATIVE_AND_WRAPPER\n'
type -a sinfo sbatch scontrol
timeout 15s scontrol show partition
printf '\nEXACT_GPU_POLICY_TEST_ONLY\n'
set +e
timeout 15s scontrol show partition gpu
printf 'EXACT_PARTITION_RC=%s\n' "$?"
timeout 20s sbatch --test-only -p gpu -c 8 --gres=gpu:1 --time=01:00:00 --wrap=/bin/hostname
printf 'EXACT_TEST_ONLY_RC=%s\n' "$?"
set -e
printf '\nMODULES\n'
set +u
source /etc/profile
type module
module avail 2>&1
printf '\nUSER_QUOTAS\n'
df -P /data/home/scxm685 /data/run01/scxm685
timeout 15s quota -s
printf '\nACTIVE_QUEUE\n'
timeout 15s squeue -u scxm685 -h -o '%i|%j|%T|%R'
