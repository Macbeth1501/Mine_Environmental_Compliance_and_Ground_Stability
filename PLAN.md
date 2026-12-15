# Delivery Plan: Today (15 Dec 2026) to Tomorrow Night (16 Dec 2026)

Three people: **Rochan** (imagery to rasters), **Adhishree** (polygons and rasters to scores, plus the dashboard page and map), **Bhavna** (scorecard, reports, checks and demo materials). Who owns which file: SPDD 0.4. Who waits on whom: SPDD 0.10.

Deadline: **16 Dec, night.** Hard code freeze at **16 Dec 18:00**; the last hours are for the demo and offline test only.

Branches (SPDD 0.11): personal branch `<name>/<task>` from `dev`, pull request into `dev`, Rochan verifies and merges `dev` into `main`. Never commit directly to `main` or `dev`.

Rules: one step at a time; each person edits only their own files; one author per commit; small pull requests; update `PROGRESS_LOG.md` and `DEVIATIONS.md` after each step; mock files first, real files at the merge point; a missing optional file is skipped, never a crash. If a block slips, use the cut list at the bottom instead of moving the freeze.

## Who starts first
Three independent starts tonight:
1. **Rochan:** composites (running), then WorldCover, DEM and slope.
2. **Adhishree:** mock results file (unblocks Bhavna), then water reaches.
3. **Bhavna:** setup and smoke test, then the scorecard table on the mock results file.

## Handoffs

| # | From | To | What | Needed by | If late |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H1 | Adhishree | Bhavna | Results schema and mock results file | 15 Dec, about 2 h after start | Bhavna uses a hand-made dummy table for layout |
| H2 | Rochan | Everyone | `s2_live_10b.tif`, `quality_clear.tif` | 15 Dec night | Others keep using mocks |
| H3 | Adhishree | Rochan | Water reaches and outfall polygon | 16 Dec 10:00 | Module 2 is checked at the pit sumps only |
| H4 | Rochan | Adhishree | Real `m1_*` and `m2_*` rasters | 16 Dec 13:00 | Adhishree stays on mocks |
| H5 | Adhishree | Bhavna | Real `compliance_scores` | 16 Dec 16:00 | Scorecard shows the mock result |

## Day 1: Mon 15 Dec (remaining hours)

| Block | Rochan | Adhishree | Bhavna |
| :--- | :--- | :--- | :--- |
| **Now** | Composite run in progress; commit docs; check the run | Pull `dev`, set up env, smoke test; confirm or change `contracts.RESULT_COLUMNS` | Accept invite, clone, set up env, smoke test |
| **Evening** | WorldCover, DEM and slope rasters (`src/ingest/ancillary.py`); Module 1 full-grid run once composites exist | Mock results file (**H1**), then water reaches and the Durgapur outfall polygon | Scorecard table on the mock results (`app/scorecard.py`) |
| **Night** | Composites verified (**H2**); Module 1 checks at all five mines | `make_mock_outputs.py`; zonal statistics and upstream/downstream deltas on mocks | KPI cards and risk colours on the mock results |
| Sleep | | | |

Done tonight when: composites pass `check_raster`; mock results file exists; Module 1 rasters exist; fusion runs on mocks; the scorecard renders the mock.

## Day 2: Tue 16 Dec

| Time | Rochan | Adhishree | Bhavna |
| :--- | :--- | :--- | :--- |
| **08:00-10:00** | Tile engine; start Module 2 (water mask, FI_RB, NDTI, hue) | Compliance score, MVP mode stamp, risk categories; deliver reaches and outfall (**H3**) | PDF brief from the mock results (`src/reporting/`) |
| **10:00-13:00** | Module 2 continued; Prithvi water layer; AMD go/no-go check | Monte Carlo interval; bank-ochre statistic; map page (`app/streamlit_app.py`, `app/map_view.py`) | GeoJSON export; start MPCB notice check |
| **13:00-14:00** | **Merge point:** all three open pull requests into `dev` and pull `dev` (**H4**); Rochan runs the verification gate and merges `dev` into `main` | | |
| **14:00-16:00** | Full raster run on live data; threshold calibration; bank-ochre raster only if on schedule | Real rasters through the score; `run_compliance.py` (**H5** by 16:00) | Real results in the scorecard and PDF |
| **16:00-18:00** | Raster sanity checks (Padmapur low; cropland and water not flagged as coal); hardware profiling | Cross-site sanity check of the scores; offline cache of basemap and overlays | Offline (Wi-Fi off) test; README |
| **18:00** | **Code freeze.** Rochan verifies `dev` and merges it into `main` | | |
| **18:00-21:00** | Model and hardware slide content | Regulatory story content | Slide assembly, demo video |
| **21:00-night** | Final fixes only (through `dev`); Rochan merges to `main` and tags `v1.0` | Final rehearsal | Final rehearsal; submit |

Done by 13:00: real `m1_*` and `m2_*` rasters for the full AOI. Done by 16:00: five real scores. Done by 18:00: PDF and GeoJSON generate, dashboard runs from local caches.

## Open items (anyone, no blockers)
- Official TATR ESZ KML (Adhishree). The placeholder box covers 92% of Padmapur until then.
- MPCB 14 Jan 2025 notice (Bhavna). If not found by 14:00 on 16 Dec, remove it from the demo script.
- Make the GitHub repository private (Rochan), after the submission rules are checked.
- Padmapur and Lalpeth identity, and the Bhatadi lease shape (Adhishree).

## Cut list (apply in this order if behind)
1. Bank-ochre raster (keep only the SPDD note).
2. Prithvi water layer (MNDWI/AWEI only).
3. Spectral diagnostics tab and before/after swipe.
4. Monte Carlo confidence interval (show the score only).
5. Baseline epoch for Module 1.

**Never cut:** common grid and contract, water-first dust gate, Module 1 and Module 2 rasters, five-mine ranking, "insufficient data" handling, the satellite-triage disclaimer, the offline run.
