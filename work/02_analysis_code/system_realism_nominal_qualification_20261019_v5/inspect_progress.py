"""Bounded read-only inspection of worker progress and exact checkpoint roots."""
import argparse
from pathlib import Path
from ops import DEST, query, receipt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--receipt', type=Path, required=True)
    args = parser.parse_args()
    state = receipt(args.receipt)
    job = state['job_id']
    query(f'cd {DEST} && timeout 20s sh -c \'tail -c 4000 realism01_{job}.out realism01_{job}.err; '
          'for p in output/*.stdout.log output/*.stderr.log output/*.inputs.json; do '
          'if test -f "$p"; then printf "\\n%s\\n" "$p"; tail -c 3000 "$p"; fi; done; '
          'for d in output/checkpoints_*/*; do if test -d "$d"; then '
          'printf "\\n%s nodes=" "$d"; find "$d" -maxdepth 1 -type f -name "node_*.npz" | wc -l; '
          'fi; done\'',
          'inspect_progress', limit=40)


if __name__ == '__main__':
    main()
