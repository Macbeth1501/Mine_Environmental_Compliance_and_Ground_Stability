"""Per-mine KPI scorecard, ranking table, download buttons, and optional brief panel.

Owner: Adhishree (SPDD Section 0.4).
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.common import contracts

UNCONFIRMED_MINES = {"padmapur_oc", "hindustan_lalpeth_oc"}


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


def render_scorecard(df: pd.DataFrame, selected_mine_id: str) -> None:
    """Render selected mine KPIs, ranked compliance table, disclaimer, and downloads."""
    ranked = df.sort_values(by="crs_total", ascending=False, na_position="last").reset_index(drop=True)
    sel = ranked[ranked["mine_id"] == selected_mine_id].iloc[0]

    outline_tag = " — Unconfirmed Outline (Q5)" if selected_mine_id in UNCONFIRMED_MINES else ""
    st.subheader(f"Selected Mine Scorecard: {sel['name']}{outline_tag}")

    # Monte Carlo interval text
    if pd.notna(sel["crs_ci_low"]) and pd.notna(sel["crs_ci_high"]):
        ci_text = f"90% MC Interval: [{sel['crs_ci_low']:.1f}, {sel['crs_ci_high']:.1f}] ({sel['confidence_tier']} confidence)"
    else:
        ci_text = "90% MC Interval: no data"

    st.markdown(
        f"**Risk Category:** {_risk_badge(str(sel['risk_category']))} &nbsp;&nbsp;|&nbsp;&nbsp; "
        f"**Mode:** `{sel['mode_stamp']}` &nbsp;&nbsp;|&nbsp;&nbsp; {ci_text}",
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Compliance Risk Score", _fmt(sel["crs_total"], " / 100", 1))
    c2.metric("M1 Air/Canopy (S1)", _fmt(sel["s1_score"], "", 1))
    c3.metric("M2 Water/AMD (S2)", _fmt(sel["s2_score"], "", 1))
    c4.metric("Green Belt (500 m)", _fmt(sel["green_belt_pct"], "%", 1), delta="Norm: 33.0%", delta_color="off")
    c5.metric("Dust Plume (500 m)", _fmt(sel["dust_500m_ha"], " ha", 2))
    c6.metric("Water Status", "No M2 Data" if sel["water_status"] == "insufficient data" else "OK")

    if str(sel["water_status"]) == "ok":
        w1, w2, w3, w4 = st.columns(4)
        w1.metric("Delta Ferric Iron (FI_RB)", _fmt(sel["delta_fi_rb"], "", 3))
        w2.metric("Delta Hue Angle (deg)", _fmt(sel["delta_alpha_deg"], " deg", 2))
        w3.metric("Upstream Water Pixels", int(sel["up_water_px"]))
        w4.metric("Downstream Water Pixels", int(sel["down_water_px"]))
    else:
        st.info(
            f"Water & AMD indicators for **{sel['name']}**: `insufficient data` "
            f"(upstream px: {int(sel['up_water_px'])}, downstream px: {int(sel['down_water_px'])})."
        )

    st.markdown("---")
    st.subheader("Five-Mine Compliance Ranking (Sorted by Total Risk Score)")

    display_rows = []
    for idx, r in ranked.iterrows():
        m_label = f"{r['name']} (unconfirmed)" if r["mine_id"] in UNCONFIRMED_MINES else r["name"]
        mc_str = (
            f"[{r['crs_ci_low']:.1f}, {r['crs_ci_high']:.1f}]"
            if pd.notna(r["crs_ci_low"]) and pd.notna(r["crs_ci_high"])
            else "no data"
        )
        display_rows.append(
            {
                "Rank": idx + 1,
                "Mine": m_label,
                "Risk Category": r["risk_category"],
                "CRS Total": _fmt(r["crs_total"], "", 1),
                "90% MC Interval": mc_str,
                "M1 (S1)": _fmt(r["s1_score"], "", 1),
                "M2 (S2)": _fmt(r["s2_score"], "", 1),
                "Green Belt %": _fmt(r["green_belt_pct"], "%", 1),
                "Dust 500m (ha)": _fmt(r["dust_500m_ha"], "", 2),
                "Delta FI_RB": _fmt(r["delta_fi_rb"], "", 3),
                "Water Status": r["water_status"],
            }
        )
    st.dataframe(pd.DataFrame(display_rows), width="stretch", hide_index=True)

    # Download buttons (GeoJSON + PDF when available)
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

    # Optional agentic inspection brief (shown only if file exists, SPDD 0.12)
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
        "10 m Sentinel-2 L2A composites (`Nov–Dec 2024` vs. `Nov–Dec 2026`) using provisional spectral thresholds "
        "not yet calibrated against laboratory field samples. Intended strictly for regulatory triage and field-inspection "
        "prioritization by MPCB / Forest / District authorities, not as standalone legal proof."
    )


