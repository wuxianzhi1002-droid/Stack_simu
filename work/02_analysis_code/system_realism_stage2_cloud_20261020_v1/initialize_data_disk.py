"""User-approved initialization of the exact empty 20 GiB cloud data device."""
import cloud_ops as ops

if __name__=='__main__':
    print(ops.query('approved_disk_initialization', '''set -euo pipefail
test "$(id -un)" = ubuntu
test "$(lsblk -bdno SIZE /dev/vdb)" = 21474836480
test "$(findmnt -n -o SOURCE /)" != /dev/vdb
test -z "$(findmnt -rn -S /dev/vdb)"
test -z "$(sudo -n wipefs -n /dev/vdb)"
test -z "$(sudo -n blkid -s TYPE -o value /dev/vdb || true)"
sudo -n mkfs.ext4 -L STACK_SIMU_DATA /dev/vdb
sudo -n mkdir -p /mnt/stack_simu_data
sudo -n mount /dev/vdb /mnt/stack_simu_data
test "$(findmnt -n -o SOURCE -T /mnt/stack_simu_data)" = /dev/vdb
sudo -n mkdir /mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1
sudo -n chown ubuntu:ubuntu /mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1
uuid=$(sudo -n blkid -s UUID -o value /dev/vdb)
test -n "$uuid"
if ! grep -q "$uuid" /etc/fstab; then
    sudo -n cp -p /etc/fstab /etc/fstab.before_stage2_20261020
    printf 'UUID=%s /mnt/stack_simu_data ext4 defaults,nofail 0 2\\n' "$uuid" | sudo -n tee -a /etc/fstab
fi
findmnt -T /mnt/stack_simu_data
df -h /mnt/stack_simu_data
stat -c '%A %U %G %n' /mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1
''',timeout=55))
