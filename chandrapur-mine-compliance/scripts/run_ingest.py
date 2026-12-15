"""Build the live and baseline Sentinel-2 composites and quality_clear.tif. Owner: Rochan.

Run from chandrapur-mine-compliance:  python -m scripts.run_ingest [live|baseline]
"""
import config.env_guards  # noqa: F401

import sys

from src.ingest.composite import run_full

if __name__ == "__main__":
    epochs = tuple(sys.argv[1:]) or ("live", "baseline")
    run_full(epochs, log=lambda m: print(m, flush=True))
