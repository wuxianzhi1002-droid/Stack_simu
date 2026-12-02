"""No-create scheduling check using the already deployed exact one-hour script."""
from ops import query
from build import REMOTE
if __name__=='__main__':
    query('source /etc/profile; timeout 10s squeue -u scvk030; timeout 10s sinfo -p gpu','precheck_resources')
    query(f'source /etc/profile; cd {REMOTE} && timeout 15s sbatch --test-only code/remote_batch.sbatch','precheck_exact_script')
