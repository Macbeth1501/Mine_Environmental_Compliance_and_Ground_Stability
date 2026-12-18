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
import streamlit.components.v1 as components  # noqa: E402

from app.map_view import build_compliance_map, render_offline_map_html  # noqa: E402
from app.scorecard import UNCONFIRMED_MINES, render_scorecard  # noqa: E402
from src.common import contracts  # noqa: E402
from app.actions import render_actions

st.set_page_config(
    page_title="Chandrapur Mine Environmental Compliance",
    layout="wide",
)

st.title("Chandrapur Coal Mine Environmental Compliance & Ecological Triage")
st.caption("Sentinel-2 Multi-Temporal Triage | Erai & Wardha Basin | Tadoba-Andhari (TATR) ESZ Buffer")

render_actions()
if not contracts.RESULT_CSV.exists():
    st.info("No scores yet. Use Refresh scores.")
    st.stop()

df = pd.read_csv(contracts.RESULT_CSV)

with st.sidebar:
    st.header("Mine & Map Controls")
    mine_options = dict(zip(df["mine_id"], df["name"]))
    selected_mine = st.selectbox(
        "Select Coal Mine",
        options=list(mine_options.keys()),
        format_func=lambda mid: (
            f"{mine_options[mid]} ({mid} - outline unconfirmed)"
            if mid in UNCONFIRMED_MINES
            else f"{mine_options[mid]} ({mid})"
        ),
    )
    online_tiles = st.checkbox(
        "Enable Internet Basemap Tiles (Optional)",
        value=False,
        help="Keep unchecked for 100% offline local demo operation (zero external network calls).",
    )
    st.markdown("---")
    st.markdown("**Risk Tier Thresholds (SPDD)**")
    st.markdown("- **Low:** `0 to 49.9`")
    st.markdown("- **Watch:** `50.0 to 79.9`")
    st.markdown("- **Critical:** `80.0 to 100` (`+15` red-brown water colour override)")

fmap = build_compliance_map(df, selected_mine_id=selected_mine, use_online_basemap=online_tiles)
map_html = render_offline_map_html(fmap, use_online_basemap=online_tiles)
components.html(map_html, height=560, scrolling=False)

st.markdown("---")
render_scorecard(df, selected_mine_id=selected_mine)

st.markdown("---")
st.subheader("Analyse a mine")
try:
    from src.analyse import ANALYSES, MINES, analyse  # noqa: E402

    c_mine, c_kind = st.columns(2)
    mine = c_mine.selectbox("Mine", list(MINES), format_func=MINES.get, key="analyse_mine")
    kind = c_kind.selectbox("Analysis", list(ANALYSES), format_func=ANALYSES.get, key="analyse_kind")
    if st.button("Analyse"):
        with st.spinner("Analysing..."):
            res = analyse(mine, kind)
        left, right = st.columns([2, 1])
        left.image(res["image"])
        for label, value in res["numbers"].items():
            right.metric(label, value)
        right.caption(res["note"])
        right.caption(f"Computed live in {res['seconds']} s")
except ImportError:
    st.info("Live per-mine raster analysis (`src/analyse.py` + `data/raw_stac/` GeoTIFFs) pending merge from `dev`.")
except FileNotFoundError as exc:
    st.warning(f"Missing raw STAC raster for live analysis: {exc}")
