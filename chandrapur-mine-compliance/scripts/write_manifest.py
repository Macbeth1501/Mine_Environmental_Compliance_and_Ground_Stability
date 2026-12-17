"""Write data/outputs/rasters/run_manifest.json: a record of what produced the current results.

Run from chandrapur-mine-compliance:  python -m scripts.write_manifest
(after run_rasters and run_compliance, and again whenever you re-run them).

It records: the code version (git commit and whether the tree had uncommitted changes), the epoch
dates, a SHA-256 fingerprint of every input and output file, the package versions, whether each
module's rasters match the contract, and the score table. It never invents anything: scene IDs are
only known while the composites are built, and they were not saved, so they are written as null.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config.env_guards  # noqa: E402, F401
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

from src.common import contracts as C  # noqa: E402

MODULE_RASTERS = {
    "m1": ["m1_fcd", "m1_greenbelt", "m1_ndre_anomaly"],
    "m2": ["m2_water", "m2_fi_rb", "m2_ndti", "m2_hue_deg"],
}
PACKAGES = ["numpy", "pandas", "rasterio", "geopandas", "shapely", "scipy", "matplotlib", "fpdf2", "streamlit", "PyYAML"]
CONFIG_FILES = ["config/thresholds.yaml", "config/scoring.yaml", "config/aoi_mines.yaml"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fingerprint(path: Path) -> dict:
    if not path.exists():
        return {"missing": True}
    return {"bytes": path.stat().st_size, "sha256": sha256(path)}


def git(*args: str) -> str | None:
    try:
        out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except Exception:  # noqa: BLE001  no git, or not a repository: say so rather than fail
        return None


def module_status(names: list[str]) -> str:
    """'ok' if every raster of both epochs exists and matches the contract, else 'missing' or 'check failed'."""
    paths = [f"{n}{suffix}" for n in names for suffix in ("", "_baseline")]
    if not all(C.raster_path(p).exists() for p in paths):
        return "missing"
    return "ok" if not any(C.check_raster(p) for p in paths) else "check failed"


def main() -> None:
    thresholds = yaml.safe_load(open(ROOT / "config" / "thresholds.yaml", encoding="utf-8"))
    status = git("status", "--porcelain", "--untracked-files=no")
    scores_path = C.RESULT_DIR / "compliance_scores.csv"
    scores = None
    if scores_path.exists():
        df = pd.read_csv(scores_path)
        keep = [c for c in ("mine_id", "s1_score", "s2_score", "crs_total", "crs_ci_low", "crs_ci_high", "risk_category", "water_status", "mode_stamp") if c in df.columns]
        scores = df[keep].round(2).to_dict("records") if keep else None

    inputs = {n: fingerprint(C.raster_path(n)) for n in ("s2_live_10b", "s2_baseline_10b", "worldcover_2021")}
    inputs["vectors_chandrapur_zones.gpkg"] = fingerprint(C.VECTOR_GPKG)
    for name in CONFIG_FILES:
        inputs[name] = fingerprint(ROOT / name)

    outputs = {}
    for names in MODULE_RASTERS.values():
        for n in names:
            for suffix in ("", "_baseline"):
                outputs[f"rasters/{n}{suffix}.tif"] = fingerprint(C.raster_path(f"{n}{suffix}"))
    outputs["m2_water_pools.geojson"] = fingerprint(C.RESULT_DIR / "m2_water_pools.geojson")
    outputs["compliance_scores.csv"] = fingerprint(scores_path)

    manifest = {
        # The three keys the data contract asks for
        "epochs": thresholds["epochs"],
        "scene_ids": None,  # not recorded when the composites were built; rebuilding them with internet would list them
        "modules": {name: module_status(names) for name, names in MODULE_RASTERS.items()},
        # Extras
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "code": {
            "branch": git("rev-parse", "--abbrev-ref", "HEAD"),
            "commit": git("rev-parse", "HEAD"),
            "uncommitted_changes_to_tracked_files": bool(status) if status is not None else None,
        },
        "python": sys.version.split()[0],
        "packages": {p: (metadata.version(p) if _has(p) else None) for p in PACKAGES},
        "inputs": inputs,
        "outputs": outputs,
        "scores": scores,
        "note": "Screening tool: scores rank mines for inspection and are not calibrated measurements.",
    }
    C.MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {C.MANIFEST_PATH}")
    print("modules:", manifest["modules"])
    print("commit:", manifest["code"]["commit"], "| uncommitted changes:", manifest["code"]["uncommitted_changes_to_tracked_files"])


def _has(pkg: str) -> bool:
    try:
        metadata.version(pkg)
        return True
    except metadata.PackageNotFoundError:
        return False


if __name__ == "__main__":
    main()
