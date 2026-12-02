"""Explicit login-profile inspection after incomplete partition/module snapshot."""
from remote_status import query
if __name__=='__main__':
    query('source /etc/profile; date -Is; type sinfo squeue sbatch; timeout 15s sinfo; timeout 15s scontrol show partition; module avail cuda 2>&1 | tail -n 18','profile_resources')
