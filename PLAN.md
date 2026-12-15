# Delivery Plan: Today (15 Dec 2026) to Tomorrow Night (16 Dec 2026)

Three people: **Rochan** (imagery to rasters), **Adhishree** (polygons and rasters to scores), **Bhavna** (dashboard, reports, supporting layers, verification). Who owns which file: SPDD 0.4. Who waits on whom: SPDD 0.10.

Deadline: **16 Dec, night.** Hard code freeze at **16 Dec 18:00**; the last hours are for the demo and offline test only.

Branches (SPDD 0.11): personal branch `<name>/<task>` from `dev`, pull request into `dev`, Rochan verifies and merges `dev` into `main`. Never commit directly to `main` or `dev`.

Rules: one step at a time; each person edits only their own files; one author per commit; small pull requests; update `PROGRESS_LOG.md` and `DEVIATIONS.md` after each step; mock files first, real files at the merge point; a missing optional file is skipped, never a crash. If a block slips, use the cut list at the bottom instead of moving the freeze.

## Who starts first
Three independent starts tonight:
1. **Rochan:** composites (the base for everything he does later).
2. **Adhishree:** results schema and mock file (unblocks Bhavna), then water reaches.
3. **Bhavna:** setup, then WorldCover and DEM (no dependencies), then the dashboard on the mock file.

## Handoffs

| # | From | To | What | Needed by | If late |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H1 | Adhishree | Bhavna | Results schema and mock results file | 15 Dec, about 2 h after start | Bhavna uses her own dummy data for layout |
| H2 | Rochan | Everyone | `s2_live_10b.tif`, `quality_clear.tif` | 15 Dec night | Others keep using mocks |
| H3 | Bhavna | Rochan | `worldcover_2021.tif` | 16 Dec 10:00 | Module 1 runs without the cropland mask |
| H4 | Adhishree | Rochan | Water reaches and outfall polygon | 16 Dec 10:00 | Module 2 is checked at the pit sumps only |
| H5 | Rochan | Adhishree, Bhavna | Real `m1_*` and `m2_*` rasters | 16 Dec 13:00 | Everyone stays on mocks |
| H6 | Adhishree | Bhavna | Real `compliance_scores` | 16 Dec 16:00 | Dashboard shows the mock result |

## Day 1: Mon 15 Dec (remaining hours)

| Block | Rochan | Adhishree | Bhavna |
| :--- | :--- | :--- | :--- |
| **Now** | Merge state check, then start I1 | Pull `dev`, set up env, smoke test; confirm or change `contracts.RESULT_COLUMNS` | Accept invite, clone, set up env, smoke test |
| **Evening (3 h)** | **I1:** `src/ingest/composite.py` (mosaic of four tiles, -1000 offset, cloud mask, live and baseline medians, `quality_clear`); test on a window around Durgapur first | Results schema and mock file (**H1**), then water reaches and the Durgapur outfall polygon | `src/ingest/ancillary.py`: WorldCover, DEM, slope on the common grid |
| **Night (2 h)** | Run composites for the full AOI (**H2**) | `make_mock_outputs.py`; zonal statistics and upstream/downstream deltas on mocks | Dashboard skeleton on the mock results: map, ranking table |
| Sleep | | | |

Done tonight when: composites pass `check_raster`; mock results file exists; WorldCover, DEM and slope pass `check_raster`; fusion runs on mocks; dashboard renders the mock.

## Day 2: Tue 16 Dec

| Time | Rochan | Adhishree | Bhavna |
| :--- | :--- | :--- | :--- |
| **08:00-10:00** | Tile engine; Module 1 spectral part (water mask first, albedo-gated FCD, NDRE, green-belt) | Compliance score, MVP mode stamp, risk categories | Combined map + scorecard tab linked by `mine_id`; start Monte Carlo (`monte_carlo.py`) |
| **10:00-13:00** | Module 2: MNDWI/AWEI water, FI_RB, NDTI, hue; Prithvi water layer; AMD go/no-go check (**H3, H4 needed here**) | Bank-ochre zonal stat, `run_compliance.py`; deliver reaches and outfall (**H4**) | PDF brief and GeoJSON export; start MPCB notice and source checks |
| **13:00-14:00** | **Merge point:** all three open pull requests into `dev` and pull `dev` (**H5**); Rochan runs the verification gate and merges `dev` into `main` | | |
| **14:00-16:00** | Full raster run on live data; threshold calibration on real pixels; bank-ochre raster only if on schedule | Real rasters through the score (**H6** by 16:00) | Real rasters and scores in the dashboard; spectral tab |
| **16:00-18:00** | Raster sanity checks (Padmapur low; cropland and water not flagged as coal) | Cross-site sanity check of the scores | Hardware profiling; offline cache of basemap and overlays |
| **18:00** | **Code freeze.** Rochan verifies `dev` and merges it into `main` | | |
| **18:00-21:00** | Model and hardware slide content | Regulatory story content | Slide assembly, demo video, Wi-Fi-off test, README |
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
