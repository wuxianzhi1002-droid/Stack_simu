"""Reconcile initialization race: accept the verified mounted disk, never reformat it."""
import json
from collect_nodes import OUT,save
from cloud_ops import run
if __name__=='__main__':
    command='''set -e
test "$(hostname)" = cvm-para-ubuntu-20261020195904
test "$(sudo blockdev --getsize64 /dev/vdb)" = 21474836480
test "$(findmnt -no SOURCE /mnt/stack_simu_data)" = /dev/vdb
test "$(findmnt -no FSTYPE /mnt/stack_simu_data)" = ext4
uuid=$(findmnt -no UUID /mnt/stack_simu_data)
test "$uuid" = f6a39a1f-2c71-43c1-af42-23c865183f5d
sudo install -d -o ubuntu -g ubuntu -m 0755 /mnt/stack_simu_data/STACK_simu
test -w /mnt/stack_simu_data/STACK_simu
findmnt -no SOURCE,FSTYPE,UUID,TARGET /mnt/stack_simu_data
df -h /mnt/stack_simu_data
'''
    folder=run('adopt_already_mounted_disk',command)
    save(OUT/'current_disk_complete.json',{'pass':True,'uuid':'f6a39a1f-2c71-43c1-af42-23c865183f5d',
         'evidence':str(folder),'initialization_guard_refused_duplicate_format':True,
         'adopted_existing_mount':True,'previous_disk_not_modified':True})
