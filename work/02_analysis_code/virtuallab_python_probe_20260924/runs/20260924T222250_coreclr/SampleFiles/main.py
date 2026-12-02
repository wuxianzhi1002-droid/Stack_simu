"""
Python-Version: 3.10
Packages: Check requirements.txt! (run "pip install -r requirements.txt")

Check README.html for further information!
"""

# Import of Modules
import sys
from time import time
from pathlib import Path
import traceback

from bootstrap import check_environment

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

check_environment()

# Path to the optical system
BASE_DIR = Path(__file__).resolve().parent
OS_PATH = BASE_DIR / 'resources' / 'TUT.0131_FiberCouplingEfficiency.os'


def _print_diagnostics(exc: BaseException) -> None:
    """Print a compact but useful error report for the Go button."""
    print('\n[VLF diagnostics]')
    print(f'Error type: {type(exc).__name__}')
    print(f'Error message: {exc}')
    print('Traceback:')
    traceback.print_exception(type(exc), exc, exc.__traceback__)


def single_run():
    try:
        from vlfpy.simulation import OpticalSetup

        # Initialize the optical setup
        optical_setup = OpticalSetup(str(OS_PATH))

        # Start time tracking
        start = time()

        # Perform the simulation
        results = optical_setup.perform()

        # End time tracking
        end = time()

        # Print simulation results to the console
        print(*results, sep='\n')

        # Print simulation time
        print(f'Simulation Time (s): {end-start:.2f}')
    except Exception as exc:
        _print_diagnostics(exc)
        raise

if __name__ == '__main__':
    single_run()
