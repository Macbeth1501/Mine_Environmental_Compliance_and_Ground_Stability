"""Make the PDF inspection report from the saved scores and rasters. Owner: Rochan.

    python -m scripts.run_report                      # all five mines -> data/outputs/reports/inspection_report.pdf
    python -m scripts.run_report ghugus_oc            # one mine only (cover page and that mine)
    python -m scripts.run_report -o some/where.pdf

Reads data/outputs/compliance_scores.csv, the saved rasters and the vector zones. Writes only the PDF.
"""
import config.env_guards  # noqa: F401

import argparse
import time
from pathlib import Path

from src.common import contracts as C
from src.reporting.pdf_report import build_report

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mines", nargs="*", help="mine ids to include (default: all five, highest score first)")
    parser.add_argument("-o", "--out", default=str(C.RESULT_DIR / "reports" / "inspection_report.pdf"))  # the dashboard offers PDFs from this folder
    args = parser.parse_args()
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    results = build_report(args.out, args.mines or None)
    for mine_id, m in results.items():
        print(f"{mine_id:22s} coal/dust {m['dust_ha']:6.0f} ha   tree loss {m['lost_ha']:5.0f} ha of {m['green2024_ha']:5.0f}")
        for key in ("p_dust", "p_water", "p_loss"):
            p = m[key]
            print(f"    {key[2:]:6s}", "none found" if p is None else f"{p['lat']:.5f}, {p['lon']:.5f}   {p['text']}")
    print(f"\nWrote {args.out} in {time.perf_counter() - start:.0f} s")
