"""Compliance Risk Score (CRS), statutory overrides, and Monte Carlo interval engine.

Owner: Adhishree (SPDD Section 0.4).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from src.common import contracts


def load_scoring_config(path: Path | None = None) -> dict[str, Any]:
    cfg_path = path or (contracts.PROJECT_ROOT / "config" / "scoring.yaml")
    with open(cfg_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _clip(val: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return float(np.clip(val, lo, hi))


def compute_s1(
    row: dict[str, Any],
    gb_norm_pct: float = 33.0,
    dedup_stress: bool = False,
) -> float | None:
    gb = row.get("green_belt_pct")
    fcd_p90 = row.get("fcd_500m_p90")
    ndre_med = row.get("ndre_500m_median")
    if gb is None or fcd_p90 is None:
        return None
    gb_term = _clip(((gb_norm_pct - gb) / gb_norm_pct) * 100.0)
    fcd_term = _clip(100.0 * fcd_p90)
    raw_ndre_term = _clip(((-ndre_med) / 0.25) * 100.0) if ndre_med is not None else 0.0
    if dedup_stress:
        # DEV-S-22: keep 0.50/0.30/0.20 weights, but only count stress on trees that still pass green belt
        pass_frac = max(0.0, min(1.0, (gb - gb_norm_pct) / gb_norm_pct)) if gb_norm_pct > 0 else 0.0
        ndre_term = raw_ndre_term * pass_frac
    else:
        ndre_term = raw_ndre_term
    return round(0.50 * gb_term + 0.30 * fcd_term + 0.20 * ndre_term, 2)


def compute_s2(row: dict[str, Any]) -> float | None:
    if row.get("water_status") != "ok":
        return None
    dfi = row.get("delta_fi_rb")
    if dfi is None:
        return None
    # Hue removed from water score; scored on ferric iron ratio (delta_fi_rb) only
    iron_term = _clip((dfi / 2.5) * 100.0)
    return round(iron_term, 2)


def check_amd_override(row: dict[str, Any], wc_cfg: dict[str, Any]) -> bool:
    if row.get("water_status") != "ok":
        return False
    dfi = row.get("delta_fi_rb")
    hue = row.get("down_hue_deg")
    dndti = row.get("delta_ndti")
    if dfi is None or hue is None:
        return False
    cond_fi = dfi > float(wc_cfg.get("delta_fi_rb_crit", 1.5))
    cond_hue = hue < float(wc_cfg.get("critical_hue_max_deg", 65.0))
    cond_ndti = (dndti is None) or (dndti > float(wc_cfg.get("delta_ndti_crit", 0.15)))
    return bool(cond_fi and cond_hue and cond_ndti)


def risk_category_from_score(score: float | None) -> str:
    if score is None:
        return "Watch"
    if score >= 80.0:
        return "Critical"
    if score >= 50.0:
        return "Watch"
    return "Low"


def monte_carlo_interval(
    s1: float | None,
    s2: float | None,
    amd_override: bool,
    n_trials: int = 2000,
    seed: int = 42,
) -> tuple[float | None, float | None, str | None]:
    if s1 is None:
        return None, None, None
    rng = np.random.default_rng(seed)
    penalty = 15.0 if amd_override else 0.0
    s1_sim = np.clip(rng.normal(s1, 4.0, size=n_trials), 0.0, 100.0)
    if s2 is not None:
        s2_sim = np.clip(rng.normal(s2, 4.0, size=n_trials), 0.0, 100.0)
        weights = rng.dirichlet([25.0, 25.0], size=n_trials)
        crs_sim = np.clip(weights[:, 0] * s1_sim + weights[:, 1] * s2_sim + penalty, 0.0, 100.0)
    else:
        crs_sim = np.clip(s1_sim + penalty, 0.0, 100.0)

    low = round(float(np.percentile(crs_sim, 5)), 1)
    high = round(float(np.percentile(crs_sim, 95)), 1)
    width = high - low
    tier = "High" if width <= 12.0 else ("Medium" if width <= 20.0 else "Low")
    return low, high, tier


def score_mines(zonal_rows: list[dict[str, Any]], cfg: dict[str, Any] | None = None) -> pd.DataFrame:
    config = cfg or load_scoring_config()
    gb_norm = float(config.get("green_belt_norm_pct", 33.0))
    wc_cfg = config.get("water_change", {})
    mvp_w = config.get("crs_weights", {}).get("mvp", {"m1": 0.50, "m2": 0.50})
    w1 = float(mvp_w.get("m1", 0.50))
    w2 = float(mvp_w.get("m2", 0.50))

    scored: list[dict[str, Any]] = []
    for row in zonal_rows:
        dedup_stress = bool(config.get("dev_s_22_dedup_stress", False))
        s1 = compute_s1(row, gb_norm_pct=gb_norm, dedup_stress=dedup_stress)
        s2 = compute_s2(row)
        amd_override = check_amd_override(row, wc_cfg)
        penalty = 15.0 if amd_override else 0.0

        if s1 is not None and s2 is not None:
            crs_total = round(_clip(w1 * s1 + w2 * s2 + penalty), 1)
            mode_stamp = "MVP (M1+M2)"
        elif s1 is not None:
            crs_total = round(_clip(s1 + penalty), 1)
            mode_stamp = "MVP (M1 Only; M2 Pending)"
        else:
            crs_total = None
            mode_stamp = "MVP (Insufficient Data)"

        ci_low, ci_high, conf_tier = monte_carlo_interval(s1, s2, amd_override)

        out = {
            "mine_id": row["mine_id"],
            "name": row["name"],
            "status": row["status"],
            "s1_score": s1,
            "s2_score": s2,
            "crs_total": crs_total,
            "risk_category": risk_category_from_score(crs_total),
            "crs_ci_low": ci_low,
            "crs_ci_high": ci_high,
            "confidence_tier": conf_tier,
            "green_belt_pct": row["green_belt_pct"],
            "dust_500m_ha": row["dust_500m_ha"],
            "fcd_500m_p90": row["fcd_500m_p90"],
            "delta_fi_rb": row["delta_fi_rb"],
            "delta_alpha_deg": row["delta_alpha_deg"],
            "water_status": row["water_status"],
            "up_water_px": row["up_water_px"],
            "down_water_px": row["down_water_px"],
            "bank_ochre_frac": row["bank_ochre_frac"],
            "clear_fraction": row["clear_fraction"],
            "amd_override_applied": amd_override,
            "mode_stamp": mode_stamp,
        }
        scored.append(out)

    df = pd.DataFrame(scored)[list(contracts.RESULT_COLUMNS)]
    missing = contracts.check_results(df.columns)
    assert not missing, f"Missing contract result columns: {missing}"
    return df
