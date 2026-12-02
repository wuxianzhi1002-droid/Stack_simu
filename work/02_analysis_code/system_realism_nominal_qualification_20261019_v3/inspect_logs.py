"""Read-only bounded worker-log inspection; independent of completed-job squeue."""
import argparse
from ops import DEST, query, receipt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--receipt', type=__import__('pathlib').Path, required=True)
    args = ap.parse_args()
    state = receipt(args.receipt)
    job = state['job_id']
    query(f'cd {DEST} && timeout 20s sh -c \'tail -c 12000 realism01_{job}.out realism01_{job}.err; '
          'for p in output/*.stderr.log output/*.failure.json output/continuation.json; do '
          'if test -f "$p"; then printf "\\n%s\\n" "$p"; tail -c 16000 "$p"; fi; done\'',
          'inspect_workers', limit=40)


if __name__ == '__main__':
    main()
