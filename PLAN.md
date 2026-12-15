# Delivery Plan: Today (15 Dec 2026) to Tomorrow Night (16 Dec 2026)

Deadline: **16 Dec, night.** Hard code freeze at **16 Dec 18:00**; the last hours are for the demo and offline test only.

Rules: one step at a time, Rochan and Adhishree each work only in their own files (SPDD 0.4), one author per commit, small pull requests, update `PROGRESS_LOG.md` and `DEVIATIONS.md` after each step. If a block slips, apply the cut list at the bottom instead of moving the freeze.

## Day 1: Mon 15 Dec (remaining hours)

| Block | Rochan | Adhishree | Done when |
| :--- | :--- | :--- | :--- |
| **Now (about 1 h)** | Fix mine outlines: run OSM fetch, rebuild `chandrapur_zones.gpkg` with `build_vectors.py` changes, verify no overlaps; commit on `rochan/fix-mine-outlines` | Pull `main`, set up the conda env from `ADHISHREE_SETUP.md`, run the smoke test | Outlines in the GeoPackage; her env runs |
| **Evening (3 h)** | **I1:** `src/ingest/composite.py`: four-tile mosaic, -1000 offset, cloud mask, live and baseline median composites, `quality_clear.tif`. Test on a window around Durgapur first | Water reaches (problem 1): trace or build reaches from the water mask; Durgapur outfall polygon. Start `scripts/make_mock_outputs.py` | `s2_live_10b.tif`, `s2_baseline_10b.tif`, `quality_clear.tif` pass `check_raster`; reaches are mostly water |
| **Night (2 h)** | **I2:** WorldCover and DEM on the common grid; run `composite.py` for the full AOI (run while Adhishree continues) | Mock rasters finished; zonal statistics and upstream/downstream deltas on mocks (`src/fusion/`) | Full-AOI inputs on disk; fusion runs on mock rasters |
| Sleep | | | |

## Day 2: Tue 16 Dec

| Time | Rochan | Adhishree | Done when |
| :--- | :--- | :--- | :--- |
| **08:00-10:00** | **Tile engine** (`src/engine/`): windowed reads, batch loop, `flush_gpu()`; **Module 1** spectral part: NDVI, NDRE, water mask first, albedo-gated FCD, green-belt | Compliance score (`scoring.yaml`), MVP mode stamp, Monte Carlo (simple) | `m1_fcd.tif`, `m1_greenbelt.tif`, `m1_ndre_anomaly.tif` exist and look right at all five mines |
| **10:00-13:00** | **Module 2:** MNDWI/AWEI water, FI_RB, NDTI, hue; Prithvi water as `ai_prithvi_water.tif`; AMD go/no-go check at the Durgapur outfall and pit sumps | Dashboard skeleton: combined map + scorecard tab (linked by `mine_id`), ranking table, mock data | `m2_*.tif` written; go/no-go result recorded (if no separable signal, Module 2 becomes pit-sump and receiving-water monitoring) |
| **13:00-14:00** | Break and merge: both open pull requests, pull each other's `main` | | `main` has real rasters and real polygons |
| **14:00-16:00** | `scripts/run_rasters.py` end to end on live data; threshold calibration on real pixels (`thresholds.yaml`); `m2_bank_ochre.tif` with 30 m gate (experimental; skip if behind) | Real rasters through fusion and score; five scorecards; swipe/layer controls; spectral diagnostics tab | `run_mvp_pipeline.py` produces a score for all five mines |
| **16:00-18:00** | Sanity check: Padmapur ranks low, Black Cotton Soil and water not flagged as coal; hardware profile (peak RAM and VRAM) | PDF brief and GeoJSON export; offline cache of basemap and overlays | **Code freeze 18:00**; PDF and GeoJSON generate |
| **18:00-21:00** | Demo slides: models, hardware, honest limits | Demo flow and video; regulatory story; run the whole demo with Wi-Fi off | Offline demo runs start to finish |
| **21:00-night** | Final bug-fix only, tag `v1.0`, tidy README | Final rehearsal | Submitted |

## Open items that can be done in parallel (either person, no blockers)

- Official TATR ESZ KML (Adhishree). Until then the box is a placeholder and Padmapur's relationship to it is flagged as unconfirmed.
- MPCB 14 Jan 2025 notice: if no source is found by 14:00 on 16 Dec, remove it from the demo script (Adhishree).
- Make the GitHub repository private (Rochan), after the submission rules are checked.

## Cut list (apply in this order if behind)

1. Bank-ochre raster (keep only the SPDD note).
2. Prithvi water layer (use MNDWI/AWEI only).
3. Spectral diagnostics tab and before/after swipe.
4. Monte Carlo confidence interval (show the score only).
5. Baseline epoch for Module 1 (use live epoch plus upwind control only).

**Never cut:** common grid and contract, water-first dust gate, Module 1 and Module 2 rasters, five-mine ranking, "insufficient data" handling, satellite-triage disclaimer, offline run.

## Checkpoints

| When | Check |
| :--- | :--- |
| 15 Dec night | Composites exist; outlines fixed; fusion works on mock rasters |
| 16 Dec 13:00 | Module 1 and Module 2 rasters exist for the full AOI |
| 16 Dec 16:00 | End-to-end run gives five scores |
| 16 Dec 18:00 | Code freeze |
