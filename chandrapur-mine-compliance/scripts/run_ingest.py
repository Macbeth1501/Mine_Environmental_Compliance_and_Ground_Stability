"""Build the input rasters: Sentinel-2 composites (with quality_clear.tif) and WorldCover. Owner: Rochan.

Run from chandrapur-mine-compliance:  python -m scripts.run_ingest [live|baseline]
                                      python -m scripts.run_ingest worldcover
"""
import config.env_guards  # noqa: F401

import sys


def log(m):
    print(m, flush=True)


if __name__ == "__main__":
    args = tuple(sys.argv[1:])
    if args == ("worldcover",):
        from src.ingest.worldcover import run

        run(log=log)
    else:
        from src.ingest.composite import run_full

        run_full(args or ("live", "baseline"), log=log)
