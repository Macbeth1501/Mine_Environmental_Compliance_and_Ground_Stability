"""Chandrapur Mine Environmental Compliance & Ground Stability Dashboard.

Owner: Adhishree (SPDD Section 0.4). Run via: streamlit run app/streamlit_app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config.env_guards  # noqa: E402, F401
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402
from streamlit_folium import st_folium  # noqa: E402

from app.map_view import build_compliance_map  # noqa: E402
from app.scorecard import render_scorecard  # noqa: E402
from src.common import contracts  # noqa: E402

st.set_page_config(
    page_title="Chandrapur Mine Environmental Compliance",
    layout="wide",
)

st.title("Chandrapur Coal Mine Environmental Compliance & Ecological Triage")
st.caption("Sentinel-2 Multi-Temporal Triage | Erai & Wardha Basin | Tadoba-Andhari (TATR) ESZ Buffer")

if not contracts.RESULT_CSV.exists():
    st.error("compliance_scores.csv not found. Run `python scripts/run_compliance.py` first.")
    st.stop()

df = pd.read_csv(contracts.RESULT_CSV)

with st.sidebar:
    st.header("Mine & Map Controls")
    mine_options = dict(zip(df["mine_id"], df["name"]))
    selected_mine = st.selectbox(
        "Select Coal Mine",
        options=list(mine_options.keys()),
        format_func=lambda mid: f"{mine_options[mid]} ({mid})",
    )
    online_tiles = st.checkbox(
        "Enable Internet Basemap Tiles (Optional)",
        value=False,
        help="Keep unchecked for 100% offline local demo operation.",
    )
    st.markdown("---")
    st.markdown("**Risk Tier Thresholds**")
    st.markdown("- **Low:** `0 – 39.9`")
    st.markdown("- **Watch:** `40.0 – 69.9`")
    st.markdown("- **Critical:** `70.0 – 100` (`+15` AMD override)")

fmap = build_compliance_map(df, selected_mine_id=selected_mine, use_online_basemap=online_tiles)
map_state = st_folium(fmap, width=None, height=540, returned_objects=["last_object_clicked_tooltip"])

st.markdown("---")
render_scorecard(df, selected_mine_id=selected_mine)
