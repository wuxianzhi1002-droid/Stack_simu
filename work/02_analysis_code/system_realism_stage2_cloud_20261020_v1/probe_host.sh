#!/usr/bin/env bash
set -u
export LC_ALL=C
printf '\nHOST\n'
date -Is
id
hostname
pwd
printf '\nGPU\n'
timeout 10s nvidia-smi
timeout 10s nvidia-smi --query-gpu=name,uuid,driver_version,memory.total,memory.used,utilization.gpu --format=csv
timeout 10s nvidia-smi --query-compute-apps=pid,process_name,used_gpu_memory --format=csv
printf '\nSTORAGE\n'
df -h -x tmpfs -x devtmpfs
findmnt -rn -o TARGET,SOURCE,FSTYPE,OPTIONS -t ext4,xfs,btrfs,overlay
lsblk -f
printf '\nRUNTIME\n'
command -v python3 tmux nohup conda micromamba || true
python3 --version
printf '\nOWN_PROCESSES\n'
ps -u "$(id -u)" -o pid,ppid,etime,comm --sort=pid
printf '\nCOMMON_DATA_MOUNTS\n'
for directory in /data /mnt /workspace /home/ubuntu; do
    if test -d "$directory"; then
        stat -c '%A %U %G %n' "$directory"
        findmnt -T "$directory" -rn -o TARGET,SOURCE,FSTYPE
        ls -la "$directory" | head -n 16
    fi
done
