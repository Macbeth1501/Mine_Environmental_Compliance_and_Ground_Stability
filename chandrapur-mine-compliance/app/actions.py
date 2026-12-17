"""Dashboard buttons that run the existing scripts: refresh the scores and make the PDF report.

Owner: Rochan (the dashboard itself is Adhishree's). Adds no analysis: each button runs the same
command you would type, as a separate process, so a failure cannot crash the dashboard.

    from app.actions import render_actions
    render_actions()          # call near the top of streamlit_app.py, BEFORE the scores file is read

The slow raster step (Module 1 and 2 maps) is deliberately not a button: those are pre-built files.
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# label -> list of commands, run in order; stop at the first failure
ACTIONS = {
    "scores": [["-m", "scripts.run_compliance"], ["-m", "scripts.write_manifest"]],
    "report": [["-m", "scripts.run_report"]],
}
TIMEOUT_S = 180


def run_action(name: str) -> tuple[bool, str, float]:
    """Run one action. Returns (succeeded, message, seconds). The message is short and plain."""
    start = time.perf_counter()
    for args in ACTIONS[name]:
        try:
            proc = subprocess.run(
                [sys.executable, *args], cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=TIMEOUT_S
            )
        except subprocess.TimeoutExpired:
            return False, f"`{' '.join(args)}` took longer than {TIMEOUT_S} s and was stopped.", time.perf_counter() - start
        if proc.returncode != 0:
            tail = "\n".join((proc.stderr or proc.stdout).strip().splitlines()[-6:])
            return False, f"`{' '.join(args)}` failed:\n{tail}", time.perf_counter() - start
    return True, "Done.", time.perf_counter() - start


def render_actions() -> None:
    """Two buttons. After a success the page reloads so new scores and the new PDF appear."""
    with st.expander("Update results (needs the saved maps, no internet)", expanded=False):
        c1, c2 = st.columns(2)
        if c1.button("Refresh scores", key="act_scores", help="Re-runs the scorecard and the run record. A few seconds."):
            with st.spinner("Calculating scores..."):
                ok, msg, secs = run_action("scores")
            st.session_state["action_result"] = (ok, f"Scores refreshed in {secs:.0f} s." if ok else msg)
            if ok:
                st.rerun()
        if c2.button("Generate inspection report", key="act_report", help="Makes the PDF from the current scores. About 10 s."):
            with st.spinner("Building the PDF report..."):
                ok, msg, secs = run_action("report")
            st.session_state["action_result"] = (ok, f"Report made in {secs:.0f} s. Use the download button below." if ok else msg)
            if ok:
                st.rerun()
        result = st.session_state.get("action_result")
        if result:
            (st.success if result[0] else st.error)(result[1])
