"""Run the raster modules over the full grid. Owner: Rochan.

Run from chandrapur-mine-compliance:  python -m scripts.run_rasters [m1]
Needs the composites from scripts.run_ingest. Module 2 is added when it exists.
"""
import config.env_guards  # noqa: F401

import sys

from src.modules.m1_dust_greenbelt import run_m1

if __name__ == "__main__":
    steps = sys.argv[1:] or ["m1"]
    if "m1" in steps:
        run_m1()
