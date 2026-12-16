# Delivery Plan: to 16 Dec 2026 night

Three people: **Rochan** (imagery to rasters, PDF report, integration), **Adhishree** (polygons and rasters to scores, full dashboard), **Bhavna** (research and documentation). Who owns which file: SPDD 0.4. Who waits on whom: SPDD 0.10.

Deadline: **16 Dec, night.** Hard code freeze at **16 Dec 18:00**; the last hours are for the demo and offline test only.

Branches (SPDD 0.11): personal branch `<name>/<task>` from `dev`, pull request into `dev`, Rochan verifies and merges `dev` into `main`. Never commit directly to `main` or `dev`.

Rules: one step at a time; each person edits only their own files; one author per commit; small pull requests; update `PROGRESS_LOG.md` and `DEVIATIONS.md` after each step; mock files first, real files at the merge point; a missing optional file is skipped, never a crash. If a block slips, use the cut list at the bottom instead of moving the freeze.

## Already done (15 Dec to early 16 Dec)
- Mine outlines fixed (OpenStreetMap polygons).
- Interface contract agreed; mock results and mock rasters available.
- Live and baseline Sentinel-2 composites built for the full area and checked.
- Module 1 code written and tested on Durgapur.

## Handoffs

| # | From | To | What | Needed by | If late |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H1 | Adhishree | Rochan | Results schema and mock results file | Done | n/a |
| H2 | Rochan | Everyone | `s2_live_10b.tif`, `quality_clear.tif` | Done | n/a |
| H3 | Adhishree | Rochan | Water reaches and outfall polygon | 16 Dec 10:00 | Module 2 is checked at the pit sumps only |
| H4 | Rochan | Adhishree | Real `m1_*` and `m2_*` rasters | 16 Dec 13:00 | Adhishree stays on mocks |
| H5 | Adhishree | Rochan, Bhavna | Real `compliance_scores` | 16 Dec 16:00 | PDF, scorecard and slides use the mock result, labelled as mock |
| H6 | Bhavna | Adhishree | TATR boundary source and research notes on the mines | 16 Dec 12:00 | Placeholder boundary stays, labelled as placeholder |

## Schedule: Tue 16 Dec

| Time | Rochan | Adhishree | Bhavna |
| :--- | :--- | :--- | :--- |
| **08:00-10:00** | Module 1 full-grid run and checks; WorldCover, DEM and slope; start Module 2 | Water reaches and outfall polygon (**H3**); compliance score, MVP mode stamp, risk categories | MPCB notice check; TATR boundary source |
| **10:00-13:00** | Tile engine; Module 2 (water mask, FI_RB, NDTI, hue); Prithvi water layer; AMD go/no-go check | Monte Carlo interval; bank-ochre statistic; map page and scorecard on mock results | Notes on the five mines, including Padmapur and Lalpeth identity (**H6** by 12:00); data sources and references |
| **13:00-14:00** | **Merge point:** open pull requests into `dev` and pull `dev` (**H4**); Rochan runs the verification gate and merges `dev` into `main` | | |
| **14:00-16:00** | Full raster run; threshold calibration; PDF report on the mock results; bank-ochre raster only if on schedule | Real rasters through the score; `run_compliance.py` (**H5** by 16:00); GeoJSON and PDF download buttons | Slide draft; demo script |
| **16:00-18:00** | PDF with real results; raster sanity checks; hardware profiling; offline (Wi-Fi off) test | Real results in the scorecard and map; cross-site sanity check; offline cache of basemap and overlays | README text; judge Q&A sheet |
| **18:00** | **Code freeze.** Rochan verifies `dev` and merges it into `main` | | |
| **18:00-21:00** | Model and hardware slide content | Regulatory story content; record the dashboard walkthrough with Bhavna | Final slides with real numbers and screenshots; demo video |
| **21:00-night** | Final fixes only (through `dev`); Rochan merges to `main` and tags `v1.0` | Final rehearsal | Final rehearsal; submission documents |

Done by 13:00: real `m1_*` and `m2_*` rasters for the full AOI. Done by 16:00: five real scores. Done by 18:00: PDF and GeoJSON generate, dashboard runs from local caches.

## Open items (no blockers)
- Official TATR ESZ KML: source found by Bhavna, added to the map by Adhishree. The placeholder box covers 92% of Padmapur until then.
- MPCB 14 Jan 2025 notice (Bhavna). If not found by 14:00 on 16 Dec, remove it from the demo script.
- Padmapur and Lalpeth identity, and the Bhatadi lease shape (research: Bhavna; polygon changes: Adhishree).
- Make the GitHub repository private (Rochan), after the submission rules are checked.

## Optional, only if time permits: agentic inspection briefs
An extra layer on top of the finished project: an investigator agent and a verifier agent, coordinated by a plain-Python orchestrator, write a short inspection brief per mine. Design: SPDD 0.12.

**The project works with or without it.** Nothing in the schedule above depends on it, and no task above waits for it.

Start only if real scores are showing in the dashboard by **14:00 on 16 Dec**; otherwise it becomes a roadmap slide.

| Phase | What | Who | Time |
| :--- | :--- | :--- | :--- |
| A | Investigator with two read-only tools, one mine, in the terminal | Rochan | 1.5 h |
| B | Verifier and orchestrator loop, all five mines | Rochan | 1.5 h |
| C | Show the brief in the dashboard and PDF, only when its file exists | Adhishree (dashboard), Rochan (PDF) | 1 h |

It does not move the 18:00 freeze. If it is not working by then, it is left out.

## Cut list (apply in this order if behind)
0. Agentic inspection briefs (first thing to drop).
1. Bank-ochre raster (keep only the SPDD note).
2. Prithvi water layer (MNDWI/AWEI only).
3. Spectral diagnostics tab and before/after swipe.
4. Monte Carlo confidence interval (show the score only).
5. Baseline epoch for Module 1.

**Never cut:** common grid and contract, water-first dust gate, Module 1 and Module 2 rasters, five-mine ranking, "insufficient data" handling, the satellite-triage disclaimer, the offline run.
