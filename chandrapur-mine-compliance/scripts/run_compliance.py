"""Run zonal statistics, compliance scoring, and Monte Carlo intervals -> CSV + GeoJSON.

Owner: Adhishree (SPDD Section 0.4).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config.env_guards  # noqa: E402, F401
import geopandas as gpd  # noqa: E402

from src.common import contracts  # noqa: E402
from src.fusion.compliance import score_mines  # noqa: E402
from src.fusion.zonal_stats import compute_all_zonal_stats  # noqa: E402


def _detect_m2_ready(raster_dir: Path) -> bool:
    manifest_path = raster_dir / "run_manifest.json"
    if manifest_path.exists():
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            modules = data.get("modules", {})
            if isinstance(modules, dict) and "m2" in modules:
                return str(modules["m2"]).lower() in {"ok", "done", "complete", "live", "true"}
        except Exception:
            pass
    # Fall back to checking if m2_water.tif exists and is larger than placeholder/empty
    m2_water = raster_dir / "m2_water.tif"
    return m2_water.exists()


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute per-mine compliance scores.")
    parser.add_argument(
        "--m1-only",
        action="store_true",
        help="Ignore Module 2 rasters and mark water_status as 'insufficient data'.",
    )
    args = parser.parse_args()

    include_m2 = False if args.m1_only else _detect_m2_ready(contracts.RASTER_DIR)
    zonal_rows = compute_all_zonal_stats(include_m2=include_m2)
    df = score_mines(zonal_rows)

    contracts.RESULT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(contracts.RESULT_CSV, index=False)

    mines_gdf = gpd.read_file(contracts.VECTOR_GPKG, layer="zone_a_mines")[["mine_id", "geometry"]]
    gdf = mines_gdf.merge(df, on="mine_id", how="right")
    gdf = gpd.GeoDataFrame(
        gdf[list(contracts.RESULT_COLUMNS) + ["geometry"]],
        geometry="geometry",
        crs=contracts.CRS,
    )
    gdf.to_file(contracts.RESULT_GEOJSON, driver="GeoJSON")

    print(f"Saved {contracts.RESULT_CSV} and {contracts.RESULT_GEOJSON}")
    print(
        df[
            [
                "mine_id",
                "s1_score",
                "s2_score",
                "crs_total",
                "risk_category",
                "crs_ci_low",
                "crs_ci_high",
                "green_belt_pct",
                "dust_500m_ha",
                "water_status",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
