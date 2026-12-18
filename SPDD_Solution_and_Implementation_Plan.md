# Chandrapur Mine Environmental Compliance and Ground Stability: Complete System Design Document and Implementation Plan

**Problem Statement:** P6 — Mine Environmental Compliance and Ground Stability (`M6 + M9 + M10`)
**Target Geography:** Open-Cast Coal Mining Belt of Chandrapur District, Maharashtra, India (`19.57 N to 20.10 N, 79.05 E to 79.40 E`; 2,150.3 km2; `EPSG:32644`)
**Target Stakeholders:** Maharashtra Pollution Control Board (MPCB), Chandrapur District Administration (District Mineral Foundation, DMF), Maharashtra Forest Department
**Budget Mandate:** $0 (100% Free Open-Access Archives, Open-Source Libraries, and Open-Weight Models)
**Hardware Ceiling:** Windows 11 | Intel Core i7 | 16 GB System RAM (Peak < 12.0 GB; Modeled 7.98 GB) | NVIDIA RTX 3050 Laptop GPU 4 GB VRAM (Peak <= 3.50 GB; Modeled <= 2.58 GB)
**Delivery Strategy:** 2-Module Live 48-Hour MVP (**Module 1: Coal Dust & Green-Belt** + **Module 2: AMD & Water Shift**) + 2 Drop-In Phase-2 Plug-Ins (**Module 3: InSAR/DEM OB Stability** + **Module 4: PAN-Sharpened Encroachment**)
**Revision:** 2 (read Part 0 first: status, corrections, team division and interface contract)

---

# PART 0: REVISION 2 — CURRENT STATUS, CORRECTIONS AND TEAM PLAN

**Revision date:** 15 December 2026. **Where Part 0 disagrees with later text, Part 0 wins.** The pre-revision document is kept as `SPDD_v1_original_backup.md`. Changes are tracked in `DEVIATIONS.md`; day-to-day status is in `PROGRESS_LOG.md`.

## 0.1 Current Status

**Updated 17 December 2026** (the table of 15 December is replaced; history is in `PROGRESS_LOG.md`).

| Item | State |
| :--- | :--- |
| Environment, CUDA FP16, remote COG read | Done |
| Models staged | Prithvi-Sen1Floods11 loads, runs offline and was run on our images as a water cross-check (73% overlap with our water map; not in the score). Clay v1.5 dropped from the MVP |
| Vector stack | Done: OSM mine outlines (Padmapur and Lalpeth unconfirmed), traced river stretches, 500 m rings, official Tadoba ESZ boundary |
| Imagery ingestion and composites | Done: live (Nov-Dec 2026) and baseline (Nov-Dec 2024), full area, contract checked |
| Module 1 and Module 2 | Done on the full area, both years. Checked on 371 hand-labelled points (water 97% and healthy trees 100% right when flagged; coal about 8 in 10) |
| Scores, Monte Carlo, dashboard | Done (Adhishree). All five mines currently Low. Water score is the iron term alone; bands Low below 50, Watch 50 to 79.9, Critical 80 and above |
| PDF inspection report, posters, README, run manifest | Done (Rochan) |
| Modules 3 and 4, agent layer | Not built (Phase 2 or optional) |
| Sentinel-2 availability | 29 live and 20 baseline scenes under 15% cloud; four MGRS tiles mosaicked |
| Prithvi measured peak VRAM | 2.02 GB at 256 px, batch 2 |

## 0.2 Known Problems To Fix

| # | Problem | Fix | Owner |
| :--- | :--- | :--- | :--- |
| 1 | River reaches contain 0-3% water at Durgapur, Bhatadi and Padmapur (28 Nov 2026 scene) | Trace water reaches on true-colour imagery; use HydroRIVERS only for flow direction | Adhishree |
| 2 | Mine footprints are circles/boxes; Durgapur and Padmapur overlap by 136.5 ha; ash bund covers 14% of Durgapur; Lalpeth box is mostly vegetation | Trace real outlines; traced polygons **replace** circles/boxes | Adhishree |
| 3 | TATR ESZ is a placeholder and contains Padmapur | Stage the official KML; read all its layers | Adhishree |
| 4 | Coal albedo gate captures water | Mask water before the dust gate | Rochan |
| 5 | ECDI-based FCD has a negative denominator | Use the albedo-based FCD in Section 3.1 | Rochan |
| 6 | AWEI_sh bands were swapped | Corrected formula in Section 3.2 | Rochan |
| 7 | Prithvi normalization statistics were wrong | Use the checkpoint statistics in Section 3.2 | Rochan |
| 8 | Prithvi fails to load offline (`backbone_pretrained: true`) | Set it to `False` in memory, then load the checkpoint | Rochan |
| 9 | `flush_gpu(model)` frees nothing (1.29 GB stayed allocated) | Caller deletes its own reference, then calls `flush_gpu()` | Rochan |
| 10 | Scripts fail if `PROJ_DATA` is unset | Set it in `config/env_guards.py` | Rochan |
| 11 | `.gitignore` omits models and rasters; no requirements file | Add both in Phase 0 | Rochan |
| 12 | The 14 January 2025 MPCB notice has not been verified | **Closed 16 Dec:** document obtained, see `docs/research/mpcb_notice_2025-01-14.pdf` | Bhavna |

**Status 17 Dec:** problems 1 to 12 are fixed or closed (see `PROGRESS_LOG.md` and `DEVIATIONS.md`), except that the Padmapur and Lalpeth outlines are still unconfirmed and are labelled so in the product.

## 0.3 Team Division

Three people, one rule: **files only between people; nobody imports another person's Python code.**
- **Rochan** turns satellite imagery into pixel rasters (composites, WorldCover, DEM, slope, Module 1, Module 2), builds the PDF report and integrates the pipeline.
- **Adhishree** turns polygons and rasters into per-mine results (statistics, scores, confidence interval) and builds the whole dashboard: map, scorecard and downloads.
- **Bhavna** does the research and documentation: source verification, mine and regulatory research, references, README, slides and demo materials.

| Work package | Rochan | Adhishree | Bhavna |
| :--- | :--- | :--- | :--- |
| **Data** | STAC search, mosaic, offset correction, cloud mask, median composites, WorldCover, GLO-30 DEM, slope raster, EMIT (optional) | Mine outlines, water reaches, TATR ESZ, buffers, ash bund, control polygon, ROI mask | Research only: TATR boundary source, mine identity notes |
| **Core build** | Tile and GPU engine; Module 1 (dust and green-belt); Module 2 (water and AMD pixel science, Prithvi water layer) | Zonal statistics, upstream/downstream deltas, bank-ochre statistic, compliance score, Monte Carlo confidence interval | None |
| **Product** | Raster runner script, PDF brief (`src/reporting/`) | Results files (`compliance_scores`), `run_compliance.py`, dashboard page, map and scorecard (`app/`), GeoJSON and PDF download buttons, pre-rendered overlays | README text |
| **Validation** | AMD go/no-go test, threshold calibration, raster sanity checks, hardware profiling, offline (Wi-Fi off) demo test | Cross-site sanity check of the scores | MPCB notice verification, references for every claim |
| **Phase 2** | Module 3 (OB dump stability, InSAR) | Module 4 (encroachment, SAM 2.1) | None |
| **Pitch** | Model and hardware content | Regulatory story | Slide assembly, demo script and video, judge Q&A sheet |

## 0.4 File Ownership (Merge-Conflict Rules)

Git repository root is the folder holding this document. Paths below are inside `chandrapur-mine-compliance/`.

| Owner | Files and folders |
| :--- | :--- |
| **Rochan** | `src/ingest/`, `src/engine/`, `src/modules/`, `src/reporting/`, `config/thresholds.yaml`, `scripts/smoke_test.py`, `scripts/stage_models.py`, `scripts/run_ingest.py`, `scripts/run_rasters.py`, `scripts/profile_hardware.py`, `tests/rochan/` |
| **Adhishree** | `src/vectors/` (receives `build_vectors.py`), `src/fusion/`, `app/`, `config/aoi_mines.yaml`, `config/scoring.yaml`, `data/vectors/`, `scripts/clip_hydrorivers.py`, `scripts/check_vectors.py`, `scripts/check_overpass.py`, `scripts/make_mock_outputs.py`, `scripts/make_mock_results.py`, `scripts/make_overlays.py`, `scripts/run_compliance.py`, `tests/adhishree/` |
| **Bhavna** | `docs/research/`, `docs/demo/`, `README.md` |
| **Shared, frozen after Phase 0** | `src/common/contracts.py`, `config/env_guards.py`, `requirements.txt`, `requirements-ml.txt`, `.gitignore`, `scripts/run_mvp_pipeline.py` (only calls `run_rasters` then `run_compliance`) |

Rules:
1. Edit only files you own. To change a shared or partner-owned file, ask the owner and record it in `DEVIATIONS.md`.
2. Work on `rochan/<task>`, `adhishree/<task>` and `bhavna/<task>` branches taken from `dev`; open small pull requests into `dev`. Only Rochan merges `dev` into `main` (Section 0.11).
3. In `PROGRESS_LOG.md` and `DEVIATIONS.md`, write only in your own section and the section agreed for shared entries.
4. Do not commit `data/models/`, `data/raw_stac/` or `data/outputs/`. Exchange real rasters through a shared drive. Only Adhishree commits `chandrapur_zones.gpkg`.

## 0.5 Interface Contract

**Implemented in `src/common/contracts.py`; both members import names, paths, grid and nodata values from it instead of typing them again.**

**Common grid:** `EPSG:32644`, 10 m, bounds `(295440, 2164680, 332740, 2223760)`, 3730 x 5908 pixels. Float rasters are `float32` with nodata `-9999`; class rasters are `uint8` with nodata `255`.

**Rochan produces** (Adhishree reads):

| File in `data/outputs/rasters/` | Meaning |
| :--- | :--- |
| `quality_clear.tif` | 1 = clear pixel in the live composite, 0 = not |
| `m1_fcd.tif` | Coal/dust fraction 0-1 on bare, non-water pixels |
| `m1_greenbelt.tif` | 1 = healthy canopy, 0 = other |
| `m1_ndre_anomaly.tif` | Tree pixels only: NDRE minus the median NDRE of trees more than 5 km from any mine (changed 16 Dec, DEV-R-10) |
| `m2_water.tif` | 1 = water |
| `m2_fi_rb.tif`, `m2_ndti.tif`, `m2_hue_deg.tif` | Values on water pixels, nodata elsewhere |
| `m2_bank_ochre.tif` | 1 = ferric bank crust candidate |
| `run_manifest.json` | Epoch dates, scene IDs, status per module |

Composites (`s2_live_10b.tif`, `s2_baseline_10b.tif`, reflectance 0-1, band order `B02,B03,B04,B05,B06,B07,B08,B8A,B11,B12`) go to `data/raw_stac/` on the same grid. `worldcover_2021.tif`, `glo30_dem.tif` and `slope_deg.tif` (also Rochan) go in the same folder and on the same grid. `baseline` versions of the module rasters carry a `_baseline` suffix.

**Adhishree produces** (Rochan reads): `data/vectors/chandrapur_zones.gpkg` with layers `zone_a_mines`, `zone_b_air_500m`, `zone_b_dust_2km`, `zone_c_hydro_reaches`, `upwind_forest_control`, `cstps_ash_bund`, `tatr_esz`, `rivers_network`, `inference_roi_mask`. Layer and column names do not change; only geometry improves.

**Adhishree produces** (the scorecard and Rochan's PDF report read it): `data/outputs/compliance_scores.geojson` and `compliance_scores.csv`, one row per mine, with the columns listed in `contracts.RESULT_COLUMNS` (proposed in Revision 4; Adhishree confirms or changes them before the scorecard is built on them). Values that cannot be computed are empty, never zero, and the water status says `insufficient data` where it applies.

**Nobody blocks anybody.** Rochan starts with the current GeoPackage. Adhishree starts with fake rasters from `scripts/make_mock_outputs.py`. The scorecard and the PDF report start on the mock results file. Research and documentation need no input files. Optional inputs (`worldcover_2021`, `glo30_dem`, `slope_deg`, `ai_*.tif`, the confidence interval) are used when present and skipped, with a log line, when missing.

**Zonal statistics (Adhishree):** reach statistics use water pixels only. A reach with fewer than 30 water pixels reports `insufficient data`, not zero. Mothballed or cloudy sites report their clear-pixel fraction.

## 0.6 Build Order

| Stage | Rochan | Adhishree | Bhavna | Merge gate |
| :--- | :--- | :--- | :--- | :--- |
| **0. Setup (together)** | `git init`, `.gitignore`, `requirements.txt`, `contracts.py`, config split | Review and agree the contract | Read the plan and the problem statement | Developers run the smoke test from `main` |
| **1. Foundations** | Composites, WorldCover, DEM and slope rasters | Mock results file first, then water reaches and outfall polygon, mock rasters | MPCB notice check, TATR boundary source | Real composites and real polygons exist |
| **2. Go/No-Go** | Module 1 on the full grid; AMD test on Durgapur outfall, pit sumps and Erai pixels | Zonal statistics and score on mock rasters | Notes on the five mines, references | If AMD gives no separable signal, reframe Module 2 as pit-sump and receiving-water monitoring |
| **3. Core** | Tile engine, Module 2 | Score, Monte Carlo interval, bank-ochre statistic, map view, scorecard, `run_compliance.py` | Slide draft, demo script | Real rasters pass through Adhishree's scoring |
| **4. Integration** | Threshold calibration, sanity checks, PDF report, hardware profiling, offline test | Real scores in the dashboard, cross-site check, download buttons | Final slides, video, README | `run_mvp_pipeline.py` runs end to end |

## 0.7 Working Rules

1. Work **one step at a time**. Do not start the next step until the current one is confirmed.
2. Before implementing a step, explain **what** it is, **why** it is needed and which files it touches, then wait for approval.
3. The AI assistant **never commits or pushes**. It provides the git commands; the member runs them manually.
4. After every step, update `PROGRESS_LOG.md` and `DEVIATIONS.md`.
5. Every commit has **one author only**: Rochan, Adhishree or Bhavna. No `Co-Authored-By` lines or tool attribution in commit messages or pull requests.
6. **Optional inputs never crash a run.** A missing file from another person's area is logged and skipped.
7. **Mock first.** Everyone develops against mock files in the contract format and swaps in the real files at the merge gate.

## 0.8 Stage 0 Steps

| Step | What | Owner |
| :--- | :--- | :--- |
| S0.1 | Make the folder safe to commit: root `.gitignore`, remove personal contact details from code, initialise git | Rochan |
| S0.2 | `requirements.txt` (common) and `requirements-ml.txt` (imagery and models) | Rochan |
| S0.3 | Interface contract file `src/common/contracts.py` | Rochan; Adhishree reviews |
| S0.4 | Split config into `aoi_mines.yaml`, `thresholds.yaml`, `scoring.yaml` | Rochan; Adhishree reviews |
| S0.5 | Move `build_vectors.py` to `src/vectors/` | Rochan |
| S0.6 | Create a private GitHub repository, push, invite Adhishree | Rochan |
| S0.7 | Invite Bhavna and give her `BHAVNA_SETUP.md` | Rochan |

## 0.9 Revision 3: Decisions on Adhishree's Suggestions

Adhishree proposed three changes. Each was checked against the code and real imagery. None changes `contracts.py`, the shared raster filenames, nodata values, file ownership or the polygon and scoring workflow. Priority order: 1, 3, 2.

| # | Suggestion | Decision | Owner |
| :--- | :--- | :--- | :--- |
| 1 | Hybrid AI + spectral | **Accepted** (details below) | Rochan (rasters); Adhishree (map display) |
| 2 | Bank-ochre supplement for narrow drains | **Accepted as an experimental indicator; the current rule is rejected** (details below) | Rochan (raster); Adhishree (30 m zonal stat and display) |
| 3 | Map and scorecard in one dashboard tab | **Accepted as written** | Adhishree (map and scorecard) |

**1. Hybrid AI + spectral.**
- The spectral indices are the core. Scoring must run when no AI model has run.
- Prithvi is used for extra water analysis in Module 2. It is checked against the spectral water mask (93% overlap on the sample image) and shown as a separate layer.
- Model confidence and spectral values are never merged into one number. The dashboard shows "Prithvi water", "MNDWI/AWEI water" and an agreement map separately.
- AI outputs are written as extra rasters outside the contract, named `ai_*.tif` (for example `ai_prithvi_water.tif`). The dashboard map shows them if present and skips them if missing.
- Open risk: Prithvi was trained on L1C imagery and we feed L2A. It stays supporting evidence until validated.

**2. Bank-ochre supplement.**
- **Decision, 16 December: dropped from the MVP (DEV-S-16).** No `m2_bank_ochre.tif` is produced, nothing is displayed, and it is not part of the score. `bank_ochre_frac` stays in the results columns and is left empty. The rest of Module 2 is unchanged. Wherever later text mentions bank-ochre (including the 0.20 term in the `S2` formula), this decision wins. The notes below are kept as the record of why.
- Test on 28 Nov 2026 imagery at all five sites (`docs/progress/05_bank_ochre_test.png`): the Section 3.2 bank rule flags 2.8-4.8% of bare ground, but only 0.0-0.4% of the flagged pixels lie within 30 m of water. The flagged pixels are dry pit floors, benches and roofs, and their median `B11/B8A` (1.43) is close to other bare ground (1.14-1.30). The rule is **not specific to drain banks**.
- `m2_bank_ochre.tif` is not generated yet (Module 2 is not built).
- Before use it needs: (a) a spatial gate, only pixels within 30 m of water or of the traced outfall; (b) an iron cue (`B4/B2`) added to the SWIR ratio; (c) thresholds calibrated on real pixels at the Durgapur outfall.
- Display: where a reach has 30 or more water pixels, the water deltas stay as they are. Adhishree adds the bank-ochre fraction inside a 30 m buffer around the traced outfall or confluence polygon. Where water is insufficient, the water result stays `insufficient data` and the ochre result is shown separately next to it.
- It is labelled "bank-ochre indicator, unvalidated" and **does not feed the +15 AMD override** until validated.

**3. One dashboard tab for map and scorecard.** The map (five mines, layers) is on top and the ranking table and per-mine scores are below. Selecting a mine on the map selects its scorecard. Both use the same `mine_id` (`contracts.MINE_IDS`, the `mine_id` column of `zone_a_mines`). This is a UI change inside `app/` only. Cache the GeoPackage load because Streamlit reruns on every click.

**Time fit (48 h):** item 3 is easy; item 1 is nearly free; item 2 needs about half a day after the outfall polygon exists.

## 0.10 Revision 4: Third Team Member (Bhavna)

Bhavna joined as the third member. Current split (16 Dec): Rochan and Adhishree own all code, Bhavna owns research and documentation. Sections 0.3 to 0.8 and the owner labels in Sections 4.3, 5.4 and Phases 2, 6, 7 reflect the split. Contracts are unchanged except two additions (the results file and `slope_deg`).

**Handoffs** (who waits on whom, and what happens if it is late):

| # | From | To | What | Needed by | If late |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H1 | Adhishree | Rochan | Results schema and mock results file | Done | n/a |
| H2 | Rochan | Everyone | `s2_live_10b.tif`, `quality_clear.tif` | 15 Dec night | Others keep using mocks |
| H3 | Adhishree | Rochan | Water reaches and outfall polygon | 16 Dec 13:00 | Module 2 is checked at the pit sumps only |
| H4a | Rochan | Adhishree | Real `m1_*` rasters | 16 Dec 14:00 | Adhishree stays on mocks |
| H4b | Rochan | Adhishree | Real `m2_*` rasters | 16 Dec 21:00 | Scores run with Module 1 only, water shows `insufficient data` |
| H5 | Adhishree | Rochan, Bhavna | Real `compliance_scores` | 17 Dec 10:00 | PDF, scorecard and slides use what exists, anything mock labelled as mock |
| H6 | Bhavna | Adhishree | TATR boundary source and research notes on the mines | 16 Dec 12:00 | Placeholder boundary stays, labelled as placeholder |

The map (`app/map_view.py`) and the scorecard (`app/scorecard.py`), both Adhishree's, are separate files on one page. They share the selected mine through `st.session_state["selected_mine"]`, which holds a `mine_id` from `contracts.MINE_IDS`.

No handoff blocks anyone completely. The PDF report is written to `data/outputs/reports/`; the dashboard offers it for download when the file exists. The day-by-day schedule is in `PLAN.md`.

## 0.11 Branch Structure and Merge Process

| Branch | Purpose | Who can change it |
| :--- | :--- | :--- |
| `main` | Stable code only. It always runs and is what gets submitted. | Only Rochan, by merging `dev` after verification |
| `dev` | Integration. Everyone's finished work meets here and is tested together. | Pull requests from personal branches |
| `rochan/<task>`, `adhishree/<task>`, `bhavna/<task>` | One person's work on one task. Branch from `dev`. | Its owner only |

Flow: personal branch, pull request into `dev`, test on `dev`, Rochan verifies, `dev` merged into `main`.

**Rules**
1. Never commit directly to `main` or `dev`. Everything goes through a pull request.
2. Start each task from the latest `dev` (`git checkout dev`, `git pull`, `git checkout -b <name>/<task>`). Pull `dev` again before opening the pull request.
3. A pull request into `dev` touches only the author's own files (SPDD 0.4). Anything else needs the owner's agreement.
4. Keep pull requests small. Delete the personal branch after merging.
5. Rochan merges `dev` into `main` only at the merge points in `PLAN.md` and only if the **verification gate** passes:
   - the smoke test runs on `dev`;
   - every raster passes `contracts.check_raster` and the results file passes `contracts.check_results`, where those files exist;
   - `run_mvp_pipeline.py` runs end to end (once it exists);
   - no model files, raw rasters or outputs are committed;
   - `PROGRESS_LOG.md` and `DEVIATIONS.md` are updated.
6. If `dev` breaks, fix it on a personal branch before anything else is merged. `main` is never fixed directly.
7. Tag the submission on `main` (`v1.0`).

One-time setup (Rochan): create `dev` from `main` and push it; in GitHub settings protect `main` (require a pull request, block direct pushes) and also `dev` (require a pull request). Branch protection on a private repository may need a paid GitHub plan; if it is not available, the rules above still apply by agreement.

## 0.12 Optional Layer: Agentic Inspection Briefs — [Rochan; display: Adhishree]

**Status: optional. Not part of the MVP.** It is built only if the main pipeline (Modules 1 and 2, scoring, dashboard, PDF) is already working end to end. The project must work fully without it.

**Update 17 Dec 2026:** now optional task O1 in `PLAN_Adhishree_Fri18_Mon21_Dec.md`. Test first (20 questions, zero numbers that are not in our files), adopt only if it passes. The language model may be Groq (online) or Ollama (on the laptop) instead of Gemini (DEV-S-24). It reads results and never changes a score.

**What it does.** After scoring, it writes a short inspection brief per mine: why the mine got its risk category, what an officer should check on site, and what could not be assessed.

**Components: four AI agents and one plain-Python orchestrator.**

| Component | Uses an LLM? | Job |
| :--- | :--- | :--- |
| Investigator agent | Yes | Chooses which read-only tools to call (`get_scores`, `compare_baseline`, `zone_stats`) and drafts the brief from the results |
| Verifier agent | Yes, plus code checks | Asks **"is this true to our data?"** Rejects numbers that are not in the tool results, guessed causes, and claims about pH, legality or guilt |
| Reasoning agent | Yes | Runs only on drafts the verifier passed. Asks **"what else could explain this?"** and tests it with read-only tools: the same measurement far from any mine, a difference between the two images, known data caveats. Verdict per finding: holds, keep with a caveat, or drop (DEV-S-20) |
| Q&A agent (chatbot) | Yes, plus code checks | Answers a user's typed question about one mine, e.g. "how did vegetation change at Ghugus since 2024?". Uses the same read-only tools; an answer containing a number that is not in the tool results is not shown. Needs internet; hidden when there is no API key or connection (DEV-S-18) |
| Orchestrator | No | Loops over the mines, skips deep investigation for Low-risk mines, and runs the self-correcting loop below. Falls back to template text on failure |

```
modules -> scoring -> compliance_scores.csv              (base system, unchanged)
                              |
        ......................v.........................  (optional from here down)
                        orchestrator  <------------------+
                              |                          |
                        investigator   drafts            | back with a reason:
                              |                          |  wrong number     -> rewrite from tool output
                          verifier     true to data? ----+  missing evidence -> call another tool
                              | pass                     |  overclaim        -> soften the wording
                         reasoning     other cause? -----+  other cause fits -> add caveat or drop claim
                              | pass
                 data/outputs/briefs/<mine_id>.json
                              |
              dashboard and PDF show it if present
```

**Loop limits.** At most two correction rounds per mine, counted across verifier and reasoning agent together. After that the brief becomes "insufficient evidence, inspect manually". No agent can change a score, and the orchestrator cannot skip the verifier or the reasoning agent.

**Isolation rules.** These keep the base system identical whether the layer exists or not:
1. All agent code lives in `src/agents/` and runs with its own command, `python -m scripts.run_briefs`. `run_mvp_pipeline.py` does not call it.
2. No module, scoring, dashboard or reporting code imports from `src/agents/`.
3. It only reads existing outputs and only writes to `data/outputs/briefs/`. It never changes a score, raster or results column, and `contracts.RESULT_COLUMNS` does not change.
4. The dashboard and the PDF show a brief only if its file exists. No file means no section, no error and no empty box.
5. Its packages and API key are not required to install or run the base project. The key is read from an untracked `.env` file.
6. Briefs are generated before the demo and cached, so the offline demo needs no LLM. The Q&A agent is the one online-only part and is switched off in the offline demo.

**Acceptance check:** delete `src/agents/` and `data/outputs/briefs/`; the pipeline, dashboard and PDF must still run.

**Go/no-go:** build only if real scores are showing in the dashboard by 08:00 on 17 Dec. Otherwise it is presented as roadmap.

## 0.12a Run Analysis on a Mine or Area — [function: Rochan; button: Adhishree]

Added 16 Dec (DEV-S-19). Besides showing precomputed results, the dashboard lets the user pick an area and run the analysis live.

- **Input:** one of the five mines (preset), or a box drawn on the map inside our imagery, up to 10 km x 10 km.
- **Analyses:** vegetation (green belt), tree change 2024 to 2026, coal dust index, water (muddiness, iron ratio, colour).
- **Output:** a map overlay and a few numbers for that area, with the same disclaimers as the precomputed results.
- **How:** one function that reads the window from the composites already on disk and calls the existing Module 1 and Module 2 code. Works offline. Full-grid masks and reference values (far-tree NDRE) stay the same as in the full run, so a mine run live matches its precomputed map.
- **Boundaries:** it never writes to the contract rasters or changes a score. If it fails, the dashboard still shows the precomputed results.
- **Order:** mine presets first, drawn box second. **Go/no-go: working in the dashboard by 10:00 on 17 Dec**, otherwise the button is hidden.

## 0.13 Future Scope: Module 5, Coal-Dust Impact on Solar Panels

**Status: future scope. Not designed in detail, not built, not in the MVP or the diagrams.** Track solar installations in the Chandrapur region and study whether panels closer to or downwind of coal mines lose more output to dust. It would need: panel locations (OSM or very high resolution imagery; small rooftop arrays are not resolvable at Sentinel-2's 10 m), generation or performance data from plant owners, cleaning schedules, wind data, and reference plants far from the mines. Satellite imagery alone cannot establish an output loss or that coal dust caused it.

## 0.14 Future Scope: Module 6, Soil Contamination and Vegetation Impact

**Status: future scope (proposed by Adhishree, 16 Dec). Not built, not in the MVP or the diagrams.**

It asks four separate questions, which must not be merged into one claim:

| Question | What it needs |
| :--- | :--- |
| Is dark soil coal dust, fly ash or natural black cotton soil? | Soil survey map, hyperspectral imagery (EMIT, EnMAP, PRISMA), Sentinel-1 for moisture, lab-confirmed samples of local soil, coal and ash |
| Is the soil becoming acidic or hazardous? | Lab reports over 5-10 years: pH, sulfate, heavy metals, PAHs, at 0-5 cm and 15-20 cm depth |
| Are crops and other vegetation affected? | Farmland as its own class, crop type, sowing and harvest dates, irrigation, many dates across seasons, yield records or field surveys |
| Is industrial expansion contributing? | Mine production and expansion, CSTPS generation and ash records, other industries, air quality (MPCB), wind and rain (IMD, ERA5), drainage from a DEM |

**Phases:** (1) soil baseline map and reference areas, (2) historical lab, industry and weather data, (3) hyperspectral analysis validated on lab samples, (4) models for contamination likelihood, pH and metals (start with Random Forest or XGBoost, validate on unseen locations and years), (5) forecasting and risk indices (Igeo, PLI, Nemerow, PERI).

**Limits:** satellite imagery cannot measure pH or metal concentrations. Estimated values must be shown separately from measured ones. An association with an industrial source does not prove that source caused the contamination. A consistent 5-10 year public soil dataset for these mines may not exist, so new sampling may be needed.

## 0.15 Planned: reach screening beyond 500 m, and optional models (added 17 Dec 2026)

**Reach screening (task M1, Monday 21 Dec).** For each mine: rings 0 to 0.5, 0.5 to 1, 1 to 2 and 2 to 5 km with green-belt %, tree-stress anomaly, forest cover and dust fraction; the red-water index along the nearest river downstream with what lies near it; distance to the Tadoba reserve and its eco-sensitive zone. It is a **screening of where the signal reaches and what is at risk, not a forecast**: two dates, no field data, uncalibrated. The compliance score stays on the 500 m ring. Research basis: no published distance-decay curve for mine discharge was found; vegetation effect decaying with distance has been shown at iron mines.

**Meaning of the red index.** FI_RB = B04/B02 says the water looks red-brown. It can come from iron oxide in acid drainage, red soil or sediment washed in, or algae. It is a flag for a site visit, not proof of iron or acid. Other minerals and dissolved metals (magnesium, gold, mercury, cyanide) cannot be seen by Sentinel-2.

**Other mines and commodities.** Water mask, turbidity, green belt and tree stress carry over; the dust score and the iron meaning are coal-specific. A non-coal mine would be labelled "experimental, unvalidated" until it has its own labelled points.

**Optional models (not required; test first).** Clay features are adopted only if they beat our accuracy on the 371 labelled points; SAM 2 only for draft outlines that a person checks; both stay notes otherwise.

---

# PART I: SYSTEM AND PRODUCT DESIGN DOCUMENT (`SPDD_Solution.md`)

## 1. Executive Summary and Winning Hackathon Strategy

This document specifies an execution-ready, zero-cost Geospatial AI architecture for **Problem Statement 6: Mine Environmental Compliance and Ground Stability (M6 + M9 + M10)** across the open-cast coal mining belt of **Chandrapur District, Maharashtra** (bounding box 19.57 N to 20.10 N, 79.05 E to 79.40 E; 2,150.3 km2). Rather than trading scientific rigor for brittle single-date NDVI thresholds or crashing consumer laptops under raw satellite archives, the design fuses **peer-reviewed spectral and geophysical constraints** with **FP16 pretrained Geospatial Foundation Models** (`Prithvi-EO-2.0-300M-TL`, `Clay v1.5` encoder-only, and `SAM 2.1-hiera-tiny`) streamed through windowed Cloud Optimized GeoTIFF (COG) pipelines. Under our strict hardware ceiling (**Windows 11, Intel Core i7, 16 GB RAM, NVIDIA RTX 3050 Laptop GPU with 4 GB VRAM**), analytical memory modeling—accounting for 550 MB Windows WDDM/CUDA context overhead and a 1.20x allocator fragmentation factor—estimates peak inference below **2.58 GB VRAM** (ceiling: 3.50 GB) and **7.98 GB system RAM** (ceiling: 12.0 GB), subject to live telemetry verification during integration.

To deliver a defensible, live-data demonstration inside 48 hours while preserving full architectural scope, the platform adopts a **Two-Core MVP + Two-Extension Plug-In Architecture**. **Module 1 (Fugitive Coal Dust and Vegetation Green-Belt Stress)** and **Module 2 (Acid Mine Drainage and Water Chemical/Color Shift)** are built, validated, and demoed end-to-end by Hour 24 on a unified Sentinel-2 L2A and NASA EMIT V002 stack, directly addressing Chandrapur's Critically Polluted Area air burden and the January 2025 Maharashtra Pollution Control Board (MPCB) acid mine drainage enforcement notice against Durgapur Opencast Mine. **Module 3 (Overburden Dump Stability and InSAR/DEM Risk)** and **Module 4 (PAN-Sharpened Diversion and Forest/Lease Encroachment)** are architected in full technical detail as Phase-2 plug-ins sharing the identical STAC ingestion, tiled streaming, and regulatory scoring backbone—preventing local Windows C-band DInSAR RAM exhaustion and avoiding legally risky encroachment claims over unverified open surrogate lease boundaries during the 48-hour hackathon window.

### 1.1 Regulatory Pain Points in Chandrapur District

Chandrapur represents one of India's most environmentally stressed coal-mining and thermal-power clusters. In the November 2010 MPCB/CPCB Comprehensive Environmental Pollution Index (CEPI) baseline action plan, the Chandrapur industrial cluster recorded an aggregate score of **83.88**—driven by Air CEPI (**70.75**), Water CEPI (**67.50**), and Land CEPI (**66.50**)—triggering repeated MoEFCC moratorium extensions and an IIT Bombay–NEERI action plan review. Chandrapur remains on the Central Pollution Control Board (CPCB) Critically Polluted Areas list with active MPCB CEPI committee reviews documented through 2023–2025 (no updated numeric post-monsoon 2024–25 CEPI aggregate score was available in public extracts). Four open-cast clusters in the Western Coalfields Limited (WCL) Chandrapur Area—**Durgapur, Padmapur, Bhatadi, and Hindustan Lalpeth**—alongside **Ghugus Opencast Mine** in the Wardha Valley Coalfield sit in direct hydrological and ecological contact with the **Erai and Wardha rivers**, Chandrapur town, and the **Tadoba-Andhari Tiger Reserve (TATR)**.

Three verifiable regulatory pain points drive operational demand across MPCB, Chandrapur District Administration (DMF), and the Maharashtra Forest Department:

1. **Acute Acid Mine Drainage (AMD) into the Erai River Lifeline:** The Erai River supplies **304 MLD** to the Chandrapur Super Thermal Power Station (CSTPS) and **54 MLD** for domestic municipal water across Chandrapur city and adjacent villages. On **14 January 2025**, MPCB Regional Office Chandrapur issued formal Proposed Directions (`No. MPCB/ROC/TB/PD/B-2501140004`) under Section 33A of the Water Act, 1974 and/or Section 31A of the Air Act, 1981 against **WCL Durgapur Opencast Mine** after an 11 January 2025 site inspection confirmed mine water discharge with **pH 2-3 into Motghat Nalla**, which empties directly into the Erai River—violating Consent to Operate (CTO) zero-discharge clauses and MoEFCC Coal Mine Standards (`G.S.R. 742(E)`, pH 5.5-9.0). Statutory fortnightly grab-sampling leaves wide blind spots for episodic acidic releases.

   > **Verified 16 Dec 2026:** the notice was obtained from [MPCB's portal](https://www.ecmpcb.in/cms/download_legal/MDg0REUwQjI0M0Q5NEE2M0IzQTU3QzlENTc1NkM0MzAucGRm) (copy: `docs/research/mpcb_notice_2025-01-14.pdf`). It is a show-cause notice (proposed directions) citing pH 2-3 mine water into Motghat Nalla; present it as that, not as a final finding.
2. **Fugitive Coal Dust and Green-Belt Deficits Near Sensitive Receptors:** Under MoEFCC `G.S.R. 742(E)` (25 September 2000), 24-hour SPM and RPM (PM10) at 500 m downwind of dust sources are capped at **500-600 ug/m3** and **250-300 ug/m3** (new vs. existing mines), tightening to National Ambient Air Quality Standards (`G.S.R. 826(E)`, November 2009: 24-hour PM10 **100 ug/m3**) wherever habitations lie within 500 m—such as Chincholi Village, 0.5 km from Bhatadi Expansion OC. Concurrently, MoEFCC Environmental Clearances mandate **>= 33% green-belt cover** across project leaseholds (with recent EAC coal-sector minutes urging expansion toward 40% where feasible) and advance peripheral tree barriers, yet verifying actual canopy vitality versus dust-choked foliage across WCL Chandrapur's ~4,000 ha footprint through manual audits is slow and sparse.
3. **Ecological Encroachment Pressure and Overburden (OB) Dump Instability:** Durgapur Extension Deep OC sits **1.25 km from the TATR Buffer Zone** and involves **121.58 ha of forest diversion** bordering the TATR southern tiger corridor, while Bhatadi Expansion OC lies **0.95 km from the TATR Eco-Sensitive Zone (ESZ)**, borders **Bhandak Reserved Forest**, and encompasses a stretch of the **Erai River directly inside its mining lease**. On geotechnical safety, MPCB Chandrapur CTO orders mandate OB dump slopes **<= 28 deg** to the horizontal—stricter than Coal Mines Regulations (CMR) 2017 Regulation 108(4), which mandates benching above 30 m height and overall slopes <= 1V:1.5H (33.7 deg), with a hard statutory ceiling of 37.5 deg—prohibit dumping hard OB over Chandrapur's expansive **Black Cotton Soil**, and require vegetative stabilization before monsoon downpours (~591 mm combined July–September OpenWeather station average).

### 1.2 Why Physics-Informed Plus Pretrained Geospatial Foundation Models Win

Typical hackathon remote sensing prototypes fail technical scrutiny in two opposing ways. Naive spectral-index scripts (flagging low NDVI as "coal dust" or elevated red reflectance as "AMD") collapse under Chandrapur's dark Black Cotton Soil, natural pre-monsoon teak defoliation, and silt-heavy monsoon runoff. Conversely, teams attempting to train deep segmentation models from scratch on scarce local annotations overfit rapidly and trigger CUDA out-of-memory failures on 4 GB GPUs.

Our architecture couples **deterministic physical and spectral priors**—Bottom-of-Atmosphere (BOA) radiometric harmonization, Red-Edge chlorophyll inflection (`NDRE`, `S2REP`), SWIR coal-dust indices (`ECDI`) gated by broadband albedo, CIE Forel–Ule water chromaticity ($\alpha$), ferric iron charge-transfer ratios (`B4/B2`), Copernicus DEM terrain mechanics, and upstream-versus-downstream hydrological control differencing—with **frozen FP16 Geospatial Foundation Models** (`Prithvi-EO-2.0-300M-TL-Sen1Floods11`, `Clay v1.5`, and `SAM 2.1-hiera-tiny`). The physical layer enforces geochemical and ecological plausibility, while the pretrained visual encoders supply spatial context to separate active open-cast pits, settling sumps, haul roads, and contiguous forest canopies from spectrally confusable cropland or urban roofs with zero or < 15-minute adaptation.

### 1.3 Strategic Scoping: 48-Hour MVP Core vs. Phase-2 Plug-In Extensions

Attempting to execute all four remote sensing pipelines—including repeat-pass C-band interferometric phase unwrapping and sub-10 m cadastral encroachment enforcement—on a single 16 GB Windows 11 laptop in 48 hours invites superficial prototypes or broken demos. Table 1 compares all four modules across accuracy-to-effort ratio, technical risk, and regulatory value to justify our scope boundary.

| Module | Scope Tier | Primary Open Sensors | Pretrained Tier A Backbone | Accuracy-to-Effort Ratio (48-Hr) | Primary Technical Risk in 48-Hr Window | Chandrapur Regulatory Impact |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **M1: Fugitive Coal Dust & Green-Belt Stress** | **48-Hr MVP Core** | Sentinel-2 L2A (10/20 m) + EMIT V002 (60 m archive) | `Clay v1.5` (Enc-only FP16) | **Very High** — Single S2 L2A cube; zero phase unwrapping; direct spectral & visual verification | Dry-season teak leaf-off & Black Cotton Soil confounding (mitigated via upwind control + albedo gate) | Audits Chandrapur Air CEPI (70.75 baseline) & mandatory >= 33% green-belt EC norm |
| **M2: Acid Mine Drainage (AMD) & Water Shift** | **48-Hr MVP Core** | Sentinel-2 L2A (10/20 m) + EMIT V002 (mineral cal.) | `Prithvi-EO-2.0-300M-TL-Sen1Floods11` (zero-shot water) + CIE Forel-Ule / Fe3+ physics | **Very High** — Reuses M1's exact S2 L2A cubes; zero extra download latency; sharp ochre vs. silt contrast | Monsoon clay turbidity & narrow Motghat Nalla mixed pixels (mitigated via upstream-downstream Delta + B4/B2 gate) | Aligns with Jan 14, 2025 MPCB pH 2-3 AMD notice on Durgapur OC / Erai River |
| **M3: OB Dump Stability & Slope Failure Risk** | **Phase-2 Plug-In** *(static DEM slope preview wired in UI)* | Sentinel-1C/1D SLC (ASF HyP3) + S1 RTC + GLO-30 DEM | ASF HyP3 ISCE2 Burst InSAR | **Medium-Low in 48 Hr** — HyP3 cloud queue latency (hours); local SNAP risks 16 GB RAM OOM | C-band temporal decorrelation over active dumps/vegetation; static WorldDEM/GLO-30 vintage lag | Targets MPCB CTO 28 deg slope cap & CMR 2017 Reg. 108 bench stability |
| **M4: Diversion Edge & Forest/Lease Encroachment** | **Phase-2 Plug-In** | Gram-Schmidt S2 (10 m) + Landsat 8/9 PAN (15 m) / PRISMA (5 m) | `facebook/sam2.1-hiera-tiny` (prompted) | **Medium in 48 Hr** — S2 lacks native PAN; official WCL/Forest RF shapefiles require portal login/RTI | Surrogate OSM polygon boundary offsets (10-30 m) trigger false legal encroachment accusations | Protects TATR ESZ (0.95 km from Bhatadi), RF Comp. 485 & Erai River corridor |

#### Cross-Questioning and Trade-Off Audit: MVP Scoping Decision (M1 + M2 vs. Alternatives)
- **Why M1 + M2 over M1 + M4 or M3 + M4:** Pairing Module 1 and Module 2 allows the entire 48-hour live MVP to execute from a **single harmonized Sentinel-2 L2A multi-temporal cube** (plus opportunistic NASA EMIT V002 archive granules) across all five Chandrapur clusters. Both modules directly address MPCB's two highest-severity documented enforcement issues in Chandrapur—persistent particulate/green-belt non-compliance and the January 2025 Durgapur pH 2-3 Motghat Nalla AMD directive—with transparent physical signatures. Conversely, building the live demo around Module 3 exposes the hackathon timeline to asynchronous ASF HyP3 queue latency or local ESA SNAP Java heap crashes on 16 GB RAM, while centering the live demo on Module 4 invites an immediate legal credibility challenge regarding the unavailability of official WCL lease and Maharashtra Forest compartment shapefiles.
- **Pros vs. Cons:** This split achieves deterministic local execution (targeted < 6 minutes end-to-end across all five mine clusters), zero external cloud-queue dependencies, strong scientific defensibility (BOA reflectance + USGS v7 mineral spectroscopy + CIE colorimetry), and rich interactive UI features (click-to-inspect spectral curves and swipe comparators). The trade-off is that an optical-only MVP Core cannot penetrate June–September monsoon cloud cover (requiring dry-season composites or Phase-2 SAR integration for year-round persistence), and dynamic OB dump interferometry is deferred to Phase-2.
- **Primary Failure Mode and Guardrail:** Judges may question whether deferring InSAR (M3) and PAN edge detection (M4) leaves Problem Statement 6 incomplete (`M6 + M9 + M10`). As an engineering guardrail, Modules 3 and 4 share the identical `TileStreamEngine`, `ComplianceFusionEngine`, and GeoJSON schema, and the live Streamlit dashboard ships with a lightweight Copernicus GLO-30 DEM `> 28 deg` static slope warning layer and the official Chandrapur District TATR ESZ KML overlay—demonstrating plug-in readiness without presenting unvalidated interferograms or fabricated cadastral breaches.

---

## 2. Chandrapur Multi-Sensor Data Availability and Open-Access Ingestion Strategy — [Rochan; Section 2.3 is Adhishree]

### 2.1 AOI Geometry, Mine Cluster Registry, and Seasonal Acquisition Windows — [Rochan]

The Chandrapur study bounding box (`19.57 N to 20.10 N, 79.05 E to 79.40 E`, projected to WGS 84 / UTM Zone 44N, `EPSG:32644`) spans **36.65 km (E-W) x 58.67 km (N-S) = 2,150.3 km2**, corresponding to **3,666 x 5,868 pixels (21.51M pixels)** at 10 m, **1,833 x 2,934 (5.38M pixels)** at 20 m, and **1,222 x 1,956 (2.39M pixels)** at 30 m. Rather than running neural inference across 2,150 km2 of rural cropland, our pipeline masks inference to the **five open-cast mine clusters plus 5 km downwind/downstream ecological buffers (~35% of AOI)**, reducing overlapping 256x256 chips (stride 192 px, 32 px overlap) from **620 full-AOI tiles to ~217 targeted tiles**.

| Mine Cluster | Coalfield / Admin Context | Verified Coordinates (WGS84) | Lease / Project Extent | Operational Status | Key Sensitive Receptors & Hydrological Links |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Durgapur OC / Deep Ext.** | WCL Chandrapur Area | 20.0081 N, 79.2989 E (GEM approx.); OSM `way 62114555` at 20.0170 N, 79.3155 E | 1,622.50 ha (16.23 km2, incl. 121.58 ha forest land) | Active (2.31 MTPA in 2024; 3.0 MTPA exp.) | **1.25 km from TATR Buffer**, 12.25 km from TATR Core; drained by **Motghat & Upasa nallas -> Erai River** (Jan 2025 MPCB pH 2-3 AMD notice) |
| **Bhatadi Expansion OC** | WCL Chandrapur Area | 20d03'50"-20d05'36"N, 79d15'21"-79d16'40"E | 847.37 ha existing EC (837.94 ha within ML); expanding to 1,350.42-1,423.75 ha | Active (1.465 MTPA -> 2.0 MTPA exp.) | **0.95 km from TATR ESZ**; **0.5 km from Chincholi Village**; **Erai River flows inside ML**; borders Bhandak RF (NW) |
| **Hindustan Lalpeth OC** | WCL Chandrapur Area | 19d53'35"-19d54'04"N, 79d18'04"-79d19'30"E | 311.66 ha lease (72.22 ha sanctioned RF Comp. 485 across OC/UG; 29.92 ha OC) | Active (0.65-1.0 MTPA) | **5 km south of Chandrapur Town**; **Erai River on west boundary**; RF Compartment 485 directly in footprint |
| **Padmapur OC** | WCL Chandrapur Area | 20.0304 N, 79.3142 E | ~733 ha (7.33 km2) | Mothballed per GEM (expansion shelved; omitted from WCL active list) | Adjacent to **TATR Moharli Gate road** (documented tiger sightings); serves as **negative control** for legacy dumps vs. active dust |
| **Ghugus OC** | WCL Wardha Valley Coalfield (Chandrapur Dist., adj. Bellora-Naigaon) | 19.9300-19.9467 N, 79.1129-79.1300 E | 1,020.00 ha (CMPDI 2022 satellite reclamation report) | Active | Borders **Wardha River** & Ghugus town; documented groundwater heavy-metal stress in Ghugus-Telwasa belt |

#### Chandrapur Climatological Profile and Multi-Sensor Acquisition Windows
Chandrapur experiences a tropical savanna climate (*Koppen Aw*) with long-term annual rainfall of ~1,245 mm in 1991-2021 climatology (climate-data.org), while OpenWeather's historical monthly station dataset totals 856 mm/yr across the same stark monsoon concentration (697 mm across June–September; 591 mm across July–September):

| Month | Avg Rainfall (mm) | Avg High / Low (C) | Mean Humidity (%) | Climate Regime | Recommended Remote Sensing Mode |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Jan | 8 | 29 / 15 | 54 | Winter Clear | Optical L2A + HSI (Clear Sky) |
| Feb | 9 | 33 / 18 | 43 | Winter Clear | Optical L2A + HSI (Early Drying) |
| Mar | 37 | 37 / 22 | 38 | Pre-Monsoon Dust / Leaf-Off | Optical L2A + Phenology Norm. |
| Apr | 23 | 40 / 26 | 34 | Pre-Monsoon Dust / Leaf-Off | Optical L2A + Phenology Norm. |
| May | 18 | 42 / 29 | 34 | Pre-Monsoon Dust / Leaf-Off | Optical L2A (Peak Dust / Leaf-Off) |
| Jun | 106 | 37 / 27 | 58 | Monsoon Cloud Wall | C-Band SAR Required (Cloud Onset) |
| Jul | 239 | 30 / 24 | 81 | Monsoon Cloud Wall | C-Band SAR Only (Peak Cloud Wall) |
| Aug | 206 | 30 / 24 | 84 | Monsoon Cloud Wall | C-Band SAR Only (Heavy Monsoon) |
| Sep | 146 | 31 / 23 | 84 | Monsoon Cloud Wall | C-Band SAR Primary (Late Monsoon) |
| Oct | 51 | 31 / 21 | 74 | Post-Monsoon Optimal | Optical L2A + HSI (Optimal Window) |
| Nov | 3 | 30 / 17 | 64 | Post-Monsoon Optimal | Optical L2A + HSI (Driest Month) |
| Dec | 10 | 28 / 15 | 59 | Post-Monsoon Optimal | Optical L2A + HSI (Dec 2026 Live Demo) |

**October–December** is Chandrapur's premier optical window, aligning directly with our **December 2026 live hackathon window** (India Meteorological Department recorded NIL 24-hour rainfall in Chandrapur on 14 December 2026): green-belt plantations and TATR dry deciduous teak canopies remain fully leaf-on after monsoon recharge, Erai River silt turbidity has subsided to low dry-season baselines (1-6 NTU baseline profiling vs. heavy monsoon siltation), and Sentinel-2 provides frequent clear-sky acquisitions. Conversely, **March–May** (average highs 37-42 C, extremes reaching 49 C) maximizes fugitive coal-dust dispersion but triggers natural dry deciduous leaf shedding, necessitating same-month inter-annual comparisons (`Apr 2026 vs. Apr 2024`). During **June–September**, dense monsoon clouds (81-84% humidity) blind optical sensors and require fallback to all-weather Sentinel-1 C-band SAR.

### 2.2 Multi-Sensor Fleet Audit (Operational Status as of December 2026) — [Rochan]

| Sensor Family | Mission / Product | Operational Status (Dec 2026) | Spatial Resolution | Spectral / Polarimetric Spec | Revisit Over Chandrapur | Coverage Reality & Hackathon Role |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Hyperspectral (HSI)** | **NASA EMIT** (ISS) — `EMITL2ARFL.002` | **Operational** (Extended mission through >= 2026; V001 ended 31 Aug 2026 — use **V002**) | 60 m (~72-75 km swath) | 380-2,500 nm (~7 nm bandpass, hundreds of channels) | Variable / opportunistic (ISS 51.6 deg orbit + onboard cloud screener) | **Archive mineral calibration & spectral validation** (jarosite, goethite, coal dust). Falls back cleanly to S2 L2A when absent. |
| **Hyperspectral (HSI)** | **ASI PRISMA** (L2D) | **Operational** (2nd Gen planned 2029) | 30 m HSI + **5 m PAN** (30 km swath) | 240 bands (400-2,505 nm, <= 12-14 nm) | Tasked on-request / monthly background catalog | **Phase-2 optional archive enrichment.** Free with manual license registration (`prisma.asi.it`); sparse unscheduled archive; > 20% noisy bands need cleanup. |
| **Hyperspectral (HSI)** | **DLR EnMAP** (L2A) | **Operational** (Nominal through Sep 2027) | 30 m (30 km swath) | ~230 bands (420-2,450 nm, 6-14 nm) | 27-day orbit (~4-day off-nadir tasked) | **Phase-2 optional archive enrichment.** Free with DLR EOWEB registration (`eoweb.dlr.de`); manual ordering unsuitable for zero-auth 48-hr streaming. |
| **Multispectral (HSI-Proxy)** | **ESA Sentinel-2B / 2C** (+ 2A extension) L2A | **Operational** (S2C replaced S2A on 21 Jan 2025; S2A active in extension through late 2026) | **10 m** (B2,B3,B4,B8), **20 m** (B5,B6,B7,B8A,B11,B12,SCL), 60 m | 13 VNIR-Red-Edge-SWIR bands | **5-day** (2B+2C; higher with 2A extension) | **Primary MVP Core Workhorse (M1 & M2).** Guaranteed wall-to-wall coverage, Red-Edge + SWIR spectral richness, zero-auth COG streaming. |
| **Multispectral + PAN + Thermal** | **USGS/NASA Landsat 8 & 9** C2 L2 / L1 | **Operational** (tandem pair) | 30 m MS, **15 m PAN (B8)**, TIRS thermal (30 m grid) | 9 OLI + thermal TIRS bands | Tandem L8/L9 pair (**3-day** global avg in NASA HLS v2 with S2) | **Secondary validation & Phase-2.** Thermal bands screen coal-seam heating & bright limestone vs. clouds; 15 m PAN is coarser than S2 10 m. |
| **Radar (SAR / InSAR)** | **ESA Sentinel-1C & 1D** IW GRD / RTC / SLC | **Operational** (S1C Dec 2024, S1D Nov 2025; S1A terminated **29 Jun 2026**) | 10 m GRD/RTC; 5x20 m SLC (20/40/80 m InSAR) | C-band (5.405 GHz, wavelength ~5.55 cm), Dual-Pol `VV + VH` | **6-day nominal** (S1C+S1D, 1-day orbital shift vs. legacy S1A/B) | **Phase-2 Plug-In (M3) & Monsoon Backup.** `sentinel-1-rtc` (Planetary Computer) for backscatter; **ASF HyP3 Burst InSAR** for coherence & LOS deformation. |
| **Elevation (DEM)** | **Copernicus GLO-30 DEM** | **Static Global Archive** (WorldDEM derived DSM) | **30 m** (1 arc-second) | 16-bit/32-bit DSM elevation | Static baseline (SRTM as secondary reference) | **Terrain physics backbone.** Slope, TWI, watershed routing for Motghat/Erai nallas, & InSAR topographic phase removal. |

#### Honest Feasibility Audit: Local C-Band DInSAR on a 16 GB Windows Laptop vs. ASF HyP3
Running full repeat-pass Sentinel-1 IW SLC DInSAR locally on a Windows 11 laptop with 16 GB RAM and 4 GB VRAM within 48 hours is an architectural hazard:
1. ESA SNAP documentation treats 16 GB RAM as the bare *minimum* for single-pair TOPSAR coregistration, debursting, topographic phase removal, Goldstein filtering, and SNAPHU unwrapping—leaving virtually no headroom alongside Windows 11 (~4.2 GB), Python, and Streamlit.
2. Following Sentinel-1A's decommissioning on 29 June 2026 and transition to the Sentinel-1C/1D pair (which carries a 1-day revisit pattern shift relative to historical S1A/1B tracks), manually curating matching relative-orbit SLC bursts and precise orbit files (`AUX_POEORB`) introduces fragile preprocessing risk.
3. At C-band ($\lambda \approx 5.55\text{ cm}$), active shovel-dumper excavation, daily OB dumping, and monsoon vegetation growth collapse interferometric coherence ($\gamma < 0.25$) across 6-12 days, turning raw unwrapped phase into noise without SBAS time-series filtering and coherence masking.

**Phase-2 Engineering Resolution:** Offload SLC-to-interferogram processing at **$0 cost** to **NASA ASF DAAC HyP3 On-Demand Burst InSAR (`INSAR_ISCE_BURST` / `INSAR_ISCE_MULTI_BURST`)**, which officially supports **Sentinel-1D** and Sentinel-1C bursts via ISCE2 + SNAPHU MCF unwrapping using Copernicus GLO-30 DEM. Every free NASA Earthdata Basic account receives **8,000 free HyP3 credits/month**, where a single-burst 20 m (`5x1` looks) interferogram costs just **1 credit** (and 2-15 merged along-track burst pairs cost 5-110 credits). Our laptop downloads only the lightweight geocoded GeoTIFF bundle (`_corr.tif`, `_unw_phase.tif`, `_water_mask.tif`, retained in ASF cloud storage for 14 days) for local geotechnical fusion inside < 1.5 GB RAM.

### 2.3 Open Vector Boundaries: Reality Check and Surrogate Workflow ($0) — [Adhishree]

Official, legally binding **WCL coal mine lease shapefiles** and **Maharashtra Forest Department Reserved Forest (RF) / Protected Forest (PF) compartment boundaries** are **not openly downloadable as public GeoJSON/Shapefile assets without portal authentication or RTI filings**. Maharashtra Forest Department's internal GIS/IFS portals require official credentials, Forest Survey of India (FSI) charges Rs. 2,000 per 1:50,000 digital forest sheet, and Esri India's Living Atlas India-WRIS river polygon service prohibits offline export and requires an ArcGIS account.

To honor the Zero-Hallucination and $0 mandates, the platform constructs a **verified, reproducible Open-Data Surrogate Vector Stack**, explicitly labeled in the UI and audit PDFs as *"Open Surrogate — Swap with Official Cadastral KML for Statutory Enforcement"*:

| Vector Layer | Official Availability Status | Verified $0 Open-Data Surrogate Source | Exact Acquisition & Preparation Workflow |
| :--- | :--- | :--- | :--- |
| **Mine Lease & Pit Polygons** | Not publicly downloadable as shapefiles (WCL publishes areas/lat-lon bounds in MoEFCC EC PDFs) | 1) **OpenStreetMap** (`landuse=quarry`, e.g., Durgapur `way 62114555`)<br>2) **Maus et al. (2022) Global Mining Polygons v2** (`doi:10.1594/PANGAEA.942325`, CC BY-SA 4.0)<br>3) **Tang & Werner (2023)** (`doi:10.5281/zenodo.6806817`) | Query OSM via Overpass (`landuse=quarry`) inside Chandrapur bbox; merge spatial union with Maus v2 & Tang/Werner clipped to bbox; **(Revision 2: Overpass failed, so trace outlines on recent Sentinel-2 true colour in QGIS)**, checked against published MoEFCC EC bounding coordinates (e.g., Bhatadi 20d03'50"-20d05'36"N, Lalpeth 19d53'35"-19d54'04"N). |
| **TATR Core, Buffer & ESZ** | Official ESZ & 1 km NDZ KML **is publicly hosted** by District Collectorate Chandrapur | 1) **Chandrapur District Portal** (`https://chanda.nic.in/en/tadoba-andhari-tiger-reserve/` — TATR ESZ & 1 km No Development Zone KML)<br>2) **UNEP-WCMC Protected Planet (WDPA)** TATR boundary | Download TATR ESZ KML directly from `chanda.nic.in` and convert to `EPSG:32644` GeoPackage via `geopandas.read_file()`; cross-check against WDPA TATR boundary (Core 625.40 km2, notified Buffer 1,101.77 km2 forest land). |
| **RF / PF Forest Surrogate** | Maharashtra Forest compartment polygons require portal login | **ESA WorldCover 2021 v200** (10 m COG, CC-BY 4.0, class `10` = Tree Cover; `doi:10.5281/zenodo.7254221` & Planetary Computer `esa-worldcover`) | Stream `esa-worldcover` 2021 v200 via Planetary Computer STAC (or AWS `s3://esa-worldcover/v200/2021/map --no-sign-request`); vectorize contiguous Tree Cover (`class == 10`) patches > 2 ha outside mine pits as open RF/green-belt baseline (76.7% global OA). |
| **Erai, Wardha & Mine Nalla Network** | India-WRIS ArcGIS Living Atlas prohibits offline export | 1) **HydroSHEDS HydroRIVERS v1** (`hydrosheds.org`, free license)<br>2) **National Water Data Portal** (`nwdp.nwic.gov.in` `river_network_shape.zip`)<br>3) **Copernicus GLO-30 DEM** flow accumulation | Clip HydroRIVERS Asia shapefile + NWDP river lines to Chandrapur bbox; augment with D8 flow-accumulation streamlines extracted from GLO-30 DEM (`pysheds`/`richdem`) to resolve narrow mine-drainage channels such as **Motghat Nalla** and **Upasa Nalla**. |

### 2.4 Verified Open-Access STAC API Endpoints and Ingestion Matrix — [Rochan]

| Provider & Root STAC Endpoint | Verified Collection IDs | Authentication & Cost ($0) | Recommended Query Filters (Chandrapur) | Pros vs. Cons & Critical Pitfalls |
| :--- | :--- | :--- | :--- | :--- |
| **Microsoft Planetary Computer STAC (Primary)**<br>`https://planetarycomputer.microsoft.com/api/stac/v1` | `sentinel-2-l2a`<br>`sentinel-1-rtc`<br>`sentinel-1-grd`<br>`landsat-c2-l2`<br>`cop-dem-glo-30`<br>`esa-worldcover` | **Zero-auth search**; anonymous free SAS token via `planetary_computer.sign_inplace` (24-hr expiry) | `bbox=[79.05, 19.57, 79.40, 20.10]`, `datetime="2026-10-01/2026-12-14"`, `query={"eo:cloud_cover": {"lt": 15}}` | **Pros:** Best all-in-one COG catalog; hosts free **Radiometrically Terrain Corrected `sentinel-1-rtc`** & `landsat-c2-l2` without requester-pays fees.<br>**Cons:** Rate-limited without free API key; `sentinel-2-l2a` is **raw DN (non-harmonized)** — must subtract `1000` for Baseline >= 04.00 before `/10000`; `cop-dem-glo-30` may return 403 if unsigned. |
| **Element 84 Earth Search v1 (Fallback S2 & DEM)**<br>`https://earth-search.aws.element84.com/v1` | `sentinel-2-l2a`<br>`sentinel-2-c1-l2a`<br>`cop-dem-glo-30`<br>`sentinel-1-grd`*<br>`landsat-c2-l2`* | **Completely zero-auth** for `sentinel-2-l2a` & `cop-dem-glo-30` COGs | Same bbox/date; inspect `s2:processing_baseline` | **Pros:** Fast public AWS COG streaming for Sentinel-2 L2A & GLO-30 DEM with no SAS token expiry.<br>**Cons:** **`sentinel-1-grd` and `landsat-c2-l2` use AWS Requester-Pays S3 buckets** (*do not stream via Earth Search under $0 mandate — route S1/Landsat via Planetary Computer*). |
| **Copernicus Data Space Ecosystem (CDSE) STAC v1**<br>`https://stac.dataspace.copernicus.eu/v1` *(replaces deprecated `catalogue...`)* | `sentinel-2-l2a`<br>`sentinel-2-l1c`<br>`sentinel-1-grd`<br>`sentinel-1-slc` | Free CDSE account (OAuth2 token expires **10 min**, refresh <= 60 min; S3 keys for `eodata.dataspace.copernicus.eu`) | Same bbox/date; filter `Online: true` (IAD) to avoid offline DAD queues | **Pros:** Official primary source for Sentinel-2C & Sentinel-1C/1D; generous **12 TB/30-day** free IAD quota (20 MB/s x 4 streams) + **10,000 free openEO credits/month**.<br>**Cons:** 10-min token expiry complicates Streamlit live demos; SAFE archives lack direct COG range-reads. |
| **NASA Earthdata CMR STAC (EMIT & ASF HyP3)**<br>`https://cmr.earthdata.nasa.gov/stac/LPCLOUD`<br>+ ASF Vertex / `asf_search` | `EMITL2ARFL_002` (`C4079844428-LPCLOUD`)<br>`HLSS30` / `HLSL30`<br>`SENTINEL-1_BURSTS` (`C2709161906-ASF`) | Free NASA Earthdata Login (`.netrc` automated via `earthaccess` Python SDK) | Spatial polygon intersect over Chandrapur; `EMITL2ARFL` V002 (`2023-01-01/2026-12-14`) | **Pros:** Only open programmatic gateway to 60 m **EMIT** hyperspectral cubes & **8,000 credits/mo free ASF HyP3 Burst InSAR**.<br>**Cons:** EMIT granules are ~3.8 GB NetCDF-4 swaths requiring spatial subsetting via `earthaccess`/xarray; HyP3 jobs run asynchronously. |

#### Cross-Questioning and Trade-Off Audit: Data Ingestion Strategy
> **Revision 2:** the AOI spans four MGRS tiles (T44QKG, T44QKH, T44QLG, T44QLH), which must be mosaicked onto the common grid in Part 0.
- **Why Planetary Computer + Element 84 COG Range-Reads over Google Earth Engine (GEE) or full CDSE `.zip` downloads:** Full Sentinel-2 SAFE archives consume gigabytes of bandwidth and local disk space, whereas HTTP range-reads via `rasterio.windows` pull only the Chandrapur bounding window directly from COGs. While GEE is free for non-commercial research, relying on GEE prevents executing local PyTorch Geospatial Foundation Models (`Clay v1.5`, `Prithvi-EO-2.0`, `SAM 2.1`) inside a standalone Streamlit application.
- **Primary Failure Modes and Engineering Guardrails:** Two subtle optical ingestion traps silently corrupt results if unhandled. First, Sentinel-2 L2A scenes processed under Baseline >= 04.00 (since 25 January 2022) carry a `+1000` DN offset (`BOA_ADD_OFFSET = -1000`) on Planetary Computer's non-harmonized `sentinel-2-l2a` collection; dividing raw DN by 10,000 without subtracting 1,000 inflates every band by `+0.10` reflectance, destroying `B4/B2` iron ratios, `ECDI`, and `SAVI`/`EVI2` constants. Our mandatory `normalize_s2_l2a(da, item)` wrapper inspects `s2:processing_baseline` and computes `np.clip((dn.astype(np.float32) - 1000.0) / 10000.0, 0.0, 1.0)` before any index math. Second, scene-wide `eo:cloud_cover < 15%` metadata can hide a single cloud sitting squarely over Durgapur pit, while blindly masking `SCL == 2` ("Dark Area Pixels") wipes out exposed black coal seams. Our guardrail masks strictly `SCL` classes `{0, 1, 3, 8, 9, 10}`, enforces a **>= 75% per-mine clear-pixel gate**, and computes a **30-45 day dry-season median composite** (e.g., 1 Nov–14 Dec 2026) to reject isolated cloud edges and thin cirrus.

---

## 3. Detailed Module-by-Module Technical Architecture (Modules 1 to 4)

### 3.0 Chandrapur Endmember Spectral Separability Audit (Representative Sentinel-2 BOA Simulation) — [Rochan]

> **Revision 2:** every value in this table and every threshold derived from it is **simulated**. Treat thresholds as provisional until calibrated on real Chandrapur pixels.

Before detailing each module, we benchmark the spectral separability of ten representative Chandrapur surface and water endmembers across Sentinel-2 BOA reflectance bands (`B2-B12`) using an analytical spectral-physics simulation calibrated to peer-reviewed endmember ranges. This audit exposes the exact confounder traps—such as Black Cotton Soil mimicking coal dust and monsoon silt mimicking acidic iron runoff—and establishes the multi-band decision gates initialized in Modules 1 and 2 (refined locally against live Chandrapur imagery during Hours 6–24):

| Chandrapur Endmember Surface | NDVI | NDRE | NDMI | ECDI | MNDWI | NDTI | Fe3+ (B4/B2) | Albedo (VNIR) | Operational Role & Separation Gate |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Healthy Teak / Green Belt (Oct-Dec) | 0.82 | 0.64 | 0.44 | -0.35 | -0.45 | -0.20 | 1.33 | 0.133 | Baseline healthy canopy |
| **Coal-Dust Coated Green Belt** | 0.60 | **0.37** | 0.26 | -0.03 | -0.40 | 0.00 | 1.50 | 0.100 | **M1 Target:** Sharp NDRE drop + NIR darkening vs. upwind control |
| Dry Deciduous Teak (Mar-May Leaf-Off) | 0.35 | 0.26 | -0.08 | 0.75 | -0.51 | 0.10 | 1.83 | 0.122 | Confounder: Avoided via Oct-Dec leaf-on window / same-month delta |
| **Exposed Coal / Stockpile** | 0.20 | 0.14 | -0.04 | **0.86** | -0.30 | 0.07 | 1.33 | **0.041** | **M1 Target:** Isolated by Coal Albedo Gate (< 0.08) + ECDI |
| Black Cotton Soil (Regur, Dry) | 0.26 | 0.20 | -0.10 | 0.91 | -0.47 | 0.11 | 1.67 | 0.103 | Confounder: Rejected by Albedo >= 0.08 & WorldCover cropland mask |
| Kamthi Sandstone / Bare OB Dump | 0.18 | 0.15 | -0.13 | 1.06 | -0.46 | 0.16 | 2.00 | 0.165 | Confounder: Rejected by Albedo >= 0.08 |
| Clear Erai River Water | -0.45 | -0.43 | 0.20 | 0.14 | 0.76 | -0.20 | 0.80 | 0.041 | Baseline clean river reach |
| Monsoon Silt-Turbid Erai Water | -0.50 | -0.49 | 0.50 | -0.40 | 0.79 | 0.07 | 1.88 | 0.102 | Confounder: Canceled by Upstream-Downstream Delta & Fe3+ < 2.8 |
| **AMD Ferric-Ochre Plume (pH 2-3)** | -0.48 | -0.52 | 0.43 | -0.31 | 0.64 | **0.31** | **4.25** | 0.090 | **M2 Target:** Fe3+ > 2.8 + NDTI > 0.18 + Hue Angle < 65 deg |
| **AMD Jarosite/Goethite Bank Crust** | -0.16 | -0.21 | -0.31 | 1.29 | -0.39 | **0.28** | **4.17** | 0.158 | **M2 Bank Target:** High Fe3+ + SWIR B11/B8A > 1.4 along 30 m nalla buffer |

---

### 3.1 Module 1: Fugitive Coal Dust and Vegetation Green-Belt Stress (48-Hour MVP Core) — [Rochan]

#### 1. Scientific and Spectral Formulation
Fugitive coal dust alters canopy and surface reflectance through two complementary physical mechanisms: broadband darkening across NIR and SWIR (700-2,200 nm), where coal dust stays below ~10% reflectance compared to ~20% for bare rock and ~40% for built-up structures, and stomatal clogging/chlorophyll decline, which shifts the leaf red-edge inflection toward shorter wavelengths (~700-705 nm) before bulk greenness (`NDVI`) collapses. All indices operate strictly on Baseline-harmonized Sentinel-2 L2A BOA reflectance (`0-1` scale), pairing `B8A` (865 nm) with 20 m Red-Edge/SWIR bands and reserving `B8` (842 nm) for native 10 m green-belt mapping:

$$\text{NDVI} = \frac{\rho_{B8} - \rho_{B4}}{\rho_{B8} + \rho_{B4}}, \qquad \text{NDRE} = \frac{\rho_{B8A} - \rho_{B5}}{\rho_{B8A} + \rho_{B5}}$$

$$\text{S2REP} = 705 + 35 \cdot \frac{\frac{\rho_{B4} + \rho_{B7}}{2} - \rho_{B5}}{\rho_{B6} - \rho_{B5}}, \qquad \text{NDMI} = \frac{\rho_{B8A} - \rho_{B11}}{\rho_{B8A} + \rho_{B11}}$$

$$\text{SVHI} = \frac{4\rho_{B8} - (\rho_{B4} + \rho_{B5} + \rho_{B11} + \rho_{B12})}{4\rho_{B8} + (\rho_{B4} + \rho_{B5} + \rho_{B11} + \rho_{B12})}$$

$$\text{ECDI} = \frac{\rho_{B11} - \rho_{B8A} + \rho_{B12}}{\rho_{B11} + \rho_{B8A} - \rho_{B12}}, \qquad \text{FCD} = \text{clip}\!\left(\frac{A_{\text{soil}} - \bar{\rho}_{\text{VNIR}}}{A_{\text{soil}} - A_{\text{coal}}},\; 0,\; 1\right)$$

> **Revision 2:** FCD is now albedo-based (`A_coal` about 0.04, `A_soil` about 0.10, both to be calibrated). The earlier ECDI form divided by `ECDI_coal - ECDI_soil = 0.86 - 0.91 < 0`. ECDI is kept as a supporting layer only.

Healthy closed-canopy post-monsoon green belts exhibit high `NDVI` and `NDRE`, whereas foliar dust coating suppresses `NDRE` sharply (0.64 to 0.37 in our representative simulation) while `NDVI` stays deceptively moderate (0.60). Pairing `S2REP` (Guyot and Baret 1988) with `NDMI` and the Sentinel-2 Vegetation Health Index (`SVHI`, which demonstrated $R^2 = 0.958$ with NDVI and $R^2 = 0.993$ with NDMI in a 2025 peer-reviewed study) isolates chlorophyll-driven dust/heavy-metal stress from moisture drought. Because bare Kamthi sandstone (`ECDI = 1.06`) and dry Black Cotton Soil (`ECDI = 0.91`) overlap `ECDI` (Xia et al. 2022) on bare ground, Module 1 enforces a **Dual Physical Dust Gate**:

1. **Non-Vegetated Coal/Dust Surfaces (`NDVI < 0.25`, water masked out first):** Compute dust fraction (`FCD`) strictly on bare, non-water surfaces gated by **low VNIR broadband albedo** ($\bar{\rho}_{\text{VNIR}} = (\rho_{B2}+\rho_{B3}+\rho_{B4}+\rho_{B8})/4 < 0.08$), using locally calibrated `A_coal` and `A_soil`. Without the water mask, water passes this gate.
2. **Foliar Dust Deposition on Green Belts (`NDVI >= 0.30`):** Compute the **Upwind-Normalized Canopy Stress Anomaly**, $\Delta\text{NDRE}_{\text{norm}} = \text{NDRE}_{\text{pixel}} - \mu_{\text{NDRE, control}}$, alongside NIR darkening against a clean reference forest parcel > 5 km upwind in the TATR buffer, removing regional rainfall and phenology drift. When a cloud-free 60 m **NASA EMIT V002** granule (`EMITL2ARFL.002`) covers Chandrapur, extract its 380-2,500 nm continuum slope and ~2,200 nm clay absorption depth to distinguish carbonaceous coal dust from silicate road dust in the UI's spectral inspector.

#### 2. Tier A — Primary Pretrained / Zero-Training Pipeline
Module 1 pairs two off-the-shelf models safely beneath the 3.50 GB VRAM ceiling:
- **Complementary Semantic Encoder:** **`made-with-clay/Clay` v1.5** (`v1.5/clay-v1.5.ckpt`, 632M total; load only the **311.4M ViT-L/8 encoder** with `dim=1024`, `patch_size=8`, discarding the 304M teacher and 15.9M decoder on CPU; Apache-2.0), ingesting all 10 Sentinel-2 L2A bands (`B02, B03, B04, B05, B06, B07, B08, B8A, B11, B12`) plus wavelength, GSD (10 m), and cyclical space-time metadata at a modeled **2.03 GB peak FP16 VRAM** (`256x256`, `BS=2`, PyTorch 2.x SDPA). Zero-shot cosine similarity over 5-10 verified Chandrapur reference chips isolates active pits, stockpiles, and vegetated green belts, fused with **ESA WorldCover 2021 v200** (`class 10` Tree Cover) to audit the mandatory **33% Green-Belt Ratio** per mine.

> **Revision 2:** Module 1 results come from the spectral indices plus ESA WorldCover. Clay is dropped from the MVP.

#### 3. Tier B — Minimal Fine-Tuning Fallback (< 15 Minutes on RTX 3050)
Tier B activates only if zero-shot `Clay v1.5` cosine similarity plus physical gates yields < 80% spot-check separability between dust-stressed scrub and dry Regur fallow around Hindustan Lalpeth or Ghugus. Extract frozen 1024-dim `Clay v1.5` embeddings (or multi-scale FPN features from `Sentinel2_SwinT_SI_MS`, optionally augmented by **BigEarthNet v2.0** `BIFOLD-BigEarthNetv2-0/resnet50-s2-v0.2.0` features, 23.6M params, 0.95 GB modeled FP16 VRAM) concatenated with the six physical indices over ~300 weakly labeled Chandrapur patches (derived from ESA WorldCover 2021 v200, Maus v2 mining polygons, and 30 manually verified local polygons). Fit a **CPU `LightGBM` classifier in < 90 seconds** (0 GB VRAM), or fine-tune a frozen-encoder **`Sentinel2_SwinT_SI_MS` + U-Net head** (~4.5M trainable params, Focal + Dice loss, `256x256`, `BS=4`, AdamW `lr=3e-4`, 15 epochs) in an estimated **8-12 minutes at 1.42 GB modeled peak VRAM**.

#### 4. Cross-Questioning and Trade-Off Audit (Module 1)
- **Why `Clay v1.5` Encoder over `Prithvi-EO-2.0-300M-TL`:** `Prithvi-EO-2.0` was pretrained on 6-band 30 m NASA HLS (`B2, B3, B4, B8A, B11, B12`) and omits Sentinel-2's Red-Edge channels (`B05, B06, B07`), which carry the earliest biophysical signal of dust-induced chlorophyll stress. `Clay v1.5` (10 bands) retains Red-Edge natively at 10-20 m.
- **Pros vs. Cons:** It captures full VNIR-Red-Edge-SWIR biophysics without training. Caveats: `Clay v1.5`'s full checkpoint is 5.16 GB on disk (requiring one-time CPU pruning of the teacher/decoder) with 1,025 tokens per 256x256 chip (requiring `BS=2`).
- **Chandrapur False-Positive Traps and Guardrails:** (1) Dark **Black Cotton Soil (Vertisols/Regur)** exposed after harvest mimics coal dust in RGB and raw `ECDI` (0.91 vs. coal 0.86); guarded by the low VNIR albedo gate (< 0.08 vs. Regur 0.103), ESA WorldCover cropland exclusion (`class 40`), and a 2 km buffer around active pits/CHPs. (2) **March–May dry deciduous teak leaf-off** drops healthy forest NDVI from ~0.82 to ~0.35; guarded by auditing green-belt compliance strictly during the **Oct–Dec peak leaf-on window** (or via same-month inter-annual differencing plus upwind TATR forest normalization).

---

> **Revision 4 (16 Dec, Module 1 dust as measured):** `a_coal` = 0.04 and `a_soil` = 0.10 were checked on the 2026 composite and kept (88.8% of pixels in 12 confirmed coal yards caught, 0.63% of bare farmland away from coal flagged). The 2026 composite is about 10% darker than the 2024 one on stable surfaces, so FCD is reported per year and dust change between years is not reported (DEV-R-14). Details: `Technical_details.md` section 9.

### 3.2 Module 2: Acid Mine Drainage (AMD) and Water Chemical/Color Shift (48-Hour MVP Core) — [Rochan; upstream/downstream deltas: Adhishree]

#### 1. Scientific and Spectral Formulation
Pyrite ($\text{FeS}_2$) oxidation in Chandrapur's Barakar coal seams and spoil heaps generates sulfuric acid and ferrous/ferric iron ($\text{Fe}^{2+} \to \text{Fe}^{3+}$), precipitating reddish-orange **ferric hydroxide/ochre** ($\text{Fe(OH)}_3$), **schwertmannite** (metastable in acidic AMD), **goethite**, and yellow **jarosite** (favored under strongly acidic pH < 3 conditions). This geochemistry matches the January 2025 MPCB observation of **pH 2-3 mine water** entering Motghat Nalla from Durgapur OC and creates two separable optical targets: suspended/dissolved ferric-ochre plumes in water and desiccated secondary iron-sulfate crusts along drainage banks.

1. **Shadow-Robust Surface Water and Pit-Sump Extraction:** Water pixels require consensus between `Prithvi-EO-2.0-300M-TL-Sen1Floods11` probability > 0.50 or combined optical gates (`MNDWI > 0.15` and `AWEI_sh > 0.0`), preventing dark coal pit shadows from masquerading as water:
   $$\text{MNDWI} = \frac{\rho_{B3} - \rho_{B11}}{\rho_{B3} + \rho_{B11}}, \qquad \text{AWEI}_{\text{sh}} = \rho_{B2} + 2.5\rho_{B3} - 1.5(\rho_{B8} + \rho_{B11}) - 0.25\rho_{B12}$$
2. **Turbidity (`NDTI`):** A qualitative relative turbidity anomaly, never a certified laboratory mg/L figure:
   $$\text{NDTI} = \frac{\rho_{B4} - \rho_{B3}}{\rho_{B4} + \rho_{B3}}$$
   > **Revision 2:** `TSS_proxy` is removed. On 0-1 reflectance it only varies from about 2.27 to 3.1.
3. **CIE 1931 Chromaticity and Forel–Ule Water Hue Angle ($\alpha$, van der Woerd and Wernand 2018):** After dark-pixel sun-glint subtraction ($\rho'_{\lambda} = \rho_{\lambda} - \min(\rho_{\text{NIR}}, \rho_{\text{SWIR}})$), visible 10 m Sentinel-2 reflectances (`B2, B3, B4` with boundary-extrapolated `R400` and `R710` terms per van der Woerd and Wernand 2018 Table 2) map into CIE tristimulus space:
   $$X = 8.356\rho'_{400} + 12.040\rho'_{B2} + 53.696\rho'_{B3} + 32.087\rho'_{B4} + 0.487\rho'_{710}$$
   $$Y = 0.993\rho'_{400} + 23.122\rho'_{B2} + 65.702\rho'_{B3} + 16.830\rho'_{B4} + 0.177\rho'_{710}$$
   $$Z = 43.487\rho'_{400} + 61.055\rho'_{B2} + 1.778\rho'_{B3} + 0.015\rho'_{B4}$$
   $$x = \frac{X}{X+Y+Z}, \qquad y = \frac{Y}{X+Y+Z}, \qquad \alpha = \text{atan2}\!\left(y - \tfrac{1}{3},\; x - \tfrac{1}{3}\right) \bmod 2\pi, \qquad \alpha_{\text{corr}} = \alpha + \Delta(\alpha)$$
   Sensor-specific polynomial correction $\Delta(\alpha) = \sum_{k=0}^{5} c_k (\alpha/100)^k$ (and the 5-band 20 m/60 m matrix variant for wider Erai Reservoir pixels) are loaded directly from the published Pitarch et al. (2021) open reference implementation (`doi:10.5281/zenodo.4439646`). Across the natural-water hue continuum (~40 deg in brown waters to ~235 deg in deep-blue waters), our operational triage bands flag acidic ferric-ochre shifts when corrected hue angle collapses into the deep amber-brown regime ($\alpha_{\text{corr}} < 65^\circ$, calibrated locally against clear upstream Erai water).
4. **Split-Medium Ferric Iron Gate (`FI_RB`) and Shoreline Precipitate Indices:**
   $$\text{FI}_{R/B} = \frac{\rho_{B4}}{\rho_{B2}}, \qquad \text{FI}_{\text{bank, SWIR}} = \frac{\rho_{B11}}{\rho_{B8A}}, \qquad \text{Gossan}_{\text{bank}} = \frac{\rho_{B11}}{\rho_{B4}}$$
   Because the Lusatia Sentinel-2 AMD study found no reliable correlation between solid-surface SWIR iron ratios (`B11/B8A`, `B11/B4`) and dissolved Fe3+ over open water (liquid water absorbs SWIR strongly), Module 2 enforces a **Split-Medium Regime**:
   - **Open Water & Pit Sumps (`MNDWI > 0.15`):** AMD triage uses **VNIR Ferric Charge-Transfer (`FI_RB > 2.8`) + High `NDTI` (`> 0.18`) + Hue Angle collapse ($\alpha_{\text{corr}} < 65^\circ$)**, exploiting deep Fe3+ absorption near 488-492 nm (`B2`) versus strong ochre scattering at 665 nm (`B4`) (`FI_RB = 4.25` for simulated pH 2-3 ferric ochre vs. `1.88` for clay silt).
   - > **Revision 3:** the bank rule below was tested on real imagery and is **not specific** (0-0.4% of flagged pixels are near water; see Section 0.9). It must be gated to within 30 m of water or the traced outfall, add `B4/B2`, and be calibrated before use. It is an unvalidated indicator and does not feed the AMD override.
   - **Exposed Nalla Banks & Tailings (`-0.35 < MNDWI <= 0.15`, `NDVI < 0.25`):** Adds `B11/B8A > 1.4` to map desiccated jarosite/goethite/schwertmannite crusts. When archive **NASA EMIT V002** granules intersect Chandrapur, Spectral Angle Mapper (SAM) quantifies continuum-removed absorption depths at **~950-972 nm** (goethite 953 nm, schwertmannite 952 nm, ferrihydrite 972 nm) and **jarosite's diagnostic 2,270 nm Fe-OH bend** against **USGS Spectral Library Version 7** (`doi:10.3133/ds1035`).

> **Revision 4 (16 Dec, Module 2 as built):** (1) `m2_water` uses the optical gates (`MNDWI > 0.15` and `AWEI_sh > 0`); Prithvi is a separate cross-check. (2) The hue angle is uncorrected: the sensor polynomial is not applied, R400 = B02, R710 = B05, so the 65-degree threshold is not directly valid (DEV-R-11). (3) On Nov-Dec 2024 and 2026 the river reaches show no iron-ratio shift across any measurable mine. Following the Phase 2 go/no-go, Module 2 is presented as pit-water and receiving-water screening, with pit water compared against lakes more than 5 km from any mine; reach statistics should use medians, because bank pixels are mixed with soil (DEV-R-12). (4) Pit water is screened with one rule on every water body of at least 1 ha: flagged if iron ratio and NDTI are both above the 95th percentile of water bodies more than 5 km from the mines. Output `data/outputs/m2_water_pools.geojson`, not part of the score (DEV-R-13).

#### 2. Tier A — Primary Pretrained / Zero-Training Pipeline
Zero-shot water, pit-sump, and drainage-channel extraction uses **`ibm-nasa-geospatial/Prithvi-EO-2.0-300M-TL-Sen1Floods11`** (Apache-2.0, ViT-L + UPerNet decoder, 1.28 GB `.pt` checkpoint, 319M parameters). It ingests six bands in exact order, `[B02, B03, B04, B8A, B11, B12]`, as 0-1 reflectance standardized with the **checkpoint's own Sen1Floods11 statistics** (`mean=[0.1413, 0.1380, 0.1235, 0.3090, 0.2045, 0.1191]`, `std=[0.0741, 0.0737, 0.0869, 0.1180, 0.0977, 0.0766]`), at a measured **2.02 GB peak VRAM** (`256x256`, `BS=2`). Build it with `backbone_pretrained=False` and load the checkpoint, so no download is needed.

Output water and 30 m shoreline-bank masks feed directly into an **Upstream-vs.-Downstream Hydrological Differential Engine** built on HydroRIVERS and GLO-30 DEM flow routing. Every mine outfall along the Erai River (Durgapur/Motghat confluence, Bhatadi ML crossing, Hindustan Lalpeth western bank) and Wardha River (Ghugus) is paired against an **upstream control reach 1-3 km above the mine**. Violation triage triggers only when downstream shifts exceed $\Delta\text{FI}_{R/B} = \text{FI}_{R/B,\text{down}} - \text{FI}_{R/B,\text{up}} > +1.0$ and $\Delta\alpha = \alpha_{\text{down}} - \alpha_{\text{up}} < -20^\circ$, ensuring basin-wide sediment spikes cancel out.

> **Revision 2:** reaches are traced water polygons, not buffers of HydroRIVERS lines. Rochan outputs pixel rasters; Adhishree computes the upstream/downstream deltas.

#### 3. Tier B — Minimal Fine-Tuning Fallback (< 5 Minutes on CPU/GPU)
If nonlinear mixing between dissolved Fe3+, algal chlorophyll, and suspended coal fines degrades linear `FI_RB` + Hue Angle separation in mine settling ponds, download **USGS Spectral Library Version 7 Data** (`doi:10.5066/F7RR1WDJ`, public domain), convolve pure and linearly mixed spectra of jarosite, goethite, schwertmannite, ferrihydrite, hematite, clay silt, coal, and water to Sentinel-2 MSI bands, and fit a calibrated **CPU `LightGBM` or 2-layer PyTorch MLP** on 2,000 synthetic mixtures plus ~20 locally verified upstream Erai, CSTPS ash-bund, and pit-pond reference pixels in < 60 seconds (~0.1 GB VRAM).

#### 4. Cross-Questioning and Trade-Off Audit (Module 2)
- **Why `Prithvi-EO-2.0-300M-TL-Sen1Floods11` + Physics over End-to-End Deep Learning AMD Segmentation:** No open global pixel-labeled AMD dataset exists for Indian Gondwana coal mines; training a segmentation CNN from scratch on one or two Chandrapur dates guarantees severe overfitting. Decoupling the task into zero-shot foundation-model water/sump mapping (`Sen1Floods11`) followed by transparent CIE colorimetry and ferric-iron spectroscopy prevents overfitting while keeping every alert physically explainable.
- **Pros vs. Cons:** Runs at zero training cost inside 2.01 GB modeled VRAM, directly ties into MPCB's January 2025 Durgapur enforcement notice, and resolves 10 m narrow-channel anomalies via `B2, B3, B4`. Physical limitation: optical reflectance cannot directly measure colorless dissolved sulfate (SO4^2-) or exact laboratory pH units (`pH 2.5` vs. `pH 4.0`) without paired field spectrophotometry—requiring honest reporting as **"Spectral AMD Anomaly & High-Risk Triage"** rather than certified chemical measurements.
- **Chandrapur False-Positive Traps and Guardrails:** (1) **Monsoon clay-silt turbidity** turns Erai and Wardha rivers muddy brown across July–September; guarded by the **Upstream-vs.-Downstream Differential Gate** ($\Delta\text{FI}_{R/B} \approx 0$, $\Delta\alpha \approx 0$ for basin-wide silt) plus the ferric charge-transfer gate (`FI_RB > 2.8`, `NDTI > 0.18`). (2) **MAHAGENCO's CSTPS fly-ash bund** (2,658 ha, 115.99 Mm3 capacity) produces grey-white alkaline supernatant water; masked as a distinct industrial receptor (high `B2` brightness, low `FI_RB < 1.5`). (3) **Sub-pixel bank mixing in narrow channels** (Motghat Nalla < 15 m wide) drives 20 m `MNDWI` negative; computing `FI_RB` and `NDTI` at native **10 m resolution** inside a 30 m DEM-routed centerline buffer captures both narrow acidic streams and ferric-ochre bank precipitates.

---

### 3.3 Module 3: Overburden (OB) Dump Stability and Slope Failure Risk (Phase-2 Plug-In Extension) — [Rochan]

#### 1. Scientific and Physical Formulation
Open-cast OB dump failures in India (such as the 2016 Rajmahal OC collapse) arise from the convergence of oversteepened slopes, rainwater pore-pressure infiltration, weak basal clay/Black Cotton Soil strata, and progressive creep deformation. Module 3 combines static DEM terrain geometry with all-weather Sentinel-1C/1D C-band radar physics:

$$\beta = \arctan\!\left(\sqrt{\left(\frac{\partial z}{\partial x}\right)^2 + \left(\frac{\partial z}{\partial y}\right)^2}\right) \cdot \frac{180^\circ}{\pi}, \qquad \text{TWI} = \ln\!\left(\frac{a}{\tan\!\big(\max(\beta,\; 0.001^\circ)\big)}\right)$$

$$\text{RVI}_{S1} = \frac{4\sigma^0_{VH}}{\sigma^0_{VV} + \sigma^0_{VH}} \;\; (\text{linear power}), \qquad \gamma = \frac{|\langle C_1 C_2^* \rangle|}{\sqrt{\langle |C_1|^2 \rangle \langle |C_2|^2 \rangle}}, \qquad d_{\text{LOS}} = -\frac{\lambda}{4\pi}\Delta\phi_{\text{unwrapped}}$$

Terrain slope $\beta$ derived from Copernicus GLO-30 DEM is checked against dual Indian statutory limits: **Warning ($\beta > 28^\circ$)** per MPCB Chandrapur CTO conditions and **Critical ($\beta > 33.7^\circ$ [1V:1.5H] or $> 37.5^\circ$ / height > 30 m unbenched)** per CMR 2017 Regulation 108(4). Topographic Wetness Index (`TWI`, Beven and Kirkby 1979, with 0.001 deg flat-cell protection) locates rainwater convergence zones at OB dump toes and failed garland drains, restricted strictly to sloping OB dump benches and footslopes to avoid the flat-floodplain "TWI Paradox." Dual-pol Sentinel-1 Radar Vegetation Index (`RVI_S1`, linear power units) audits vegetative reclamation through monsoon clouds (low `RVI_S1 < 0.35` flags unstabilized bare spoil). Because Sentinel-1 C-band ($\lambda \approx 5.55\text{ cm}$) obeys a Nyquist phase-aliasing limit of $\lambda/4 \approx 1.39\text{ cm}$ per pixel between passes, Module 3 fuses **coherence-gated LOS deformation velocity** ($|v_{\text{LOS}}| > 15\text{ mm/yr}$ strictly where $\gamma \ge 0.35$) with **anomalous monsoon coherence collapse** ($\Delta\gamma = \gamma_{\text{dry}} - \gamma_{\text{monsoon}} > 0.35$ on bare slopes with $\beta > 25^\circ$).

#### 2. Tier A — Primary Pretrained / Zero-Training Pipeline
Interferogram generation offloads at $0 cost to **NASA ASF HyP3 On-Demand Burst InSAR (`INSAR_ISCE_BURST` / `INSAR_ISCE_MULTI_BURST`, `5x1` looks -> 20 m pixel spacing)** via `asf_search` and `hyp3_sdk`, processing Sentinel-1C/1D VV bursts (1 credit per single-burst pair from 8,000 free monthly credits) with automated GLO-30 topographic phase removal, Goldstein-Werner filtering (0.5), water masking, and SNAPHU MCF unwrapping, optionally followed by lightweight local **MintPy** SBAS inversion.

#### 3. Tier B — Minimal Fine-Tuning Fallback (< 20 Minutes on RTX 3050)
Use **`ibm-nasa-geospatial/Landslide4sense`** (MIT License; 3,799 train / 245 val / 800 test `128x128x14` patches combining 12 Sentinel-2 bands plus ALOS PALSAR Slope and DEM, loaded via Hugging Face auto-converted Parquet shards to bypass HDF5 packager rate limits). Fine-tune **`smp.Unet(encoder_name="resnet34", encoder_weights="imagenet", in_channels=14)`** (~24.4M params, **1.87 GB modeled peak VRAM** at `BS=8`, FP16 AMP) or **`Prithvi-EO-2.0-100M-TL`** (87M encoder + LoRA `r=8` + convolutional terrain pyramid, **1.41 GB modeled peak VRAM**, `BS=4`) using combined **Weighted BCE (`pos_weight=25`) + Lovasz-Hinge Loss** (matching the 2026 Landslide4Sense protocol addressing 49:1 foreground imbalance) for 10-15 epochs (~12-18 minutes on RTX 3050).

#### 4. Cross-Questioning and Trade-Off Audit (Module 3)
- **Why ASF HyP3 Burst InSAR + GLO-30 DEM/S1-RTC over Local SNAP DInSAR or L-Band SAR:** Local SNAP TOPSAR processing on 16 GB Windows RAM risks memory exhaustion during full-swath coregistration, while commercial L-band SAR (ALOS-2) violates the $0 mandate. ASF HyP3 provides free ISCE2-processed 20 m Sentinel-1C/1D interferograms with zero local preprocessing overhead.
- **Pros vs. Cons:** Delivers all-weather monsoon surveillance directly linked to Indian statutory dump-slope ceilings (28 deg MPCB CTO; 33.7/37.5 deg CMR 2017) within <= 1.87 GB modeled VRAM. Caveats: HyP3 queue latency (typically hours) precludes synchronous live execution inside a 48-hour demo, and **Copernicus GLO-30 DEM** is a static DSM derived from WorldDEM, meaning newly raised active external OB dumps show outdated elevation/slope geometry until supplemented by current agency UAV/LiDAR DEMs via our modular `DEMProvider` interface.
- **Chandrapur False-Positive Traps and Guardrails:** (1) C-band coherence drops rapidly ($\gamma < 0.25$) over vegetated reclaimed dumps and active dumper unloading benches; suppressed via `NDVI`/`RVI_S1` gating and optical haul-zone masks. (2) Intense July rain increases soil dielectric constant and spikes $\sigma^0_{VV}$ uniformly, while deep pit highwalls cause radar layover; subtracting scene-median $\Delta\sigma^0_{VV}$ over flat non-mining soil cancels uniform rainfall shifts, and combining ascending plus descending tracks mitigates directional layover.

---

### 3.4 Module 4: Diversion Edge and Forest/Lease Boundary Encroachment (Phase-2 Plug-In Extension) — [Adhishree]

#### 1. Scientific and Physical Formulation
Auditing unauthorized pit expansion, illegal haul roads, and canopy clearing near the **TATR ESZ** (0.95 km from Bhatadi), **Bhandak RF**, and **RF Compartment 485** (Hindustan Lalpeth) requires crisp spatial edges without spectral distortion. Because Sentinel-2 lacks a native panchromatic band while Landsat 8/9's 15 m panchromatic band is coarser than Sentinel-2's native 10 m grid, Module 4 applies **Gram-Schmidt Spectral Sharpening** (20 m -> 10 m) paired with bi-temporal change vectors:

$$P_{10} = \sum_{k \in \{B2, B3, B4, B8\}} w_k \rho_{k,10\text{m}}, \qquad \hat{\mathbf{M}}_{j,10\text{m}} = \tilde{\mathbf{M}}_{j,10\text{m}} + g_j \left(P_{10} - P_{\text{sim}}\right)$$

$$\text{BSI} = \frac{(\rho_{B11} + \rho_{B4}) - (\rho_{B8} + \rho_{B2})}{(\rho_{B11} + \rho_{B4}) + (\rho_{B8} + \rho_{B2})}, \qquad \Delta\text{BSI} = \text{BSI}_{t2} - \text{BSI}_{t1}, \qquad \Delta S = \left\|\mathbf{r}_{t2} - \mathbf{r}_{t1}\right\|_2$$

Here $\tilde{\mathbf{M}}_{j,10\text{m}}$ is the bilinearly upsampled 20 m SWIR/Red-Edge band (`B5, B6, B7, B8A, B11, B12`), $P_{\text{sim}}$ is the histogram-matched simulated 20 m pan guide, and $g_j = \text{Cov}(\tilde{\mathbf{M}}_j, P_{\text{sim}}) / \text{Var}(P_{\text{sim}})$ is the Gram-Schmidt projection gain. Where a cloud-free archive **PRISMA 5 m PAN** scene is available, the same Gram-Schmidt formulation sharpens imagery to 5 m; Brovey transform is restricted strictly to visual display because its multiplicative normalization distorts quantitative band ratios. Combining multi-azimuth Sobel edge magnitude on 10 m `B8/B4` (eliminating single-azimuth solar lineament bias) with same-season bare-soil surges ($\Delta\text{BSI} > +0.20$ and $\Delta\text{NDVI} < -0.25$, e.g., Nov 2024 vs. Nov 2026) proposes candidate diversion pockets contiguous to existing mine perimeters.

#### 2. Tier A — Primary Pretrained / Zero-Training Pipeline
Bi-temporal change detection suppresses seasonal crop variation while highlighting geometric excavations and haul roads. High-confidence change clusters inside a **500 m exterior collar** around each mine generate bounding-box and foreground-point prompts for **`facebook/sam2.1-hiera-tiny`** (Apache-2.0, **39M params**, Aug 2025 release; **1.85 GB modeled FP16 VRAM** at `BS=1`, native `1024x1024` internal grid). Prompted segmentation avoids over-fragmentation of blind "segment everything" sweeps over 10 m pixels, snapping clean pit rims and haul edges that are vectorized (`rasterio.features.shapes`) and topologically intersected (`Shapely`) against the **TATR ESZ KML** and surrogate forest/lease boundaries to report exact breach area (ha) and maximum penetration distance (m).

#### 3. Tier B — Minimal Fine-Tuning Fallback (< 15 Minutes on RTX 3050)
Train a Siamese **`smp.FPN(encoder_name="mit_b0", encoder_weights="imagenet")`** (~3.7M params, **1.17 GB modeled peak VRAM** at `BS=8`) or **`smp.Unet("mobilenet_v2")`** (~6.6M params, **1.28 GB modeled peak VRAM**) on the **Onera Satellite Change Detection (OSCD)** dataset (24 co-registered 13-band Sentinel-2 pairs: 14 train / 10 test pixel-level urban/road excavation masks, Daudt et al. IGARSS 2018), augmented with bi-temporal Chandrapur mining expansion patches labeled via Maus v2 / Tang & Werner (2023) against 2026 Sentinel-2. Training on concatenated `[t1, t2, |t2 - t1|]` `256x256` chips with Dice + Focal Loss for 20 epochs completes in < 10 minutes on the RTX 3050.

#### 4. Cross-Questioning and Trade-Off Audit (Module 4)
- **Why Gram-Schmidt S2 (10 m) + Prompted `SAM 2.1-hiera-tiny` over Landsat 15 m PAN or Deep Super-Resolution (e.g., S2DR3):** Landsat 8/9's 15 m PAN remains coarser than native 10 m Sentinel-2 bands, while credit-capped/restricted commercial super-resolution platforms such as GammaEarth S2DR3 (non-commercial academic allowances only, paid beyond quota) violate unrestricted $0 local execution and risk hallucinating edge artifacts. Gram-Schmidt runs locally with superior spectral preservation while prompted `SAM 2.1-hiera-tiny` fits inside 1.85 GB modeled VRAM.
- **Pros vs. Cons:** Produces crisp polygonized breach vectors with area (ha) and distance-to-TATR metrics at zero training cost. Limitation: 10 m spatial resolution cannot reliably resolve narrow < 5 m forest cart tracks beneath closed tree canopy until clearing width reaches ~10-15 m.
- **Chandrapur False-Positive Traps and Guardrails:** (1) Open surrogate OSM `landuse=quarry` polygons can deviate by 10-30 m from legal WCL lease pillars; Module 4 enforces a **20 m (2-pixel) Positional Uncertainty Deadband** around open surrogate lease edges (flagging alerts strictly as *"Unverified Perimeter Expansion — DGPS Lease Check Required"*), reserving a stricter **10 m check** exclusively for the official Chandrapur District **TATR ESZ KML**. (2) Post-harvest agricultural plowing mimics bare excavation via $\Delta\text{BSI}$; requiring **spatial connectivity (<= 50 m from existing pit/haul networks)** plus **temporal persistence across >= 2 consecutive dry-season months** filters out transient farm tilling.

---

## 4. Multi-Sensor Fusion and Regulatory Compliance Scoring Engine — [Adhishree]

### 4.1 Hierarchical Spatial Fusion Architecture — [Adhishree]

Module GeoTIFFs (ZSTD COGs in `EPSG:32644`) are vectorized and joined inside a deterministic **`GeoPandas` + `Shapely`** engine structured around four nested statutory zones per mine:

1. **Zone A — Core Mining Lease (Surrogate/Official Polygon):** Audits **33% Green-Belt Coverage** (M1), internal pit-sump AMD intensity (M2), and OB dump slope/TWI/InSAR stability (M3).
2. **Zone B — 500 m Downwind Air Buffer (`G.S.R. 742(E)` Ring):** Intersects M1 coal-dust footprints (`FCD`) and upwind-normalized canopy stress ($\Delta\text{NDRE}$) with adjacent habitations (e.g., Chincholi Village 0.5 km from Bhatadi; Chandrapur city 5 km from Lalpeth) to escalate to NAAQS thresholds.
3. **Zone C — Downstream Hydrological Corridor (30 m Buffered Erai/Motghat/Wardha Reaches, 0-5 km Downstream):** Evaluates M2 downstream `FI_RB`, `NDTI`, and Forel–Ule hue angle ($\alpha$) relative to paired 1-3 km upstream controls.
4. **Zone D — Ecological Sensitivity Collar (TATR ESZ KML + 1 km NDZ + RF Surrogate Canopy):** Quantifies M4 perimeter encroachment area (ha) and distance to TATR Buffer/ESZ and southern wildlife corridors.

### 4.2 Auditable Mine Compliance Risk Score (0-100) and Statutory Override Triggers — [Adhishree]

To prevent a critical legal breach (such as discharging pH 2-3 acid mine drainage into a drinking-water tributary) from being masked by compliant scores in other domains, our **Mine Compliance Risk Score (`CRS`, 0-100)** combines a weighted multi-module sum with **non-compensatory Statutory Override Penalties** ($P_{\text{override}} = \min(20, \sum \text{active triggers})$):

$$\text{CRS} = \min\!\left(100,\;\; \sum_{i=1}^{4} w_i S_i + P_{\text{override}}\right), \qquad \sum_{i=1}^{4} w_i = 1.0$$

Full 4-module weights are `w1 = 0.30` (M1 Dust & Green-Belt), `w2 = 0.30` (M2 AMD & Water Shift), `w3 = 0.20` (M3 OB Dump Stability), and `w4 = 0.20` (M4 Encroachment). In **48-Hour 2-Module MVP Mode** (M3 and M4 inactive), active weights renormalize automatically to `w1' = 0.50` and `w2' = 0.50`, and the dashboard stamps `"MVP Mode (M1+M2 Active; M3/M4 Phase-2 Pending)"` on every scorecard and exported PDF. Each sub-score ($S_i \in [0, 100]$) scales linearly from verified physical indicators:

$$S_1 = 0.50\,\text{clip}\!\left(\frac{33 - \text{GB\%}}{33} \times 100,\, 0, 100\right) + 0.30\,(100\cdot\text{FCD}_{500\text{m, p90}}) + 0.20\,\text{clip}\!\left(\frac{-\Delta\text{NDRE}_{\text{norm}}}{0.25} \times 100,\, 0, 100\right)$$

$$S_2 = 0.50\,\text{clip}\!\left(\frac{\Delta\text{FI}_{R/B}}{2.5} \times 100,\, 0, 100\right) + 0.30\,\text{clip}\!\left(\frac{-\Delta\alpha}{60^\circ} \times 100,\, 0, 100\right) + 0.20\,(100\cdot\text{BankOchreFrac})$$

**Update 17 December 2026 (DEV-R-17): the formula in the running code differs from the $S_2$ line above.** $S_2 = \text{clip}\left(\frac{\Delta\text{FI}_{R/B}}{2.5} \times 100, 0, 100\right)$, the iron colour term alone. The bank-ochre term was dropped on 16 Dec (DEV-S-16) and the hue term on 17 Dec, because the hue angle has no sensor correction and overlaps the iron index. Hue is still measured, shown, and is one of the three conditions of the acid-water alert below. Risk bands are Low below 50, Watch 50 to 79.9, Critical 80 and above. The land score $S_1$ is measured in a 500 m ring around the mine, not inside its outline. The illustrative table further down uses the original design numbers, not real results; the real scores are in `Technical_details.md` section 24.6.

$$S_3 = 0.40\,\text{clip}(250\cdot\text{PctArea}_{\beta>28^\circ},\, 0, 100) + 0.35\,\text{clip}\!\left(\frac{\Delta\gamma_{\text{monsoon}}}{0.50} \times 100,\, 0, 100\right) + 0.25\,\text{clip}\!\left(\frac{\text{TWI}_{\text{toe, p90}} - 7}{6} \times 100,\, 0, 100\right)$$

$$S_4 = 0.60\,\text{clip}\!\left(\frac{\text{BreachHa}_{\text{ESZ/RF}}}{5.0} \times 100,\, 0, 100\right) + 0.40\,\text{clip}\!\left(\frac{\text{ExternalExpansionHa}}{15.0} \times 100,\, 0, 100\right)$$

| Automated Regulatory Trigger | Physical Threshold Condition | Statutory Norm Cited | Override Penalty (Capped at +20) | Routed Stakeholder Action |
| :--- | :--- | :--- | :--- | :--- |
| **CRITICAL WATER ALERT (AMD Plume)** | Downstream Erai/Wardha/Nalla reach exhibits Delta FI_RB > +1.5 AND Hue alpha < 65 deg AND Delta NDTI > +0.15 | Water Act 1974 Sec. 33A; `G.S.R. 742(E)` (pH 5.5-9.0, TSS <= 100 mg/L); Schedule VI `G.S.R. 801(E)` (Fe <= 3.0 mg/L) | **+15 pts** (Auto-escalates CRS toward Critical Tier >= 80) | **MPCB SRO Chandrapur:** Dispatch mobile pH/Fe sampling team to exact outfall lat/lon within 24 hrs. |
| **TATR ESZ / RF BREACH ALERT** | Persistent (> 2 mo) Delta BSI > +0.20 excavation intersecting official TATR ESZ KML or RF buffer (> 0.5 ha outside deadband) | Wildlife (Protection) Act 1972; TATR ESZ Notification `S.O. 3249(E)` (11.09.2019, amended 16.12.2024); FCA 1980 | **+15 pts** | **Maharashtra Forest Dept (Chandrapur DCF):** Issue beat-guard DGPS boundary verification and stop-work audit. |
| **GREEN-BELT & DUST DEFICIT** | Lease peak leaf-on green belt < 25% (vs. 33% EC norm) OR `FCD_500m > 0.45` overlapping village buffer | Air Act 1981 Sec. 31A; `G.S.R. 742(E)` & NAAQS `G.S.R. 826(E)`; MoEFCC 33% Green-Belt EC clause | **+0 pts** *(weighted directly via w1 = 0.30)* | **MPCB + Chandrapur DMF:** Prioritize chemical fogging (MgCl2), tarred haul roads, & DMF peripheral afforestation. |
| **MONSOON DUMP SLIP HAZARD (Phase-2)** | External OB dump slope > 28 deg (or > 33.7 deg) co-located with monsoon Delta gamma > 0.35 & high toe TWI > 10.5 | MPCB CTO (<= 28 deg slope); **CMR 2017 Reg. 108(4)** (<= 30 m bench, <= 1V:1.5H, <= 37.5 deg) | **+10 pts** | **DGMS / WCL Safety Officer & District Collector:** Inspect garland drains, toe tension cracks, & bench re-profiling. |

### 4.3 Illustrative Monte Carlo Sensitivity Calibration (N = 2,000) — [Adhishree]

To audit weighting bias and uncertainty prior to live scoring, a 2,000-trial Monte Carlo simulation across illustrative pre-demo scenarios (Dirichlet weight jitter with `concentration = 50` [~+/-5-7%] plus Gaussian sub-score noise $\sigma = 6$) confirms stable separation of critical Erai-TATR clusters and alignment between the 48-hour 2-Module MVP and full 4-Module model:

> **Revision 2:** the scores below are invented examples, not results. In MVP mode only the AMD override can fire, because TATR breach detection belongs to Module 4.

| Mine Cluster (Illustrative Pre-Demo Scenario) | S1 (M1) | S2 (M2) | S3 (M3) | S4 (M4) | Override | Full 4-Mod CRS | 90% Monte Carlo CI | MVP 2-Mod CRS | Risk Tier |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Durgapur OC** (Active, 1.25 km TATR Buf, Jan 2025 AMD) | 78 | 92 | 65 | 55 | +15 | **90.0** | [84.1, 96.0] | **100.0** | Critical (>= 80) |
| **Bhatadi Exp OC** (Active, 0.95 km TATR ESZ, Erai in ML) | 72 | 68 | 70 | 82 | +15 | **87.4** | [82.0, 92.3] | **70.0** | Critical (>= 80) full; Watch in MVP |
| **Hindustan Lalpeth OC** (Active, 5 km city, RF Comp 485) | 80 | 62 | 58 | 60 | 0 | **66.2** | [60.4, 71.5] | **71.0** | Watch (50-79) |
| **Ghugus OC** (Active, Wani Area, Wardha River, 1,020 ha) | 74 | 70 | 62 | 40 | 0 | **63.6** | [57.7, 69.7] | **72.0** | Watch (50-79) |
| **Padmapur OC** (Mothballed / Legacy Control, TATR Road) | 42 | 48 | 52 | 25 | 0 | **42.4** | [36.8, 47.8] | **45.0** | Low (< 50) |

#### Cross-Questioning and Trade-Off Audit: Compliance Scoring Engine
- **Why Weighted Linear Fusion + Non-Compensatory Overrides over Black-Box ML Risk Scoring or Simple Averages:** Public regulators (MPCB, District Collector, Forest DCF) must transparently justify inspection prioritization. Black-box ML risk scores fail administrative auditability, while simple linear averages suffer from compensatory masking (where a severe river-acidification breach is diluted by zero forest encroachment). Explicit statutory overrides prevent masking while preserving one-to-one traceability to Indian environmental law.
- **Primary Failure Mode and Guardrail:** Treating satellite risk scores as legally binding proof of statutory non-compliance fails under Indian EPA 1986 evidentiary standards (spectral proxies cannot certify `TSS > 100 mg/L` or `pH < 5.5` in court). Every GeoJSON feature and PDF Audit Brief therefore embeds a **Confidence Tier (`High / Medium / Low` driven by clear-pixel fraction and boundary source)** alongside a mandatory banner: *"Satellite Environmental Triage Score — Engineered to prioritize rapid MPCB, DMF, and Forest Department field sampling and DGPS verification, not substitute statutory laboratory assays."*

---

## 5. Memory-Safe System Architecture (16 GB RAM / 4 GB VRAM) and GIS Dashboard

### 5.1 End-to-End System Architecture (Mermaid) — [Rochan + Adhishree + Bhavna]

```mermaid
flowchart TD
    subgraph ING["1. Zero-Cost Open Ingestion Layer"]
        PC["Planetary Computer STAC<br/>S2 L2A, S1 RTC, L8/9, WorldCover"]
        E84["Element 84 Earth Search<br/>Fallback S2 L2A & GLO-30 DEM"]
        CMR["NASA Earthdata CMR / ASF<br/>EMIT V002 & HyP3 Burst InSAR (P2)"]
        VEC["Open Vector Surrogates<br/>OSM + Maus v2 + chanda.nic.in TATR KML<br/>+ HydroRIVERS"]
    end

    subgraph TILE["2. Memory-Safe Windowed Tiling Engine (RAM < 8 GB)"]
        NORM["Radiometric & Cloud Gate<br/>Baseline 04.00 (-1000 Offset)<br/>SCL Mask {0,1,3,8,9,10} + 45d Median"]
        WIN["rioxarray + rasterio.windows<br/>1024x1024 I/O Chunks -> 256x256 Chips<br/>Stride 192, Overlap 32px (~217 Masked Tiles)"]
    end

    subgraph INF["3. Sequential FP16 Inference & Physics Engine (VRAM <= 2.6 GB)"]
        M1["MVP Core — Module 1<br/>Dust & Green-Belt<br/>NDRE/SVHI/ECDI + Albedo Gate<br/>Clay v1.5 Enc (FP16)"]
        M2["MVP Core — Module 2<br/>AMD & Water Shift<br/>Prithvi-2.0-Sen1Floods11 (FP16)<br/>CIE Forel-Ule + Fe3+ (B4/B2) + Up/Down Delta"]
        P2["Phase-2 Plug-Ins (Drop-In)<br/>M3: HyP3 InSAR + DEM Slope/TWI + S1 SwinB<br/>M4: Gram-Schmidt 10m + SAM 2.1-tiny"]
        FLUSH["Explicit VRAM/RAM Flush<br/>del model -> gc.collect() -> empty_cache()"]
    end

    subgraph FUSE["4. Regulatory Fusion & Audit Layer"]
        GEO["GeoPandas + Shapely Spatial Join<br/>Lease, 500m Air, Erai/Wardha, TATR ESZ"]
        CRS["Compliance Risk Engine (0-100)<br/>Weighted CRS + Statutory Overrides<br/>+ Monte Carlo Uncertainty"]
        OUT["Artifact Store (Local Disk)<br/>ZSTD COGs, Styled PNGs, Compliance GeoJSON"]
    end

    subgraph UI["5. Interactive GIS Dashboard (Streamlit)"]
        MAP["Folium + SideBySideLayers Swipe<br/>localtileserver / Pre-rendered Overlays<br/>st_folium (Session-Cached, Zero Rerun Loops)"]
        PLOT["Plotly Analytics<br/>Per-Mine Scorecards + S2/EMIT Spectral Curves"]
        EXP["One-Click Regulatory Export<br/>GeoJSON Bundle + fpdf2 MPCB/DMF PDF Brief"]
    end

    PC & E84 & CMR --> NORM --> WIN
    WIN --> M1 --> FLUSH --> M2 --> FLUSH
    WIN -. Phase-2 .-> P2 -.-> FLUSH
    M1 & M2 & P2 --> GEO
    VEC --> GEO --> CRS --> OUT
    OUT --> MAP & PLOT & EXP
```

### 5.2 Strict Hardware Budgeting (Windows 11, 16 GB System RAM, RTX 3050 4 GB VRAM) — [Rochan]

Reading a single 10-band Sentinel-2 scene across our 2,150.3 km2 AOI at 10 m occupies **820.6 MB in `float32`**, and stacking two dates with intermediate `float64` arrays balloons to **6.41 GB** before loading any neural network. On the GPU side, Windows 11 WDDM desktop composition plus PyTorch CUDA context reserves roughly **550 MB**, leaving ~3.0 GB of usable tensor headroom under our `<= 3.50 GB` safety ceiling (assuming a conservative 1.20x caching allocator fragmentation factor).

#### RTX 3050 (4 GB VRAM) Analytical Model Budget (Ceiling <= 3.50 GB)

| Model & Execution Mode (256x256 Tiles unless noted) | Active GPU Params (M) | Weights (MB) | Opt + Grad (MB) | Modeled Peak VRAM (GB) | RTX 3050 4 GB Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Prithvi-EO-2.0-300M-TL (Full AMP Fine-Tuning, BS=2) | 304.0 | 580 | 4,639 | **8.29** | **OOM / EXCEEDS CEILING** |
| Clay v1.5 Full Model (Enc+Dec+Teacher, 632M, FP32) | 632.0 | 2,411 | 0 | **5.12** | **OOM / EXCEEDS CEILING** |
| Prithvi-EO-2.0-300M-TL (LoRA r=8 + FPN Head, GradCkpt, BS=2) | 306.0 (3.2M train) | 584 | 49 | **2.31** | PASS (Tier B <= 3.5 GB) |
| Clay v1.5 Encoder-Only (311.4M, P=8, BS=2, SDPA FP16 Inf) | 311.4 | 594 | 0 | **2.03** | PASS (Tier A <= 3.5 GB) |
| Prithvi-EO-2.0-300M-TL-Sen1Floods11 (Enc+UPerNet, BS=2, FP16 Inf) | 335.0 | 639 | 0 | **2.01** | PASS (Tier A <= 3.5 GB) |
| SMP UNet + ResNet34 (24.4M, Full AMP FT, BS=8) | 24.4 | 47 | 372 | **1.87** | PASS (Tier B <= 3.5 GB) |
| facebook/sam2.1-hiera-tiny (39M, 1024px internal, BS=1, FP16 Inf) | 39.0 | 74 | 0 | **1.85** | PASS (Tier A <= 3.5 GB) |
| Prithvi-EO-2.0-100M-TL (87M Enc + LoRA r=8 + FPN, BS=4, FP16) | 90.0 (3.5M train) | 172 | 53 | **1.41** | PASS (Tier B <= 3.5 GB) |
| SMP UNet + MobileNetV2 (6.6M, Full AMP FT, BS=8) | 6.6 | 13 | 101 | **1.28** | PASS (Tier B <= 3.5 GB) |
| SMP FPN + MiT-B0 (3.7M, Full AMP FT, BS=8) | 3.7 | 7 | 56 | **1.17** | PASS (Tier B <= 3.5 GB) |
| BIFOLD-BigEarthNetv2-0/resnet50-s2-v0.2.0 (23.6M, BS=8, FP16 Inf) | 23.6 | 45 | 0 | **0.95** | PASS (Tier A <= 3.5 GB) |

#### Windows 11 System RAM Budget (16 GB Total, Pipeline Ceiling < 12.0 GB)

| System RAM Component | Modeled Allocation (GB) | Engineering Control Mechanism |
| :--- | :--- | :--- |
| Windows 11 OS + Browser (Streamlit UI Tab) | 4.20 | Baseline OS & browser footprint |
| Model Checkpoint Load Peak (CPU Staging) | 1.35 | Encoder-only staging; immediately freed via `gc.collect()` after `.to("cuda")` |
| Python Runtime + PyTorch/GDAL/GeoPandas Libs | 1.10 | `num_workers=0` prevents Windows process duplication |
| GDAL Block Cache (`GDAL_CACHEMAX`) | 0.50 | Hard-capped via `GDAL_CACHEMAX=512` env var |
| Streamlit Cached GeoJSON + Pre-rendered PNG/COG Tiles | 0.45 | Pre-rendered overlays & simplified compliance polygons |
| GeoPandas Vector Buffers + Spatial Join (Chandrapur AOI) | 0.25 | Clipped strictly to 2,150.3 km2 bbox |
| Windowed COG Chunk (1024x1024x10b float32, 2 dates) | 0.08 | `rasterio.windows` + `rioxarray` `cache=False` |
| 256x256 Batch Tensor Buffer (BS=4, CPU->GPU) | 0.05 | Explicit `del x, preds` per mini-batch |
| **TOTAL PEAK SYSTEM RAM (STREAMED)** | **7.98 GB** | **8.02 GB physical headroom (4.02 GB under 12.0 GB ceiling)** |

Two strict runtime disciplines prevent hardware failures: (1) **Sequential Single-Model GPU Residency** (`del model; gc.collect(); torch.cuda.empty_cache()` between modules), and (2) **Windows 11 Memory & Allocator Guards** (`num_workers=0`, `GDAL_CACHEMAX=512`, and `PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:128,garbage_collection_threshold:0.7` set before importing `torch` or `rasterio`).

### 5.3 Concrete Memory-Safe Python Execution Pattern — [Rochan]

> **Revision 2:** `del model` inside a function does not free GPU memory while the caller still holds a reference. The caller must `del model` and then call `flush_gpu()`. Use `predictor=3` for float rasters.

```python
import gc, os
# Set Windows 11 RAM & CUDA fragmentation guards BEFORE importing torch/rasterio
os.environ["GDAL_CACHEMAX"] = "512"  # Cap GDAL block cache to 512 MB
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "max_split_size_mb:128,garbage_collection_threshold:0.7"

import numpy as np
import rasterio
from rasterio.windows import Window
import rioxarray as rxr
import torch

def stream_cog_inference(cog_paths: list[str], out_path: str, model: torch.nn.Module,
                         tile_size: int = 256, overlap: int = 32, batch_size: int = 4):
    """Windowed COG reader/writer targeting <12 GB RAM and <=3.5 GB VRAM on RTX 3050."""
    stride = tile_size - 2 * overlap  # 192 px valid core per 256x256 tile
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device).eval()

    with rasterio.open(cog_paths[0]) as ref:
        profile = ref.profile.copy()
        height, width = ref.height, ref.width
        profile.update(count=1, dtype="float32", tiled=True,
                       blockxsize=256, blockysize=256, compress="zstd", predictor=3)

    srcs = [rasterio.open(p) for p in cog_paths]
    try:
        with rasterio.open(out_path, "w", **profile) as dst:
            batch_chips, batch_meta = [], []

            def flush_batch():
                if not batch_chips:
                    return
                x = torch.from_numpy(np.stack(batch_chips)).to(device, non_blocking=True)
                with torch.inference_mode(), torch.amp.autocast("cuda", dtype=torch.float16):
                    preds = model(x).float().cpu().numpy()
                for pred, (win_core, r0, r1, c0, c1) in zip(preds, batch_meta):
                    dst.write(pred[0, r0:r1, c0:c1], 1, window=win_core)
                del x, preds
                batch_chips.clear(); batch_meta.clear()

            for row in range(0, height, stride):
                for col in range(0, width, stride):
                    r_start, c_start = max(0, row - overlap), max(0, col - overlap)
                    r_stop = min(height, row + stride + overlap)
                    c_stop = min(width, col + stride + overlap)
                    read_win = Window(c_start, r_start, c_stop - c_start, r_stop - r_start)

                    bands = [s.read(1, window=read_win, out_dtype="float32") for s in srcs]
                    chip = np.zeros((len(bands), tile_size, tile_size), dtype=np.float32)
                    h_act, w_act = bands[0].shape
                    chip[:, :h_act, :w_act] = np.stack(bands, axis=0)

                    core_h = min(stride, height - row)
                    core_w = min(stride, width - col)
                    win_core = Window(col, row, core_w, core_h)
                    r0, c0 = row - r_start, col - c_start
                    batch_chips.append(chip)
                    batch_meta.append((win_core, r0, r0 + core_h, c0, c0 + core_w))

                    if len(batch_chips) == batch_size:
                        flush_batch()
            flush_batch()
    finally:
        for s in srcs:
            s.close()
        del model
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
```

For multi-date compositing prior to tiled inference, open STAC COGs lazily via `rxr.open_rasterio(href, chunks={"x": 512, "y": 512}, cache=False)` and export ZSTD GeoTIFFs with `da.rio.to_raster(out_tif, windowed=True, tiled=True, compress="zstd")` so `rioxarray` writes block-by-block without duplicating full arrays in RAM.

### 5.4 Interactive GIS Dashboard Design (Streamlit + Folium/Leafmap + Plotly + `fpdf2`) — [Adhishree: dashboard; Rochan: PDF report]

> **Revision 3:** Tabs 1 and 2 below are combined into one tab. The map is on top; underneath are the ranking table with Module 1 and 2 scores, risk category and bank-ochre indicator. Clicking a mine selects its scorecard through the shared `mine_id`. The other tabs are unchanged.

The regulatory front-end runs locally in **Streamlit** as a four-tab command center:
1. **Tab 1 — Basin Risk Overview & Before/After Swipe Inspector:** Uses a **plain `folium.Map`** (avoiding un-converted `leafmap.foliumap.Map` subclasses that cause stale renders in Streamlit) paired with **`folium.plugins.SideBySideLayers`** (swiping Nov 2024 vs. Dec 2026 True Color, or Dec 2026 True Color vs. M1 Dust/NDRE Stress and M2 AMD Ferric-Ochre Plumes). Local GeoTIFFs serve via **`localtileserver`** (installed via `conda-forge`) with an automatic zero-dependency fallback to georeferenced RGBA PNG `folium.raster_layers.ImageOverlay` layers (`EPSG:4326`), rendered via `st_folium(..., key="chandrapur_map", returned_objects=["last_object_clicked"])` and persisted in `st.session_state` to prevent click-triggered full reruns.
2. **Tab 2 — Per-Mine MPCB/DMF Scorecard:** Displays KPI cards for Lease Green-Belt % (vs. 33% norm), Downwind Dust Footprint (ha), Downstream AMD Shift ($\Delta\text{FI}_{R/B}$, $\Delta\alpha$), Confidence Tier, and Monte Carlo 90% CI.
3. **Tab 3 — Spectral Signature Diagnostics (Plotly):** Clicking any pit, green-belt parcel, or Motghat Nalla outfall plots its **10-band Sentinel-2 BOA reflectance curve** (plus **60 m NASA EMIT V002 continuous spectrum** where archived) over **USGS Spectral Library v7** reference curves for healthy canopy, coal dust, clay silt, and jarosite/goethite.
4. **Tab 4 — One-Click Regulatory Export:** Downloads an **EPSG:4326 GeoJSON Violation Bundle** alongside a formatted **MPCB / DMF / Forest Department PDF Audit Brief** generated in pure Python via **`fpdf2`** (avoiding Windows GTK/WeasyPrint failures) using `st.download_button`.

#### Cross-Questioning and Trade-Off Audit: Dashboard & Local Tile Stack
- **Why Streamlit + Plain `folium.Map` (`SideBySideLayers`) + `fpdf2` over React/Mapbox GL or `ipyleaflet` + `WeasyPrint`:** Custom React/Deck.gl consumes 12-18 hours better spent validating spectral physics; `WeasyPrint` frequently fails on Windows 11 due to missing GTK/Pango DLLs; `ipyleaflet` `SplitControl` is unsupported in Streamlit.
- **Pros vs. Cons:** Pure Python stack integrates cleanly with `GeoPandas`/`Plotly` in ~8 hours and renders crisp swipe maps offline; trade-off is that `Folium` markers float over both panes of `SideBySideLayers` rather than clipping independently per side.
- **Primary Failure Mode and Guardrail:** Venue Wi-Fi outages break external basemap tiles (`OpenStreetMap`/`CartoDB`) and `localtileserver` pip builds fail on Windows GDAL; guardrail installs `localtileserver` via `conda-forge` and pre-caches static RGB PNG overlays + GeoJSONs on local disk by Hour 44 for 100% offline resilience.

---

## 6. Hour-by-Hour 48-Hour Timeline, Differentiating USPs, and Judge Q&A Defense

### 6.1 Granular 48-Hour Execution Schedule with Go/No-Go Checkpoints

| Window | Engineering Phase | Concrete Execution Tasks | Verifiable Deliverable & Go/No-Go Gate |
| :--- | :--- | :--- | :--- |
| **Hours 0-6**<br>[Imagery: Rochan; vectors: Adhishree] | **Environment, Vectors & Data Ingestion Lock** | Create isolated Conda env (`GDAL`, `rasterio`, `rioxarray`, `geopandas`, `pystac-client`, `planetary-computer`, `torch` CUDA, `terratorch`, `folium`, `streamlit`, `fpdf2`). Query Planetary Computer STAC for Nov-Dec 2026 & Nov-Dec 2024 clear Sentinel-2 L2A over Chandrapur; fetch TATR ESZ KML (`chanda.nic.in`), OSM + Maus v2 mine polygons, HydroRIVERS, GLO-30 DEM, and check EMIT V002 via `earthaccess`. Pre-download `Prithvi-EO-2.0-300M-TL-Sen1Floods11` (1.28 GB). | **Gate 1 (Hr 6):** Baseline-04.00-harmonized 10-band S2 COGs (2024 & 2026) + Chandrapur mine/TATR/river GeoPackage on disk; CUDA FP16 smoke test passes. *Fallback:* Switch S2/DEM to Element 84 Earth Search v1 if Planetary Computer throttles. |
| **Hours 6-14**<br>[Rochan] | **Module 1 (Dust & Green-Belt) End-to-End** | Implement `TileStreamEngine` (256x256, stride 192). Compute `NDVI`, `NDRE`, `S2REP`, `NDMI`, `SVHI`, `ECDI`, & VNIR albedo gate; anchor clean upwind TATR forest control polygon. Run optional pruned `Clay v1.5` encoder + ESA WorldCover 2021 v200 baseline for per-mine Green-Belt % and 500 m dust footprints. | **Gate 2 (Hr 14):** Module 1 GeoTIFFs & GeoJSON metrics generated for all 5 mines inside modeled hardware ceilings; visual QC confirms Black Cotton Soil fallow is NOT falsely flagged as coal dust. |
| **Hours 14-24**<br>[Module 2: Rochan; deltas and score: Adhishree] | **Module 2 (AMD & Water) + MVP Core Integration** | Run Tier A `Prithvi-EO-2.0-300M-TL-Sen1Floods11` zero-shot water/pit-pond segmentation (`BS=2`, FP16); flush GPU. Execute split-medium AMD physics (`FI_RB`, `NDTI`, CIE Forel-Ule alpha over water + `B11/B8A` along 30 m nalla banks). Compute upstream-vs.-downstream differentials along Erai River (Durgapur/Motghat, Bhatadi, Lalpeth) & Wardha River (Ghugus). Wire `ComplianceFusionEngine` (MVP 2-Mod CRS + Statutory Overrides). | **CRITICAL GO/NO-GO GATE 3 (Hr 24 — Live MVP Complete):** End-to-end 2-module pipeline executes cleanly on live Chandrapur imagery, outputting validated GeoJSONs and CRS scorecards for all 5 mines. *No-Go Fallback:* Switch to `MNDWI + AWEI_sh` water mask if TerraTorch hits Windows dependency friction. |
| **Hours 24-36**<br>[Adhishree] | **Streamlit GIS Dashboard, Spectral Plots & Export** | Build 4-tab Streamlit UI: plain `folium.Map` + `SideBySideLayers` swipe comparator, per-mine CRS scorecards with Monte Carlo CI plots, Plotly 10-band S2 + EMIT/USGS v7 spectral curve inspector, and one-click `fpdf2` MPCB/DMF PDF Audit Brief + GeoJSON download. Add static GLO-30 DEM `> 28 deg` OB slope & TATR ESZ preview layers. | **Gate 4 (Hr 36):** Full interactive Streamlit dashboard runs smoothly on localhost with zero map-rerun freezes, functional swipe slider, & downloadable multi-page PDF brief. |
| **Hours 36-44**<br>[Sanity check: Adhishree; tuning and profiling: Rochan] | **Validation, Tier B Spot-Tuning & Stress Testing** | Spot-check Durgapur (Motghat Nalla), Bhatadi (TATR ESZ & Erai crossing), Lalpeth (RF Comp. 485), Ghugus, and mothballed Padmapur control against high-res basemaps & Jan 2025 MPCB notice coordinates. Only if spot-checks show separability gaps, run < 2 min CPU `LightGBM` Tier B calibration. Empirically profile peak RAM (`psutil`) and peak VRAM (`nvidia-smi` / `torch.cuda.max_memory_allocated()`) and capture proof screenshots. | **Gate 5 (Hr 44):** Code freeze on `main`; empirical peak RAM < 12 GB & peak VRAM <= 3.5 GB verified on hardware; all demo rasters/GeoJSONs pre-cached locally for offline resilience. |
| **Hours 44-48**<br>[Rochan + Adhishree] | **Pitch Deck, Live Demo Rehearsal & Q&A Drill** | Record 90-second backup demo video of live swipe, spectral curve click, and PDF download. Rehearse 5-minute narrative: (1) Jan 2025 Durgapur pH 2-3 AMD hook -> (2) Live Chandrapur swipe & spectral proof -> (3) Verified hardware telemetry -> (4) Phase-2 HyP3 InSAR & SAM 2.1 roadmap. Drill adversarial judge Q&A. | **Gate 6 (Hr 48):** Final submission package (`SPDD_Solution.md`, `IMPLEMENTATION_PLAN.md`, GitHub repo, live Streamlit app, sample MPCB PDF brief, pitch slides) locked. |

### 6.2 Three Differentiating Technical USPs

1. **Hyper-Local Regulatory and Geochemical Grounding:** Every threshold, confounder guardrail, and stakeholder alert is anchored to Chandrapur's verified operational reality—connecting the **14 January 2025 MPCB Proposed Directions over pH 2-3 mine water in Motghat Nalla** and **Bhatadi's 0.95 km TATR ESZ proximity** with explicit physical defenses against **Black Cotton Regur soil**, **March–May teak leaf-off**, **CSTPS's 2,658 ha fly-ash bund**, and **monsoon Erai clay silt**.
2. **Hardware-Engineered GFM + Physics Pipeline on Consumer Silicon:** Demonstrates mathematically and architecturally how **300M+ parameter foundation models** (`Prithvi-EO-2.0-300M-TL-Sen1Floods11`, `Clay v1.5` encoder-only) combine with windowed COG streaming and sequential FP16 flushing to audit a 2,150 km2 coal basin within a modeled **<= 2.58 GB VRAM** and **7.98 GB RAM** envelope on a $0 Windows 11 RTX 3050 laptop.
3. **Statute-Mapped, Audit-Ready Triage with Calibrated Uncertainty:** Converts satellite analytics into an auditable **0-100 Compliance Risk Score** featuring **non-compensatory statutory overrides** (`G.S.R. 742(E)`, `G.S.R. 801(E)`, `S.O. 3249(E)`, `CMR 2017 Reg. 108`), Monte Carlo uncertainty bounds, and one-click **MPCB / DMF / Forest Department PDF and GeoJSON action packets**.

### 6.3 Anticipated Judge Q&A Rebuttals

1. **Q:** *"Why did you defer InSAR (Module 3) and PAN edge detection (Module 4) to Phase-2?"*
   **A:** Producing unvalidated toy interferograms or accusing mines of illegal encroachment over approximate OSM polygons undermines regulatory credibility. Local C-band TOPSAR DInSAR strains 16 GB Windows laptops under ESA SNAP and decorrelates heavily over active dumps, while legally binding WCL lease and Maharashtra Forest compartment shapefiles require portal authentication or RTI filings. Delivering **Modules 1 and 2 live end-to-end** resolves Chandrapur's verified air/green-belt and January 2025 Motghat Nalla AMD emergencies today, while **free ASF HyP3 cloud Burst InSAR** (8,000 credits/mo, Sentinel-1D supported) and **Gram-Schmidt + prompted SAM 2.1-tiny** drop straight into our shared fusion engine—backed by a live GLO-30 DEM `> 28 deg` slope and official TATR ESZ KML preview already wired into the UI.
2. **Q:** *"Sentinel-2 isn't true hyperspectral imagery—how can you claim HSI analytics for coal dust and AMD?"*
   **A:** True spaceborne hyperspectral missions (NASA EMIT at 60 m, ASI PRISMA and DLR EnMAP at 30 m) are opportunistic or tasking-constrained and cannot sustain 5-day regulatory compliance audits over Chandrapur. Our platform implements a peer-reviewed **Tiered HSI + Superspectral Proxy** strategy: we ingest **NASA EMIT L2A V002** (`EMITL2ARFL.002`, 380-2,500 nm) whenever dry-season granules intersect Chandrapur to calibrate secondary mineral spectra (jarosite 2,270 nm, goethite/schwertmannite ~952 nm) against USGS Spectral Library v7, and transfer those physical absorption gates onto **Sentinel-2B/2C's 10-20 m Red-Edge (`B5, B6, B7, B8A`) and SWIR (`B11, B12`) bands** for consistent 5-day monitoring.
3. **Q:** *"How do you stop monsoon river silt or dark Black Cotton Soil from flooding MPCB with false alarms?"*
   **A:** Every confounder has a dedicated physical gate. For **AMD vs. monsoon silt**, every downstream reach is differenced against an **upstream reference control** (canceling basin-wide silt) and gated by the **Fe3+ charge-transfer ratio (`B4/B2 > 2.8`) and CIE Forel–Ule hue angle ($\alpha < 65^\circ$)**, separating simulated ferric-ochre AMD (`B4/B2 ~4.25`) from clay silt (`B4/B2 ~1.88`). For **coal dust vs. Black Cotton Soil**, `ECDI` is gated strictly on bare surfaces by **low VNIR albedo (< 0.08 vs. Regur ~0.103)**, ESA WorldCover cropland exclusion, and **upwind TATR forest normalization**.
4. **Q:** *"How can a 300M+ parameter model like `Prithvi-EO-2.0` or `Clay v1.5` run on a 4 GB RTX 3050 without OOM errors?"*
   **A:** Full AMP fine-tuning of a 300M ViT demands ~8.29 GB VRAM (guaranteed OOM), and loading Clay v1.5's unpruned 632M checkpoint demands ~5.12 GB. We never run full fine-tuning on the laptop: we load **frozen FP16 encoder weights only** (~580-594 MB after pruning Clay's 304M teacher on CPU), stream `256x256` tiles at `batch_size=2-4` under PyTorch 2.x SDPA and `torch.inference_mode()`, and flush CUDA memory between sequential module runs—holding modeled peak VRAM strictly between **1.10 GB and 2.03 GB** (>= 1.47 GB margin below our 3.50 GB ceiling), verified empirically via `nvidia-smi` during Hour 36-44 stress testing.
5. **Q:** *"Can MPCB legally issue fines based solely on your satellite pH or TSS proxies?"*
   **A:** No—and stating that boundary explicitly strengthens regulatory trust. Optical remote sensing cannot substitute EPA 1986 statutory fortnightly laboratory assays for pH, TSS, or dissolved iron. Our system serves as a continuous **Regulatory Triage Engine** that narrows 2,150 km2 down to exact outfall coordinates, dust plumes, and green-belt deficits—compressing MPCB and Forest Department inspection dispatch from months to 24 hours while giving Chandrapur's DMF transparent, auditable evidence to allocate remediation funds.
6. **Q:** *"Copernicus GLO-30 is a static historical DEM—won't Module 3 misread newly raised overburden dumps?"*
   **A:** Yes, and we explicitly flag WorldDEM/GLO-30 elevation lag in our Module 3 Trade-Off Audit. In the open Phase-2 architecture, GLO-30 anchors legacy dump baselines and hydrological routing while **Sentinel-1C/1D SAR backscatter ($\Delta\sigma^0$) and HyP3 interferometric coherence drops ($\Delta\gamma$)** detect *active* slope disturbance regardless of DEM vintage; in agency deployment with WCL/DGMS, the modular `DEMProvider` interface swaps GLO-30 directly for WCL's periodic UAV/LiDAR surface models with zero pipeline rewrite.

---

# PART II: DETAILED IMPLEMENTATION PLAN AND ENGINEERING WORKFLOW (`IMPLEMENTATION_PLAN.md`)

## 7. Project Repository Blueprint — [Rochan + Adhishree + Bhavna]

Initialize this directory structure prior to Phase 1 so raw COG streams, model checkpoints, processed raster artifacts, and UI assets stay cleanly decoupled:

> **Revision 2:** ownership per file is defined in Section 0.4. Additions: `src/common/contracts.py`, `src/vectors/`, `config/thresholds.yaml`, `config/scoring.yaml`, `requirements.txt`, and `tests/rochan/`, `tests/adhishree/`.

```text
chandrapur-mine-compliance/

|-- config/
| |-- aoi_mines.yaml          # AOI bbox, 5 mine coordinates, statutory thresholds, CRS weights
| |-- env_guards.py           # Windows 11 GDAL_CACHEMAX & PyTorch CUDA allocator guards
|-- data/
| |-- vectors/                # OSM, Maus v2, Tang & Werner, TATR ESZ KML, HydroRIVERS, zones.gpkg
| |-- raw_stac/               # Harmonized 2024 & 2026 S2 L2A COGs, GLO-30 DEM, WorldCover, EMIT V002
| |-- models/                 # Downloaded Prithvi, optional pruned Clay v1.5 / SAM 2.1 weights
| |-- outputs/                # Module ZSTD COGs, compliance_audit.geojson, RGBA PNG overlays, PDFs
|-- src/
| |-- ingest/                 # STAC queries, Baseline-04.00 normalization, SCL cloud compositing
| |-- engine/                 # TileStreamEngine (256x256 windowed I/O + FP16 GPU sequential flush)
| |-- modules/
| | |-- m1_dust_greenbelt.py
| | |-- m2_amd_water.py
| | |-- m3_insar_slope_p2.py
| | |-- m4_edge_encroach_p2.py
| |-- fusion/                 # GeoPandas/Shapely spatial joins, 0-100 CRS scoring, Monte Carlo CI
| |-- reporting/              # fpdf2 MPCB / DMF / Forest Department PDF audit brief generator
|-- app/
| |-- streamlit_app.py        # 4-tab Folium SideBySide + Plotly spectral diagnostics + export UI
|-- scripts/
| |-- run_mvp_pipeline.py     # Master unattended sequential CLI pipeline runner
| |-- profile_hardware.py     # psutil RAM + torch/nvidia-smi VRAM telemetry logger
```

---

## 8. 48-Hour Live MVP Execution Workflow (Phases 1 to 7)

### Phase 1: Windows 11 Environment Setup, Hardware Guardrails & Model Staging (Hours 0-3) — [Rochan, done]

#### Step 1.1: Create an Isolated Conda Environment (Preventing Windows GDAL Build Failures) — [Rochan, done]
1. **Substep 1.1.1 — Install Conda-Forge Geospatial Binaries:** Install GDAL, Rasterio, Rioxarray, GeoPandas, Shapely, and `localtileserver` strictly from `conda-forge`:
   ```bash
   conda create -n mine_comp python=3.11 -y
   conda activate mine_comp
   conda install -c conda-forge gdal rasterio rioxarray geopandas shapely localtileserver -y
   ```
2. **Substep 1.1.2 — Install PyTorch CUDA, STAC, Pretrained EO, ML & Dashboard Libraries:**
   ```bash
   pip install torch torchvision --index-url [https://download.pytorch.org/whl/cu121](https://download.pytorch.org/whl/cu121)
   pip install pystac-client planetary-computer earthaccess terratorch
   pip install segmentation-models-pytorch lightgbm scikit-learn scipy psutil
   pip install streamlit "folium>=0.15.0" "leafmap>=0.30.0" "streamlit-folium>=0.17.0" plotly fpdf2
   ```
3. **Substep 1.1.3 — Run Hardware & Remote-COG Smoke Test:** Verify `torch.cuda.is_available() == True`, test `torch.amp.autocast("cuda", dtype=torch.float16)` on a dummy `(2, 6, 256, 256)` tensor, and confirm `rasterio` opens a remote HTTPS COG.

#### Step 1.2: Enforce Windows 11 Memory & CUDA Allocator Guardrails — [Rochan, done]
1. **Substep 1.2.1 — Create `config/env_guards.py`:** Import on Line 1 of every script *before* importing `torch`, `rasterio`, or `rioxarray`:
   ```python
   import os
   os.environ["GDAL_CACHEMAX"] = "512"
   os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "max_split_size_mb:128,garbage_collection_threshold:0.7"
   ```
2. **Substep 1.2.2 — Enforce Single-Process Loading on Windows:** Hardcode `num_workers=0` across all PyTorch DataLoaders to stop Windows multiprocessing from duplicating ~1.1 GB Python/GDAL interpreter footprints inside 16 GB RAM.

#### Step 1.3: Pre-Download & Stage Verified Tier A Checkpoints — [Rochan, done]
2. **Substep 1.3.2 — Stage Module 2 Backbone (`Prithvi-EO-2.0`):** Download `ibm-nasa-geospatial/Prithvi-EO-2.0-300M-TL-Sen1Floods11` (`Prithvi-EO-V2-300M-TL-Sen1Floods11.pt`, 1.28 GB, Apache-2.0) and its config files into `data/models/prithvi_flood/`.
3. **Substep 1.3.3 — Optional Secondary Encoder (`Clay v1.5` CPU Pruning):** If bandwidth permits, download `made-with-clay/Clay` `v1.5/clay-v1.5.ckpt` (5.16 GB, Apache-2.0). Load strictly on CPU (`map_location="cpu"`), extract and save *only* the 311.4M ViT-L/8 `encoder` state dict (~1.25 GB on disk; ~594 MB in FP16), and discard the 304M teacher and 15M decoder so the unpruned 632M model never enters GPU VRAM.

**Phase 1 Go/No-Go Gate:** CUDA FP16 smoke test and remote COG open succeed; `Prithvi-Sen1Floods11` checkpoint is cached locally.

---

### Phase 2: Vector Surrogate Assembly & Multi-Sensor STAC Ingestion (Hours 3-6) — [Step 2.1: Adhishree; Step 2.2: Rochan]

#### Step 2.1: Assemble Open-Data Vector Stack (`data/vectors/chandrapur_zones.gpkg`) — [Adhishree]
**Owner: Adhishree.** Project all layers to **WGS 84 / UTM Zone 44N (`EPSG:32644`)** and tag surrogate lease/RF layers explicitly as *"Open Surrogate — Swap with Official Cadastral KML for Statutory Enforcement"*:

1. **Substep 2.1.1 — Mine Lease & Pit Surrogates (5 Clusters):**
   - Query OpenStreetMap via Overpass (`landuse=quarry`) inside `bbox=[79.05, 19.57, 79.40, 20.10]` (captures Durgapur `way 62114555` at `20.0170 N, 79.3155 E`).
   - Clip **Maus et al. (2022) Global Mining Polygons v2** (`doi:10.1594/PANGAEA.942325`) and **Tang & Werner (2023)** (`doi:10.5281/zenodo.6806817`) to the Chandrapur bbox and compute their spatial union.
   - Refine attributes against published MoEFCC EC bounds for Durgapur (1,622.50 ha), Bhatadi (847.37 -> 1,350-1,424 ha), Hindustan Lalpeth (311.66 ha), Ghugus (1,020 ha), and Padmapur (733 ha, `status="mothballed_control"`).
2. **Substep 2.1.2 — Official TATR ESZ & Ecological Layers:**
   - Download the official **TATR ESZ & 1 km No Development Zone KML** directly from `https://chanda.nic.in/en/tadoba-andhari-tiger-reserve/` and reproject to `EPSG:32644`.
   - Cross-check against UNEP-WCMC **WDPA / Protected Planet** TATR Core (625.40 km2) and Buffer (1,101.77 km2 forest land).
3. **Substep 2.1.3 — Hydrological Corridors & Industrial Masking:**
   - Clip **HydroSHEDS HydroRIVERS v1** and India's **National Water Data Portal** (`river_network_shape.zip`) to extract Erai and Wardha mainstems.
   - Run D8 flow accumulation on Copernicus GLO-30 DEM (`pysheds`/`richdem`) to resolve **Motghat Nalla** and **Upasa Nalla**.
   - Mask **MAHAGENCO CSTPS Fly-Ash Bund** (2,658 ha) as a separate industrial receptor polygon.
4. **Substep 2.1.4 — Generate Statutory Analysis Zones & Control Polygons:**
   - **Zone A:** Core mine surrogate polygons.
   - **Zone B:** 500 m exterior buffer (`G.S.R. 742(E)`) + 2 km dust dispersal ring.
   - **Zone C:** 30 m buffered river/nalla corridors split into **Downstream Impact Reaches** (0-5 km below outfalls) and paired **Upstream Control Reaches** (1-3 km upstream).
   - **Upwind Forest Control:** Clean dense canopy polygon (> 5 km upwind inside TATR buffer).
   - **Inference ROI Mask:** Union all 5 mines buffered by 5 km (~35% of AOI -> ~217 tiles instead of 620).

#### Step 2.2: Query & Stream Harmonized Multi-Sensor Imagery via STAC — [Rochan]
1. **Substep 2.2.1 — Dual-Epoch Sentinel-2 L2A Search:**
   - Open `https://planetarycomputer.microsoft.com/api/stac/v1` with `modifier=planetary_computer.sign_inplace`. Fall back automatically to `https://earth-search.aws.element84.com/v1` for S2/GLO-30 if throttled (**never** pull S1 or Landsat from Earth Search due to AWS Requester-Pays).
   - Query `sentinel-2-l2a` (`eo:cloud_cover < 15`) across **Live Epoch (`2026-11-01/2026-12-14`)** and **Baseline Epoch (`2024-11-01/2024-12-15`)**.
2. **Substep 2.2.2 — Baseline-04.00 Harmonization & SCL Cloud Compositing:**
   - Stream lazily via `rioxarray.open_rasterio(href, chunks={"x": 512, "y": 512}, cache=False)`.
   - Subtract `1000` for `s2:processing_baseline >= 04.00` before `/10000` (`np.clip((dn.astype(np.float32) - 1000.0) / 10000.0, 0.0, 1.0)`).
   - Align 10 bands (`B02, B03, B04, B05, B06, B07, B08, B8A, B11, B12`) to locked 10 m `EPSG:32644` (bilinear for spectral bands; **nearest-neighbor** for `SCL`).
   - Mask `SCL` classes `{0, 1, 3, 8, 9, 10}` while **retaining `SCL == 2`** (Dark Area Pixels) to preserve exposed coal seams.
   - Verify >= 75% per-mine clear pixels, compute temporal medians, and export tiled ZSTD COGs via `da.rio.to_raster(..., windowed=True, tiled=True, compress="zstd", predictor=2)`.
3. **Substep 2.2.3 — Stream Static & Opportunistic Ancillary Layers — [Rochan]:**
   - **Copernicus GLO-30 DEM (`cop-dem-glo-30`):** Stream via Planetary Computer (signed) or Element 84 (fallback on 403), mosaic at 30 m `EPSG:32644`.
   - **ESA WorldCover 2021 v200 (`esa-worldcover`):** Stream via Planetary Computer or AWS `--no-sign-request`, extracting Tree Cover (`class 10`) and Cropland (`class 40`).
   - **NASA EMIT V002 (`EMITL2ARFL.002`):** Authenticate via `earthaccess.login()`, search `short_name="EMITL2ARFL", version="002"` (`2023-2026` dry-season). Subset Chandrapur bbox if cloud-free granules exist; otherwise log clean S2 fallback.

**Phase 2 Go/No-Go Gate:** `s2_2026_10b.tif`, `s2_2024_10b.tif`, `glo30_dem.tif`, `worldcover_2021.tif`, and `chandrapur_zones.gpkg` saved; BOA in `[0.0, 1.0]` with no `+0.10` offset bias; peak RAM < 8.0 GB.

---

### Phase 3: Memory-Safe Windowed Tiling & Sequential GPU Engine (Hours 6-8) — [Rochan]

#### Step 3.1: Build `src/engine/tile_stream.py` (`TileStreamEngine`) — [Rochan]
1. **Substep 3.1.1 — Overlapped Window Generator:** Iterate `256x256` tiles via `rasterio.windows.Window` with `overlap = 32` px (`stride = 192` px), skipping tiles outside the 5 km mine ROI mask (~217 active tiles).
2. **Substep 3.1.2 — FP16 Mini-Batch Inference & Core-Crop Stitching:** Stack padded chips (`batch_size = 2` to `8`), run under `torch.inference_mode()` + `torch.amp.autocast("cuda", dtype=torch.float16)`, discard the 32 px outer halo, and write only the `192x192` core window directly to an open ZSTD GeoTIFF writer.
3. **Substep 3.1.3 — Mandatory Sequential GPU Flush (`flush_gpu()`):** Wrap every neural stage in `try ... finally` executing `del model; gc.collect(); torch.cuda.empty_cache()`.

**Phase 3 Go/No-Go Gate:** Pass-through test completes in < 15 s with zero edge seams and < 6.5 GB total RAM.

---

### Phase 4: Module 1 — Fugitive Coal Dust & Vegetation Green-Belt Stress (Hours 8-14) — [Rochan]

#### Step 4.1: Deterministic Spectral Physics Pipeline (`src/modules/m1_dust_greenbelt.py`) — [Rochan]
1. **Substep 4.1.1 — Compute 6 Biophysical Indices + VNIR Albedo:** Stream `s2_2026_10b.tif` (and `s2_2024_10b.tif`) computing `NDVI`, `NDRE`, `S2REP`, `NDMI`, `SVHI`, `ECDI`, and $\bar{\rho}_{\text{VNIR}}$.
2. **Substep 4.1.2 — Apply Dual Physical Dust Gate:**
   - *Bare Coal / Heavy Dust Gate:* Mask `NDVI < 0.25`, WorldCover `class != 40`, inside 2 km mine buffer, and $\bar{\rho}_{\text{VNIR}} < 0.08$ (rejecting dry Black Cotton Soil and Kamthi OB). Calibrate local `ECDI_coal` / `ECDI_soil` percentiles and compute `FCD`.
   - *Foliar Dust Canopy Gate:* Mask `NDVI >= 0.30`, compute clean $\mu_{\text{NDRE, control}}$ in the upwind TATR forest control polygon, and calculate $\Delta\text{NDRE}_{\text{norm}}$ plus NIR darkening.
3. **Substep 4.1.3 — Opportunistic EMIT V002 Enrichment:** Extract 380-2,500 nm curves over stockpiles, dust-coated green belts, and clean forest if archived.

#### Step 4.2: Tier A Pretrained Semantic Context — [Rochan]
2. **Substep 4.2.2 — Optional Pruned `Clay v1.5` Encoder (~2.03 GB Modeled VRAM):** Stream all 10 normalized S2 bands (`BS=2`, FP16 SDPA) + wavelengths/GSD/cyclical space-time metadata for 1024-dim patch embeddings; compute cosine similarity vs. 5-10 Chandrapur reference chips; call `flush_gpu()`.
3. **Substep 4.2.3 — Statutory 33% Green-Belt Audit:** Intersect verified healthy canopy (`NDVI >= 0.45`, `NDRE >= 0.30`, cross-checked against WorldCover `class 10`) with Zone A polygons to compute `GreenBelt_%`.

#### Step 4.3: Conditional Tier B Adaptation (ONLY if Visual QC < 80% Separability) — [Rochan]
- Train a **CPU `LightGBM` classifier in < 90 seconds** (0 GB VRAM) on frozen `Clay` features (or `BIFOLD-BigEarthNetv2-0/resnet50-s2-v0.2.0` features, ~0.95 GB VRAM) + 6 spectral indices over ~300 weakly labeled patches; only if edges blur, fine-tune a small U-Net head (~1.42 GB VRAM, `BS=4`, 8-12 min).

**Phase 4 Go/No-Go Gate:** Visual QC of `m1_dust_fcd.tif` and `m1_greenbelt_stress.tif` confirms harvested Black Cotton Soil cropland is NOT flagged as coal dust; peak VRAM <= 2.1 GB.

---

### Phase 5: Module 2 — Acid Mine Drainage (AMD) & Water Chemical/Color Shift (Hours 14-22) — [Steps 5.1-5.2: Rochan; Step 5.3: Adhishree]

#### Step 5.1: Tier A Zero-Shot Water & Pit-Sump Segmentation (`src/modules/m2_amd_water.py`) — [Rochan]
1. **Substep 5.1.1 — Execute `Prithvi-EO-2.0-300M-TL-Sen1Floods11`:** Build with `backbone_pretrained=False`, load the 1.28 GB `.pt` checkpoint (`BS=2`, `256x256`, FP16), input `[B02, B03, B04, B8A, B11, B12]` as 0-1 reflectance standardized with the checkpoint statistics in Section 3.2, write `m2_water.tif`, then `del model; flush_gpu()`.
2. **Substep 5.1.2 — Shadow-Robust Consensus Mask:** Require `(Prithvi_prob > 0.50) OR (MNDWI > 0.15 AND AWEI_sh > 0.0)`, excluding pit shadows and the CSTPS fly-ash bund polygon.

#### Step 5.2: Split-Medium AMD Spectroscopy & CIE Forel-Ule Colorimetry — [Rochan]
1. **Substep 5.2.1 — Open Water & Pit-Sump Regime (`MNDWI > 0.15`):** Apply dark-pixel glint subtraction, compute CIE 1931 $(X, Y, Z)$, chromaticity $(x, y)$, polynomial-corrected Forel–Ule hue angle $\alpha_{\text{corr}}$ (`doi:10.5281/zenodo.4439646`), `NDTI`, and `FI_RB = B4/B2`. Flag high-risk plumes where `FI_RB > 2.8`, `NDTI > 0.18`, and $\alpha_{\text{corr}} < 65^\circ$.
2. **Substep 5.2.2 — Desiccated Nalla-Bank Precipitate Regime (`-0.35 < MNDWI <= 0.15`, `NDVI < 0.25`):** Inside the 30 m DEM-routed corridor (Motghat Nalla), compute `B11/B8A > 1.4`, `B11/B4`, and 10 m `FI_RB` to delineate desiccated jarosite/goethite/schwertmannite crusts.
3. **Substep 5.2.3 — USGS Spectral Library v7 Calibration:** Convolve jarosite, goethite, schwertmannite, ferrihydrite, hematite, clay silt, and coal curves (`doi:10.5066/F7RR1WDJ`) to Sentinel-2 bands (plus full 380-2,500 nm EMIT matching if archived).

#### Step 5.3: Upstream-vs.-Downstream Hydrological Differential Engine — [Adhishree (5.3.3 Tier B unmixing: Rochan)]
1. **Substep 5.3.1 — Paired Reach Statistics:** Extract 90th-percentile `FI_RB`, 10th-percentile $\alpha_{\text{corr}}$, and 90th-percentile `NDTI` across each mine's Downstream Impact Reach vs. paired 1-3 km Upstream Control Reach.
2. **Substep 5.3.2 — Basin-Normalized Deltas:** Compute $\Delta\text{FI}_{R/B}$ and $\Delta\alpha$; trigger warnings strictly at $\Delta\text{FI}_{R/B} > +1.0$ and $\Delta\alpha < -20^\circ$ (Critical MPCB Alert at $\Delta\text{FI}_{R/B} > +1.5$, $\alpha < 65^\circ$, $\Delta\text{NDTI} > +0.15$).
3. **Substep 5.3.3 — Optional Tier B Unmixing (< 5 min):** Only if algal blooms/coal fines blur pit-sump separation, fit CPU `LightGBM` or 2-layer MLP on 2,000 synthetic USGS v7 mixtures + ~20 local reference pixels (< 60 s).

**Phase 5 Go/No-Go Gate:** Upstream Erai water registers clear baseline hue and low `FI_RB`; CSTPS ash bund cleanly excluded; Motghat Nalla / pit-sump ferric anomalies render cleanly.

---

### Phase 6: Spatial Fusion, Compliance Scoring & Static Previews (Hours 22-24 — Critical MVP Lock) — [Adhishree]

#### Step 6.1: Vectorization & Nested Spatial Joins (`src/fusion/compliance_engine.py`) — [Adhishree]
1. **Substep 6.1.1 — Polygonize Hotspots:** Run `rasterio.features.shapes()` on M1/M2 masks, drop speckle < 400 m2 (< 4 pixels), save `EPSG:32644` GeoDataFrames.
2. **Substep 6.1.2 — Multi-Zone Aggregation:** Intersect hotspots with Zones A-D to compile per-mine KPIs (`green_belt_pct`, `dust_500m_ha`, `fcd_500m_p90`, `delta_ndre_norm`, `delta_fi_rb`, `delta_alpha_deg`, `bank_ochre_frac`, `min_dist_to_tatr_esz_km`).

#### Step 6.2: Auditable 0-100 CRS & Monte Carlo Calibration — [Adhishree]
1. **Substep 6.2.1 — Sub-Scores & Weight Renormalization:** Compute $S_1, S_2 \in [0, 100]$, automatically renormalize full weights `(0.30, 0.30, 0.20, 0.20)` to MVP active weights `(0.50, 0.50)`, and stamp `"MVP Mode (M1+M2 Active; M3/M4 Phase-2 Pending)"`.
2. **Substep 6.2.2 — Statutory Overrides:** Apply +15 pt override (capped at +20) for confirmed Critical AMD Plume triggers, outputting final CRS.
3. **Substep 6.2.3 — Vectorized Monte Carlo CI (`N = 2,000`):** Run Dirichlet weight jitter (`concentration = 50`) + Gaussian noise ($\sigma = 6$) in < 0.1 s to attach 90% CIs and `Confidence_Tier` (`High / Medium / Low`).

#### Step 6.3: Static Phase-2 Previews & Offline Artifacts — [Adhishree]
1. **Substep 6.3.1 — Static GLO-30 DEM OB Slope Preview:** Derive slope $\beta$ inside Zone A, flagging `> 28 deg` (MPCB CTO) and `> 33.7 deg` (CMR 2017) as a read-only preview of Phase-2 M3 readiness.
2. **Substep 6.3.2 — Export GeoJSON & Pre-Rendered Overlays:** Write `EPSG:4326` `data/outputs/compliance_audit.geojson` plus transparent RGBA PNG overlays (`rgb_2024.png`, `rgb_2026.png`, `m1_dust.png`, `m1_ndre.png`, `m2_amd.png`) and exact bounds JSON for offline UI resilience.

**CRITICAL GO/NO-GO GATE (Hour 24 — Live MVP Complete):** `python scripts/run_mvp_pipeline.py` runs unattended on live Chandrapur imagery, generating `compliance_audit.geojson` and all 5 mine scorecards with zero crashes.

---

### Phase 7: Interactive GIS Dashboard, Validation & Hackathon Packaging (Hours 24-48) — [Adhishree: dashboard; Rochan: PDF report, offline test; Bhavna: documentation]

#### Step 7.1: Build the 4-Tab Streamlit Command Center (`app/streamlit_app.py`, Hours 24-34) — [Adhishree: page, map and scorecard; Rochan: PDF]
1. **Substep 7.1.1 — Tab 1 (Basin Map & Before/After Swipe) — [Adhishree]:** Build plain `folium.Map` + `folium.plugins.SideBySideLayers` (`control=False` on split layers), serving GeoTIFFs via `localtileserver.get_folium_tile_layer()` with try/except fallback to pre-rendered RGBA `ImageOverlay` (`pixelated=True`). Overlay mine boundaries, official `chanda.nic.in` TATR ESZ KML, static `> 28 deg` slope preview, and outfall markers; render via `st_folium(..., key="chandrapur_map", returned_objects=["last_object_clicked"])` persisted in `st.session_state`.
2. **Substep 7.1.2 — Scorecard section (below the map in the combined map + scorecard tab, Revision 3) — [Adhishree]:** Link it to the map by `mine_id`. Display KPI cards, Plotly horizontal CRS chart with Watch (50) and Critical (80) tiers + 90% CI error bars, and mandatory Satellite Triage Disclaimer.
3. **Substep 7.1.3 — Tab 3 (Spectral Diagnostics — Plotly) — [Adhishree, optional]:** Bind map clicks and preset hotspot buttons (*Durgapur Motghat Nalla*, *Bhatadi Green Belt*, *Clean TATR Reference*, *CSTPS Ash Bund*) to plot 10-band S2 BOA reflectance (+ EMIT V002 if archived) over convolved USGS v7 curves.
4. **Substep 7.1.4 — Tab 4 (One-Click Audit Export) — [PDF: Rochan; download buttons: Adhishree]:** Implement `src/reporting/pdf_brief.py` using pure-Python `fpdf2` generating a multi-page MPCB / DMF / Forest Dept PDF Audit Brief (rankings, KPI tables, spectral PNGs, statutory clauses, WGS84 coordinates) paired with GeoJSON download via `st.download_button`.

#### Step 7.2: Cross-Site Validation, Telemetry Profiling & Demo Hardening (Hours 34-44) — [7.2.1: Adhishree; 7.2.2: Rochan; 7.2.3: Rochan]
1. **Substep 7.2.1 — Cross-Site Sanity Check:** Confirm mothballed Padmapur ranks lowest as negative control; active Durgapur, Bhatadi, Lalpeth, and Ghugus reflect documented hydrological, TATR ESZ, and habitation pressures.
2. **Substep 7.2.2 — Hardware Telemetry Audit (`scripts/profile_hardware.py`):** Log `psutil.virtual_memory().used` every 2 s and `torch.cuda.max_memory_allocated()` / `max_memory_reserved()` per module; verify empirical peak RAM < 12.0 GB and VRAM <= 3.50 GB; save screenshots for pitch slides.
3. **Substep 7.2.3 — Offline Resilience & Freeze (Hour 44):** Disable Wi-Fi and verify the entire Streamlit dashboard runs cleanly from local caches. Tag `v1.0-hackathon-freeze`.

#### Step 7.3: Pitch Rehearsal & Contingency Lock (Hours 44-48) — [Rochan + Adhishree + Bhavna; video: Bhavna]
1. **Substep 7.3.1 — Record 90-Second Contingency Video:** Screen-capture live swipe, Motghat Nalla spectral curve click, hardware telemetry, and one-click PDF generation.
2. **Substep 7.3.2 — Rehearse 5-Minute Pitch & Judge Q&A:** Practice the narrative arc from the Jan 14, 2025 MPCB pH 2-3 Durgapur notice through live proof, 4 GB VRAM telemetry, and Phase-2 HyP3/SAM 2.1 roadmap.

---

## 9. Phase-2 Drop-In Plug-In Workflows (Phases 8 to 9)

Both Phase-2 modules plug directly into `TileStreamEngine`, `chandrapur_zones.gpkg`, and `ComplianceFusionEngine` (shifting weights automatically from MVP `(0.50, 0.50)` to full `(0.30, 0.30, 0.20, 0.20)`).

### Phase 8: Module 3 Plug-In — OB Dump Stability & Slope Failure Risk (`src/modules/m3_insar_slope_p2.py`) — [Rochan]

1. **Step 8.1 — DEM Geotechnical Geometry & TWI:**
   - *8.1.1:* Derive slope $\beta$ from `glo30_dem.tif` (or agency UAV/LiDAR DEM via `DEMProvider`) flagging Zone A external dumps at Warning (> 28 deg, MPCB CTO) and Critical (> 33.7 deg [1V:1.5H] or > 37.5 deg / > 30 m unbenched per CMR 2017 Reg. 108(4)).
   - *8.1.2:* Compute slope-restricted `TWI` (0.001 deg floor, flat floodplains masked out) isolating saturated dump toes (`TWI > 10.5`).
2. **Step 8.2 — Sentinel-1C/1D Backscatter & Stabilization:**
   - *8.2.1:* Stream dry (May) and monsoon (Aug-Sep) `sentinel-1-rtc` IW `VV+VH` from Planetary Computer.
   - *8.2.2:* Convert dB to linear power, compute `RVI_S1` (`< 0.35` flags bare unstabilized spoil), and subtract scene-median $\Delta\sigma^0_{VV}$ over flat non-mining soil to cancel uniform rainfall dielectric shifts.
   - *8.2.3:* Compute bi-temporal `[VH, VV]` change maps.
3. **Step 8.3 — Zero-Cost Cloud InSAR via NASA ASF HyP3 Burst InSAR:**
   - *8.3.1:* Search matching relative-orbit VV bursts (`SENTINEL-1_BURSTS`) from Sentinel-1C/1D via `asf_search` (accounting for the 1-day orbital shift post-Sentinel-1A) and submit `INSAR_ISCE_BURST` / `INSAR_ISCE_MULTI_BURST` jobs via `hyp3_sdk` at `5x1` looks (20 m pixel spacing; 1 credit/single burst out of 8,000 free monthly credits).
   - *8.3.2:* Download geocoded GeoTIFF bundles (`_corr.tif`, `_unw_phase.tif`, `_water_mask.tif`) within ASF's 14-day retention window (< 1.5 GB RAM). Convert phase to $d_{\text{LOS}}$ strictly where $\gamma \ge 0.35$, and compute bare-slope monsoon coherence drop $\Delta\gamma$ (+10 pt override when $\beta > 28^\circ$, $\Delta\gamma > 0.35$, `TWI > 10.5`, gating out vegetated reclamation and active dumper benches).
   - *8.3.3 (Optional Tier B, < 20 min):* Load `ibm-nasa-geospatial/Landslide4sense` Parquet shards (14 bands) and fine-tune `smp.Unet("resnet34", in_channels=14)` (~1.87 GB VRAM, `BS=8`) or `Prithvi-EO-2.0-100M-TL` LoRA (`r=8`, ~1.41 GB VRAM, `BS=4`) with Weighted BCE (`pos_weight=25`) + Lovasz-Hinge loss.

### Phase 9: Module 4 Plug-In — PAN-Sharpened Diversion Edge & Encroachment (`src/modules/m4_edge_encroach_p2.py`) — [Adhishree]

1. **Step 9.1 — Gram-Schmidt Sharpening & Persistent Excavation Proposals:**
   - *9.1.1:* Build synthetic 10 m pan guide $P_{10}$ from Sentinel-2 (`B2, B3, B4, B8`), histogram-match to simulated 20 m $P_{\text{sim}}$, and sharpen 20 m SWIR/Red-Edge bands via Gram-Schmidt covariance gains (or to 5 m where archive ASI PRISMA PAN exists; reserve Brovey strictly for RGB visuals).
   - *9.1.2:* Pair directional Sobel edges on 10 m `B8/B4` with multi-azimuth GLO-30 hillshades (`045, 135, 315 deg`). Flag candidate excavations where same-season $\Delta\text{BSI} > +0.20$ and $\Delta\text{NDVI} < -0.25$ persist across >= 2 consecutive dry-season months.
2. **Step 9.2 — Tier A Semantic Change Filtering & Prompted `SAM 2.1-hiera-tiny` Vectorization:**
   - *9.2.1:* Compute bi-temporal change maps inside a 500 m exterior mine collar; call `flush_gpu()`.
   - *9.2.2:* Convert change clusters contiguous (<= 50 m) to existing pits/haul roads into box/point prompts for `facebook/sam2.1-hiera-tiny` (39M params, Apache-2.0, `BS=1`, `1024x1024` internal grid, ~1.85 GB FP16 VRAM); call `flush_gpu()`.
   - *9.2.3:* Vectorize masks and intersect against official TATR ESZ KML (strict 10 m tolerance) and open surrogate lease/RF polygons (20 m Positional Uncertainty Deadband tagged *"Unverified Perimeter Expansion — DGPS Lease Check Required"*); trigger +15 pt override if persistent breach > 0.5 ha inside TATR ESZ / RF buffer.
   - *9.2.4 (Optional Tier B, < 10 min):* Train Siamese `smp.FPN(encoder_name="mit_b0", encoder_weights="imagenet")` (~3.7M params, ~1.17 GB VRAM, `BS=8`) on OSCD 13-band Sentinel-2 pairs + Maus v2 / 2026 Chandrapur pairs using Dice + Focal loss.

---

## 10. Master Execution Control Matrix

| Phase | Scope | Key Inputs | Verified Artifacts Produced | Modeled Resource Ceiling | Go / No-Go Gate |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Env & Staging**<br>[Rochan, done] | MVP (Hr 0-3) | Conda-forge, HF/GitHub weights | `mine_comp` env, `env_guards.py`, cached weights | < 2.0 GB RAM, 0 GB VRAM | CUDA FP16 + remote COG smoke test passes |
| **2. Vectors & STAC**<br>[Vectors: Adhishree; STAC, WorldCover, DEM: Rochan] | MVP (Hr 3-6) | PC/E84 STAC, OSM, Maus v2, `chanda.nic.in`, HydroRIVERS, EMIT V002 | `chandrapur_zones.gpkg`, harmonized `s2_2026/2024_10b.tif`, `glo30_dem.tif` | < 8.0 GB RAM, 0 GB VRAM | BOA in `[0,1]`, >= 75% per-mine clear pixels |
| **3. Stream Engine**<br>[Rochan] | MVP (Hr 6-8) | `s2_2026_10b.tif`, 5 km ROI mask | `TileStreamEngine` (~217 active 256x256 tiles) | < 6.5 GB RAM, < 1.0 GB VRAM | Zero seam artifacts on core-cropped output |
| **4. Module 1 (Dust/GB)**<br>[Rochan] | MVP (Hr 8-14) | S2 10b COGs, WorldCover, optional `Clay v1.5` | `m1_dust_fcd.tif`, `m1_greenbelt_stress.tif`, GB% metrics | < 8.0 GB RAM, <= 2.03 GB VRAM | Regur cropland NOT flagged as coal dust |
| **5. Module 2 (AMD)**<br>[Rochan; deltas: Adhishree] | MVP (Hr 14-22) | S2 6b/10b COGs, `Prithvi-Sen1Floods11`, USGS v7, EMIT | `m2_water_prob.tif`, `m2_amd_fi_hue.tif`, up/down deltas | < 8.0 GB RAM, <= 2.01 GB VRAM | Upstream Erai clear; CSTPS ash bund masked |
| **6. Fusion & Scoring**<br>[Adhishree] | MVP (Hr 22-24) | M1 & M2 rasters, Zones A-D, GLO-30 preview | `compliance_audit.geojson`, CRS + 90% CI, cached PNGs | < 7.0 GB RAM, 0 GB VRAM | **Hr 24 Lock:** End-to-end CLI runs cleanly |
| **7. UI, QC & Pitch**<br>[Adhishree: dashboard, sanity check; Rochan: PDF] | MVP (Hr 24-48) | GeoJSON, ZSTD COGs, PNGs, USGS curves | 4-tab Streamlit UI, `fpdf2` Audit PDF, telemetry proof | < 8.0 GB RAM, <= 2.1 GB VRAM | Offline Wi-Fi-off test passes; < 12 GB / <= 3.5 GB verified |
| **8. Module 3 (InSAR)**<br>[Rochan] | Phase-2 | ASF HyP3 Burst InSAR (S1C/1D), S1 RTC, GLO-30 DEM | `m3_slope_twi.tif`, `m3_insar_disp_coh.tif`, S3 score | < 8.0 GB RAM, <= 1.87 GB VRAM | Coherence >= 0.35 gated; rainfall median removed |
| **9. Module 4 (Edge)**<br>[Adhishree] | Phase-2 | Gram-Schmidt 10 m S2, `SAM 2.1-tiny` | `m4_encroachment_breaches.geojson`, S4 score | < 8.0 GB RAM, <= 1.85 GB VRAM | 20 m surrogate deadband & 2-month persistence enforced |