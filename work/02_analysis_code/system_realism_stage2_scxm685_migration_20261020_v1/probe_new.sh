set -u
date -Is
id
hostname
pwd
printf '\nCONTROLLER\n'
timeout 15s scontrol ping
printf '\nQUEUE\n'
timeout 15s squeue -u scxm685 -h -o '%i|%j|%T|%R'
printf '\nGPU_CAPACITY\n'
timeout 15s sinfo -p gpu
if test -x /usr/local/bin/slurm/sinfo; then
 timeout 15s /usr/local/bin/slurm/sinfo -N -p gpu -h -o '%N|%t|%G|%C'
fi
printf '\nSTORAGE\n'
timeout 15s df -h
for path in /data/home/scxm685 /data/run01/scxm685 /vast/scxm685 /ssd/home/scxm685; do
 if test -d "$path"; then
  ls -ld "$path"
  df -P "$path"
  if test -w "$path"; then printf 'WRITABLE %s\n' "$path"; fi
 fi
done
if command -v quota; then timeout 15s quota -s; fi
printf '\nMODULES\n'
source /etc/profile
type module
module avail 2>&1
printf '\nTEST_ONLY_NO_REAL_JOB\n'
timeout 20s sbatch --test-only -p gpu -c 8 --gres=gpu:1 --time=01:00:00 --wrap=/bin/hostname
printf 'TEST_ONLY_RC=%s\n' "$?"
