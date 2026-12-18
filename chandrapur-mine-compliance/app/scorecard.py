"""Per-mine KPI scorecard, ranking table, download buttons, and optional brief panel.

Owner: Adhishree (SPDD Section 0.4).
"""
from __future__ import annotations

import json

import geopandas as gpd
import pandas as pd
import streamlit as st

from src.common import contracts

UNCONFIRMED_MINES = {"padmapur_oc", "hindustan_lalpeth_oc", "bhatadi_oc"}


def _flagged_pool_mines() -> set[str]:
    pools_path = contracts.RESULT_DIR / "m2_water_pools.geojson"
    if not pools_path.exists():
        return set()
    try:
        gdf = gpd.read_file(pools_path)
        flagged = gdf[(gdf["flagged"] == True) & (gdf["group"] == "mine")]
        return set(flagged["mine_id"].dropna().astype(str).tolist())
    except Exception:
        return set()


def _fmt(val, suffix: str = "", digits: int = 1) -> str:
    if val is None or (isinstance(val, float) and pd.isna(val)) or str(val).strip() == "":
        return "no data"
    if isinstance(val, (int, float)):
        return f"{val:.{digits}f}{suffix}"
    return f"{val}{suffix}"


def _risk_badge(risk: str) -> str:
    colors = {
        "Low": ("#dcfce7", "#166534"),
        "Watch": ("#fef3c7", "#92400e"),
        "Critical": ("#fee2e2", "#991b1b"),
    }
    bg, fg = colors.get(risk, ("#f1f5f9", "#334155"))
    return f"<span style='background:{bg};color:{fg};padding:3px 10px;border-radius:12px;font-weight:700;'>{risk}</span>"


def _warning_badge(text: str) -> str:
    return (
        "<span style='background:#fee2e2;color:#991b1b;border:1px solid #f87171;"
        f"padding:3px 10px;border-radius:12px;font-weight:700;'>{text}</span>"
    )


def render_scorecard(df: pd.DataFrame, selected_mine_id: str) -> None:
    """Render selected mine KPIs, ranked compliance table, disclaimer, and downloads."""
    ranked = df.sort_values(by="crs_total", ascending=False, na_position="last").reset_index(drop=True)
    sel = ranked[ranked["mine_id"] == selected_mine_id].iloc[0]
    flagged_mines = _flagged_pool_mines()

    outline_tag = " - outline unconfirmed" if selected_mine_id in UNCONFIRMED_MINES else ""
    st.subheader(f"Selected Mine Scorecard: {sel['name']}{outline_tag}")

    if pd.notna(sel["crs_ci_low"]) and pd.notna(sel["crs_ci_high"]):
        conf_tier = sel["confidence_tier"]
        if selected_mine_id in UNCONFIRMED_MINES and str(conf_tier).strip().lower() == "high":
            conf_tier = "Medium"
        ci_text = f"90% MC Interval: [{sel['crs_ci_low']:.1f}, {sel['crs_ci_high']:.1f}] ({conf_tier} confidence)"
    else:
        ci_text = "90% MC Interval: no data"

    mine_status = str(sel.get("status", "active"))
    water_badge_html = (
        f" &nbsp;&nbsp;|&nbsp;&nbsp; {_warning_badge('Unusual water, sample recommended')}"
        if selected_mine_id in flagged_mines
        else ""
    )
    outline_badge_html = (
        f" &nbsp;&nbsp;|&nbsp;&nbsp; {_warning_badge('outline unconfirmed')}"
        if selected_mine_id in UNCONFIRMED_MINES
        else ""
    )

    st.markdown(
        f"**Risk Category:** {_risk_badge(str(sel['risk_category']))} &nbsp;&nbsp;|&nbsp;&nbsp; "
        f"**Status:** `{mine_status}` &nbsp;&nbsp;|&nbsp;&nbsp; "
        f"**Mode:** `{sel['mode_stamp']}` &nbsp;&nbsp;|&nbsp;&nbsp; {ci_text}"
        f"{water_badge_html}{outline_badge_html}",
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Compliance Risk Score", _fmt(sel["crs_total"], " / 100", 1))
    c2.metric("M1 Air/Canopy (S1)", _fmt(sel["s1_score"], "", 1))
    c3.metric("M2 Water Colour (S2)", _fmt(sel["s2_score"], "", 1))
    c4.metric("Green Belt (500 m)", _fmt(sel["green_belt_pct"], "%", 1), delta="Norm: 33.0%", delta_color="off")
    c5.metric("Dust Plume (500 m)", _fmt(sel["dust_500m_ha"], " ha", 2))
    c6.metric("Water Status", "No M2 Data" if sel["water_status"] == "insufficient data" else "OK")

    if str(sel["water_status"]) == "ok":
        w1, w2, w3 = st.columns(3)
        w1.metric("Red-Brown Water Colour Change (iron index, FI_RB)", _fmt(sel["delta_fi_rb"], "", 3))
        w2.metric("Upstream Water Pixels", int(sel["up_water_px"]))
        w3.metric("Downstream Water Pixels", int(sel["down_water_px"]))
    else:
        st.info(
            f"Red-brown water colour (iron index) indicators for **{sel['name']}**: `insufficient data` "
            f"(upstream px: {int(sel['up_water_px'])}, downstream px: {int(sel['down_water_px'])})."
        )

    st.markdown("---")
    st.subheader("Five-Mine Compliance Ranking (Sorted by Total Risk Score)")

    display_rows = []
    for idx, r in ranked.iterrows():
        m_label = f"{r['name']} (outline unconfirmed)" if r["mine_id"] in UNCONFIRMED_MINES else r["name"]
        mc_str = (
            f"[{r['crs_ci_low']:.1f}, {r['crs_ci_high']:.1f}]"
            if pd.notna(r["crs_ci_low"]) and pd.notna(r["crs_ci_high"])
            else "no data"
        )
        advisory = "Unusual water, sample recommended" if r["mine_id"] in flagged_mines else "-"
        display_rows.append(
            {
                "Rank": idx + 1,
                "Mine": m_label,
                "Status": str(r.get("status", "active")),
                "Risk Category": r["risk_category"],
                "CRS Total": _fmt(r["crs_total"], "", 1),
                "90% MC Interval": mc_str,
                "Pit-Water Advisory": advisory,
                "M1 (S1)": _fmt(r["s1_score"], "", 1),
                "M2 (S2)": _fmt(r["s2_score"], "", 1),
                "Green Belt %": _fmt(r["green_belt_pct"], "%", 1),
                "Dust 500m (ha)": _fmt(r["dust_500m_ha"], "", 2),
                "Delta FI_RB": _fmt(r["delta_fi_rb"], "", 3),
                "Water Status": r["water_status"],
            }
        )
    st.dataframe(pd.DataFrame(display_rows), width="stretch", hide_index=True)

    d1, d2 = st.columns(2)
    with d1:
        if contracts.RESULT_GEOJSON.exists():
            st.download_button(
                label="Download Compliance Scores (GeoJSON)",
                data=contracts.RESULT_GEOJSON.read_bytes(),
                file_name="compliance_scores.geojson",
                mime="application/geo+json",
            )
    with d2:
        report_dir = contracts.RESULT_DIR / "reports"
        pdfs = sorted(report_dir.glob("*.pdf")) if report_dir.exists() else []
        if pdfs:
            latest_pdf = pdfs[-1]
            st.download_button(
                label=f"Download Inspection Report ({latest_pdf.name})",
                data=latest_pdf.read_bytes(),
                file_name=latest_pdf.name,
                mime="application/pdf",
            )

    brief_path = contracts.RESULT_DIR / "briefs" / f"{selected_mine_id}.json"
    if brief_path.exists():
        try:
            brief = json.loads(brief_path.read_text(encoding="utf-8"))
            st.markdown("---")
            st.subheader("Automated Inspection Brief")
            st.json(brief)
        except Exception:
            pass

    st.caption(
        "**Satellite-Triage Disclaimer (Provisional / Uncalibrated):** Scores and indices are generated from "
        "10 m Sentinel-2 L2A composites (`Nov-Dec 2024` vs. `Nov-Dec 2026`) using provisional spectral thresholds "
        "not yet calibrated against laboratory field samples. Intended strictly for regulatory triage and field-inspection "
        "prioritization by MPCB / Forest / District authorities, not as standalone legal proof."
    )
