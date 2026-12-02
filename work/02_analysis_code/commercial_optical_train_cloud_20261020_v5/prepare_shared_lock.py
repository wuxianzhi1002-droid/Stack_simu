"""Create an atomic cooperating GPU lock without replacing any existing inode."""
from cloud_ops import run
if __name__=='__main__':
    command='''set -e
test "$(findmnt -no UUID /mnt/stack_simu_data)" = f6a39a1f-2c71-43c1-af42-23c865183f5d
sudo -n python3 - <<'PY'
import os,pwd,pathlib,stat
p=pathlib.Path('/mnt/stack_simu_data/.stack_simu_gpu.lock');user=pwd.getpwnam('ubuntu')
try:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_RDWR,0o660)
except FileExistsError:
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==user.pw_uid
else:
    os.fchown(fd,user.pw_uid,user.pw_gid);os.close(fd)
print('Shared GPU lock ready; existing inode retained')
PY
test -w /mnt/stack_simu_data/.stack_simu_gpu.lock
'''
    run('prepare_shared_lock',command)
