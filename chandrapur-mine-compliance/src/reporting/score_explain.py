"""Break one mine's score into its parts, for the PDF report and the posters. Owner: Rochan.

The formulas live in src/fusion/compliance.py (Adhishree). This module repeats them in the form needed to show every step
(measured value -> points 0-100 -> weight -> contribution). `check()` recomputes the scores with the real functions in
compliance.py and compares; if someone changes a formula or a weight there, `check()` reports it, and the posters and the
report page must be updated (Technical_details section 24 lists what to change).

    from src.reporting.score_explain import breakdown, check
"""
import config.env_guards  # noqa: F401

import numpy as np

from src import analyse as A
from src.fusion import compliance as K

# --- the formulas, as written in compliance.py (compute_s1, compute_s2, score_mines, risk_category_from_score, monte_carlo_interval)
CFG = K.load_scoring_config()
GREEN_NORM_PCT = float(CFG.get("green_belt_norm_pct", 33.0))   # the green-belt target, % of the ring
W_GREEN, W_DUST, W_STRESS = 0.50, 0.30, 0.20                    # land score weights
STRESS_FULL = 0.25                                              # median NDRE anomaly (below far trees) that scores 100
W_IRON, W_HUE = 0.625, 0.375                                    # water score weights
IRON_FULL = 2.5                                                 # downstream-minus-upstream iron index that scores 100
HUE_FULL_DEG = 60.0                                             # downstream-minus-upstream hue drop that scores 100
W_LAND = float(CFG["crs_weights"]["mvp"]["m1"])                 # combined score weights
W_WATER = float(CFG["crs_weights"]["mvp"]["m2"])
AMD_PENALTY = 15.0
BAND_WATCH, BAND_CRITICAL = 40.0, 70.0                          # in the code (the design documents say 50 and 80)
NOISE_SD, TRIALS = 4.0, 2000                                    # the 90% range: noise on each part, number of random re-runs
RING_M = 500


def _clip(v: float) -> float:
    return float(np.clip(v, 0.0, 100.0))


def breakdown(mine_id: str, scores_row=None) -> dict:
    """Every step of one mine's score, from the saved maps. scores_row (a row of compliance_scores.csv) supplies the acid override flag."""
    z = A.zone_stats(mine_id)
    # zonal_stats.py rounds these before they are scored; do the same so the steps add up to the scorecard exactly
    for key, digits in (("green_belt_pct", 2), ("fcd_p90", 4), ("ndre_median", 4), ("delta_fi_rb", 3), ("delta_alpha_deg", 2)):
        if z[key] is not None:
            z[key] = round(z[key], digits)
    water_ok = z["delta_fi_rb"] is not None and z["delta_alpha_deg"] is not None
    land = [
        {"name": "Green belt", "measured": z["green_belt_pct"], "points": _clip((GREEN_NORM_PCT - z["green_belt_pct"]) / GREEN_NORM_PCT * 100), "weight": W_GREEN},
        {"name": "Coal dust", "measured": z["fcd_p90"], "points": _clip(100 * z["fcd_p90"]), "weight": W_DUST},
        {"name": "Tree stress", "measured": z["ndre_median"], "points": _clip(-z["ndre_median"] / STRESS_FULL * 100), "weight": W_STRESS},
    ]
    water = [
        {"name": "Iron colour", "measured": z["delta_fi_rb"], "points": _clip(z["delta_fi_rb"] / IRON_FULL * 100) if water_ok else None, "weight": W_IRON},
        {"name": "Colour angle", "measured": z["delta_alpha_deg"], "points": _clip(-z["delta_alpha_deg"] / HUE_FULL_DEG * 100) if water_ok else None, "weight": W_HUE},
    ]
    for part in land + (water if water_ok else []):
        part["adds"] = part["points"] * part["weight"]
    s1 = round(sum(p["adds"] for p in land), 2)
    s2 = round(sum(p["adds"] for p in water), 2) if water_ok else None
    penalty = AMD_PENALTY if (scores_row is not None and bool(scores_row.get("amd_override_applied"))) else 0.0
    crs = round(_clip(W_LAND * s1 + W_WATER * s2 + penalty), 1) if s2 is not None else round(_clip(s1 + penalty), 1)
    band = "Critical" if crs >= BAND_CRITICAL else "Watch" if crs >= BAND_WATCH else "Low"
    return {"zones": z, "land": land, "water": water, "water_ok": water_ok, "s1": s1, "s2": s2, "penalty": penalty, "crs": crs, "band": band}


def check(mine_ids=None, scores=None) -> list[str]:
    """Compare breakdown() with the real scoring code and, if given, the scorecard CSV. Returns problems (empty = all agree)."""
    problems = []
    for mine_id in mine_ids or list(A.MINES):
        row = None if scores is None else scores.loc[mine_id]
        b = breakdown(mine_id, row)
        z = b["zones"]
        inputs = {"green_belt_pct": z["green_belt_pct"], "fcd_500m_p90": z["fcd_p90"], "ndre_500m_median": z["ndre_median"],
                  "water_status": "ok" if b["water_ok"] else "insufficient data", "delta_fi_rb": z["delta_fi_rb"], "delta_alpha_deg": z["delta_alpha_deg"]}
        real = (K.compute_s1(inputs, gb_norm_pct=GREEN_NORM_PCT), K.compute_s2(inputs))
        if real[0] is None or abs(real[0] - b["s1"]) > 0.02:
            problems.append(f"{mine_id}: land score is {real[0]} in compliance.py but {b['s1']} here")
        if (real[1] is None) != (b["s2"] is None) or (real[1] is not None and abs(real[1] - b["s2"]) > 0.02):
            problems.append(f"{mine_id}: water score is {real[1]} in compliance.py but {b['s2']} here")
        if K.risk_category_from_score(b["crs"]) != b["band"]:
            problems.append(f"{mine_id}: band cut-offs differ from compliance.py")
        if scores is not None:
            if abs(row["crs_total"] - b["crs"]) > 0.11:
                problems.append(f"{mine_id}: combined score is {row['crs_total']} in the CSV but {b['crs']} here (re-run the scorecard or update this file)")
            if row["risk_category"] != b["band"]:
                problems.append(f"{mine_id}: band is {row['risk_category']} in the CSV but {b['band']} here")
    return problems
