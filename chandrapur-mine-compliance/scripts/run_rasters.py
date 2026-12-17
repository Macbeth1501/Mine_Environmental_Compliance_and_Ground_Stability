"""Run the raster modules over the full grid. Owner: Rochan.

Run from chandrapur-mine-compliance:  python -m scripts.run_rasters [m1] [m2] [pools]   (all three if none is given)
Needs the composites from scripts.run_ingest.
"""
import config.env_guards  # noqa: F401

import sys

from src.modules.m1_dust_greenbelt import run_m1
from src.modules.m2_pools import run_pools
from src.modules.m2_water import run_m2

if __name__ == "__main__":
    steps = sys.argv[1:] or ["m1", "m2", "pools"]
    if "m1" in steps:
        run_m1()
    if "m2" in steps:
        run_m2()
    if "pools" in steps:
        run_pools()
