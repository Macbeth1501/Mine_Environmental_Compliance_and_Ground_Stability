"""Generate contract-compliant mock results (H1) and mock module rasters.

Owner: Adhishree (SPDD Section 0.4).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config.env_guards  # noqa: E402, F401
import geopandas as gpd  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import rasterio  # noqa: E402
from src.common import contracts  # noqa: E402


MOCK_ROWS = [
    {
        "mine_id": "durgapur_oc",
        "name": "Durgapur Opencast Mine",
        "status": "Active",
        "s1_score": 68.4,
        "s2_score": 84.0,
        "crs_total": 91.2,  # 0.5*68.4 + 0.5*84.0 = 76.2 + 15.0 AMD override
        "risk_category": "Critical",
        "crs_ci_low": None,
        "crs_ci_high": None,
        "confidence_tier": None,
        "green_belt_pct": 21.4,
        "dust_500m_ha": 48.6,
        "fcd_500m_p90": 0.64,
        "delta_fi_rb": 1.82,
        "delta_alpha_deg": -26.5,
        "water_status": "ok",
        "up_water_px": 142,
        "down_water_px": 118,
        "bank_ochre_frac": 0.31,
        "clear_fraction": 0.94,
        "amd_override_applied": True,
        "mode_stamp": "MVP (M1+M2)",
    },
    {
        "mine_id": "bhatadi_oc",
        "name": "Bhatadi Expansion Opencast",
        "status": "Active",
        "s1_score": 61.2,
        "s2_score": 44.0,
        "crs_total": 52.6,
        "risk_category": "Watch",
        "crs_ci_low": None,
        "crs_ci_high": None,
        "confidence_tier": None,
        "green_belt_pct": 26.8,
        "dust_500m_ha": 34.2,
        "fcd_500m_p90": 0.53,
        "delta_fi_rb": None,
        "delta_alpha_deg": None,
        "water_status": "insufficient data",
        "up_water_px": 19,
        "down_water_px": 24,
        "bank_ochre_frac": 0.14,
        "clear_fraction": 0.91,
        "amd_override_applied": False,
        "mode_stamp": "MVP (M1+M2)",
    },
    {
        "mine_id": "ghugus_oc",
        "name": "Ghugus Opencast Mine",
        "status": "Active",
        "s1_score": 55.0,
        "s2_score": 49.6,
        "crs_total": 52.3,
        "risk_category": "Watch",
        "crs_ci_low": None,
        "crs_ci_high": None,
        "confidence_tier": None,
        "green_belt_pct": 29.5,
        "dust_500m_ha": 27.9,
        "fcd_500m_p90": 0.49,
        "delta_fi_rb": 0.88,
        "delta_alpha_deg": -14.2,
        "water_status": "ok",
        "up_water_px": 210,
        "down_water_px": 195,
        "bank_ochre_frac": 0.08,
        "clear_fraction": 0.96,
        "amd_override_applied": False,
        "mode_stamp": "MVP (M1+M2)",
    },
    {
        "mine_id": "hindustan_lalpeth_oc",
        "name": "Hindustan Lalpeth Opencast",
        "status": "Active",
        "s1_score": 31.8,
        "s2_score": 28.0,
        "crs_total": 29.9,
        "risk_category": "Low",
        "crs_ci_low": None,
        "crs_ci_high": None,
        "confidence_tier": None,
        "green_belt_pct": 38.2,
        "dust_500m_ha": 11.4,
        "fcd_500m_p90": 0.31,
        "delta_fi_rb": 0.34,
        "delta_alpha_deg": -5.1,
        "water_status": "ok",
        "up_water_px": 95,
        "down_water_px": 88,
        "bank_ochre_frac": 0.03,
        "clear_fraction": 0.93,
        "amd_override_applied": False,
        "mode_stamp": "MVP (M1+M2)",
    },
    {
        "mine_id": "padmapur_oc",
        "name": "Padmapur Opencast Mine",
        "status": "Mothballed / Low Activity",
        "s1_score": 24.6,
        "s2_score": 30.0,
        "crs_total": 27.3,
        "risk_category": "Low",
        "crs_ci_low": None,
        "crs_ci_high": None,
        "confidence_tier": None,
        "green_belt_pct": 44.7,
        "dust_500m_ha": 6.2,
        "fcd_500m_p90": 0.24,
        "delta_fi_rb": None,
        "delta_alpha_deg": None,
        "water_status": "insufficient data",
        "up_water_px": 12,
        "down_water_px": 15,
        "bank_ochre_frac": 0.04,
        "clear_fraction": 0.89,
        "amd_override_applied": False,
        "mode_stamp": "MVP (M1+M2)",
    },
]


def build_mock_results() -> None:
    contracts.RESULT_DIR.mkdir(parents=True, exist_ok=True)
    mines_gdf = gpd.read_file(contracts.VECTOR_GPKG, layer="zone_a_mines")[["mine_id", "geometry"]]
    df = pd.DataFrame(MOCK_ROWS)[list(contracts.RESULT_COLUMNS)]

    missing = contracts.check_results(df.columns)
    assert not missing, f"Missing result columns: {missing}"
    assert set(df["mine_id"]) == set(contracts.MINE_IDS), "mine_id order/set mismatch"

    df.to_csv(contracts.RESULT_CSV, index=False)
    gdf = mines_gdf.merge(df, on="mine_id", how="right")
    gdf = gpd.GeoDataFrame(gdf[list(contracts.RESULT_COLUMNS) + ["geometry"]], geometry="geometry", crs=contracts.CRS)
    gdf.to_file(contracts.RESULT_GEOJSON, driver="GeoJSON")
    print(f"Wrote {contracts.RESULT_CSV} and {contracts.RESULT_GEOJSON} ({len(gdf)} rows)")


def build_mock_rasters() -> None:
    contracts.RASTER_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    h, w = contracts.GRID_HEIGHT, contracts.GRID_WIDTH

    uint8_defaults = {
        "quality_clear": np.ones((h, w), dtype=np.uint8),
        "m1_greenbelt": (rng.random((h, w)) < 0.35).astype(np.uint8),
        "m2_water": (rng.random((h, w)) < 0.04).astype(np.uint8),
        "m2_bank_ochre": (rng.random((h, w)) < 0.01).astype(np.uint8),
    }
    water_mask = uint8_defaults["m2_water"] == 1

    float_defaults = {
        "m1_fcd": np.where(water_mask, contracts.FLOAT_NODATA, rng.uniform(0.1, 0.7, (h, w)).astype(np.float32)),
        "m1_ndre_anomaly": np.where(water_mask, contracts.FLOAT_NODATA, rng.normal(-0.04, 0.08, (h, w)).astype(np.float32)),
        "m2_fi_rb": np.where(water_mask, rng.uniform(0.6, 2.2, (h, w)).astype(np.float32), contracts.FLOAT_NODATA),
        "m2_ndti": np.where(water_mask, rng.uniform(-0.1, 0.25, (h, w)).astype(np.float32), contracts.FLOAT_NODATA),
        "m2_hue_deg": np.where(water_mask, rng.uniform(45.0, 95.0, (h, w)).astype(np.float32), contracts.FLOAT_NODATA),
    }

    for name, arr in {**uint8_defaults, **float_defaults}.items():
        out_path = contracts.raster_path(name)
        profile = contracts.raster_profile(name)
        with rasterio.open(out_path, "w", **profile) as dst:
            dst.write(arr, 1)
        violations = contracts.check_raster(name, out_path)
        assert not violations, f"{name} failed contract check: {violations}"
    print(f"Wrote and verified {len(uint8_defaults) + len(float_defaults)} mock rasters in {contracts.RASTER_DIR}")


if __name__ == "__main__":
    build_mock_results()
    build_mock_rasters()
