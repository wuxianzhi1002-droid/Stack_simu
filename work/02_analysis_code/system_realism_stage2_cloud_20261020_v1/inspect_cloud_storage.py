"""Read-only detailed storage/runtime checks before any data-disk writes."""
import cloud_ops as ops

if __name__=='__main__':
    print(ops.query('storage_runtime_readonly', '''set -eu
date -Is
lsblk -b -o NAME,SIZE,FSTYPE,LABEL,UUID,MOUNTPOINTS
sudo -n blkid /dev/vdb || true
sudo -n wipefs -n /dev/vdb || true
findmnt -rn -S /dev/vdb || true
printf '\\nCUDA_LOCATIONS\\n'
ls -ld /usr/local/cuda* /opt/conda /opt/miniforge3 /home/ubuntu/miniconda3 2>/dev/null || true
command -v nvcc curl wget tar bzip2 zstd || true
nvcc --version 2>/dev/null || true
printf '\\nDATA_DISK_ATTACH_POLICY\\n'
stat -c '%s %n' /etc/fstab
grep -E '^[^#].*(vdb|stack_simu|UUID=)' /etc/fstab || true
printf '\\nNETWORK_METADATA\\n'
curl --connect-timeout 5 --max-time 10 -I -sS https://conda.anaconda.org/conda-forge/ || true
'''))
