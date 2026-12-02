"""Read-only environment and science progress, no implicit retries or launches."""
import json
import cloud_ops as ops

def main():
    print(ops.query('cloud_status',f'''set -u
cd {ops.REMOTE}
date -Is
df -h .
for name in bootstrap.pid bootstrap.exit ENVIRONMENT_READY; do
 if test -f "$name"; then printf '\\n%s\\n' "$name"; cat "$name"; fi
done
if test -f bootstrap.pid; then pid=$(cat bootstrap.pid); ps -p "$pid" -o pid,ppid,etime,comm || true; fi
tail -n 12 bootstrap.stdout 2>/dev/null || true
tail -n 12 bootstrap.stderr 2>/dev/null || true
if test -f SCIENCE_LAUNCH_INTENT; then
 run=$(cat SCIENCE_LAUNCH_INTENT)
 for name in run_$run.receipt.json run_$run.exit payload/output/progress.json payload/output/continuation.json payload/output/cloud_cpu_gpu_$run.json payload/output/cloud_failure_$run.json; do
  if test -f "$name"; then printf '\\n%s\\n' "$name"; cat "$name"; fi
 done
 tail -n 6 run_$run.stdout 2>/dev/null || true
 tail -n 12 run_$run.stderr 2>/dev/null || true
fi
nvidia-smi --query-gpu=name,memory.used,utilization.gpu --format=csv
nvidia-smi --query-compute-apps=pid,process_name,used_gpu_memory --format=csv
'''))

if __name__=='__main__':main()
