# Progress Log

Chandrapur Mine Environmental Compliance and Ground Stability.

**How to use:** add an entry after each step, only in your own section (or in Shared for joint work). Newest entry goes at the bottom of its section. Plan changes go in `DEVIATIONS.md`. Early setup history is in `Logs.txt`.

## Status Board

| Stage (SPDD 0.6) | Rochan | Adhishree |
| :--- | :--- | :--- |
| 0. Setup | In progress (S0.5 done, S0.6 pending) | Done (contract reviewed, env ready) |
| 1. Foundations | In progress (F1, F2 done) | Done (H1 mock outputs & H4 vectors/TATR KML done) |
| 2. Go/No-Go | Not started | Done (reach pixel & vector checks passed) |
| 3. Core | Not started | Done (zonal_stats, compliance, Monte Carlo) |
| 4. Integration | Not started | Done (M1+M2 scoring & offline dashboard) |

Update only your own column.

---

## Shared

### Before 15 December 2026 (from `Logs.txt`)
- Conda env `mine_comp` (Python 3.11), geospatial stack, PyTorch 2.5.1+cu121 and libraries installed; PROJ path fixed.
- Smoke test passed: CUDA FP16 and remote Sentinel-2 read.
- `config/env_guards.py` and `config/aoi_mines.yaml` created.
- Pillow DLL load order fixed; Prithvi-Sen1Floods11 staged.
- HydroRIVERS clipped; `chandrapur_zones.gpkg` built with placeholder geometry (all Overpass servers failed).

### 15 December 2026 — Review of SPDD and code (read-only)
- Verified: Sentinel-2 availability (29 live, 20 baseline scenes); Prithvi loads and uses 2.02 GB.
- Found: river reaches hold almost no water; mine polygons are placeholders that overlap; several formula errors; `flush_gpu` frees nothing.
- Full list: SPDD Section 0.2.

### 15 December 2026 — SPDD Revision 2
- Added Part 0: status, known problems, team division, file ownership, interface contract, build order.
- Corrected formulas and model settings in Part I and Part II.
- Saved the previous version as `SPDD_v1_original_backup.md`.
- Created `PROGRESS_LOG.md` and `DEVIATIONS.md`.
- No code changed.

**Next:** fix the current issues (SPDD 0.2), starting with Stage 0.

### 15 December 2026 — Adhishree setup guide
- Added `ADHISHREE_SETUP.md`: tasks that can start now, environment setup after the repository exists, daily git workflow.
- **Next:** Stage 0 (repository and shared files), then share the link with Adhishree.

### 15 December 2026 — Working rules and member labels
- Added working rules (SPDD 0.7) and Stage 0 steps (SPDD 0.8).
- Labelled every phase, step and module in the SPDD with its member.
- **Next:** S0.1, waiting for approval.

### 15 December 2026 — S0.1 Make the folder safe to commit [Rochan]
- Added root `.gitignore`; updated `chandrapur-mine-compliance/.gitignore` (models, rasters and outputs excluded; river and vector files now included).
- Removed the personal contact address from the User-Agent in `build_vectors.py`.
- Dry run: 29 files, about 800 KB, no model files, no email address.
- Repository: https://github.com/Macbeth1501/Mine_Environmental_Compliance_and_Ground_Stability (empty and public at the time of checking).
- Added the repository URL to `ADHISHREE_SETUP.md`.
- No deviations in this step.
- **Pending:** `git init` and first commit (run manually). **Next:** S0.2 `requirements.txt`.

### 15 December 2026 — Commit authorship rule
- Added rule 5 to SPDD 0.7: one author per commit, no co-author or attribution lines.
- No deviations. `git init` and first commit still pending.

### 15 December 2026 — First push [S0.1 done, Rochan]
- Commit `3da5823` pushed to `main`: 29 files, single author, no model files.
- No deviations.
- **Next:** S0.2 `requirements.txt`.

### 15 December 2026 — S0.2 Requirement files [Rochan]
- Added `requirements.txt` and `requirements-ml.txt` with versions from the `mine_comp` environment; conda packages listed as an install command.
- Dry run: every pip requirement already satisfied; `pip check` reports no broken requirements. A fresh install on a second machine is not yet tested.
- Updated `ADHISHREE_SETUP.md` section B2. Deviation: DEV-S-05.
- **Pending:** commit and push (manual). **Next:** S0.3 `contracts.py`.

### 15 December 2026 — S0.3 Interface contract [Rochan; Adhishree to review]
- Added `src/common/__init__.py` and `src/common/contracts.py` (grid, raster specs, vector layers, mine IDs, `raster_path`, `raster_profile`, `check_raster`).
- Verified: grid bounds and size match the AOI; layers, columns, mine IDs and reach types match the current GeoPackage and config.
- `check_raster` accepts correct test files and rejects wrong dtype, shifted grid and wrong nodata. It does not check pixel values.
- No deviations.
- **Pending:** Adhishree review. S0.2 and S0.3 committed and pushed (`6b22119`).

### 15 December 2026 — S0.4 Config split [Rochan; Adhishree to review]
- `aoi_mines.yaml` now holds only the area and mines; added `thresholds.yaml` (Rochan) and `scoring.yaml` (Adhishree).
- Marked simulation-derived limits as provisional; added `delta_ndti_crit: 0.15` and `critical_hue_max_deg: 65.0`.
- Verified: no previous value lost or changed. Deviation DEV-S-02 done.

### 15 December 2026 — S0.5 Move vector script [Rochan]
- `src/ingest/build_vectors.py` moved to `src/vectors/build_vectors.py` (run as `python -m src.vectors.build_vectors`).
- Verified in a scratch folder with Overpass stubbed: all layers identical to the current GeoPackage. Deviation DEV-S-03 done.
- **Pending:** commit and push (manual). **Next:** S0.6 invite Adhishree.

### 15 December 2026 — Names instead of member numbers
- Rochan and Adhishree replace the member labels in all documents and code comments; the setup guide is now `ADHISHREE_SETUP.md`; branch prefixes are `rochan/` and `adhishree/`; deviation IDs are `DEV-R-nn` and `DEV-A-nn`.
- S0.4 and S0.5 committed (`5e8a4cc`).

### 15 December 2026 — Progress pictures and mine location check [Rochan]
- `docs/progress/01-03`: study area on a real Sentinel-2 image, each mine with current layers and water-model mask, model check on its sample image.
- `docs/progress/04_outline_verification.png` and `docs/outline_verification.md`: placeholders compared with OpenStreetMap mine polygons, Global Energy Monitor points and place names.
- Result: Durgapur, Bhatadi (pit) and Ghugus located with high confidence, 2.2-2.5 km from the placeholders; Padmapur and Lalpeth candidates only (low to medium). Two official documents could not be read.
- Found working OpenStreetMap servers (the ones in `build_vectors.py` fail).
- Pull request #1 merged (F1, F2).
- Deviations: DEV-S-06, DEV-A-05 to DEV-A-07 (for Adhishree to act on).
- **Pending:** commit and push (manual); tell Adhishree. **Next:** I1 Sentinel-2 composites.

### 15 December 2026 — Adhishree's three suggestions evaluated [Rochan]
- Checked hybrid AI + spectral, bank-ochre and combined map/scorecard against code and imagery; decisions recorded in SPDD Section 0.9 (also edited: Sections 3.2, 5.4, Step 7.1).
- Bank-ochre test on 28 Nov 2026 imagery at five sites: rule is not specific (picture `docs/progress/05_bank_ochre_test.png`). `m2_bank_ochre.tif` is not built yet.
- Deviations: DEV-S-07 to DEV-S-09. No code changed; contract unchanged.
- **Pending:** commit (manual); tell Adhishree. Outline fix (DEV-A-05 to A-07) is paused.

---

### 15 December 2026 — Branch structure [Rochan]
- Rochan set the structure: `main` (stable, only Rochan merges), `dev` (integration), personal branches `<name>/<task>` from `dev`. Written in SPDD 0.11 (rules and the verification gate), 0.4, `PLAN.md` and both setup guides.
- **Rochan to do once:** create `dev` from `main` and push it; protect `main` and `dev` in GitHub settings (may need a paid plan for private repositories). Merge the `rochan/add-bhavna` pull request into `main` first so `dev` starts with these documents.
- Deviation: DEV-S-11.

### 15 December 2026 — Task list rebalanced [Rochan]
- Tasks redistributed across the three people (SPDD 0.3, 0.4, 0.5, 0.6, 0.9, 0.10 and the labels in 4.3, 5.4, Phases 2, 6, 7 updated; `PLAN.md`, `BHAVNA_SETUP.md`, `ADHISHREE_SETUP.md` rewritten).
- Rochan: WorldCover, DEM, slope and hardware profiling. Adhishree: Monte Carlo, dashboard page and map, overlays. Bhavna: scorecard, PDF and GeoJSON export, MPCB notice check, offline test, slides, video, README.
- Handoffs renumbered H1-H5 (SPDD 0.10). `contracts.py` comments updated (no change to names or columns).
- Deviation: DEV-S-12.
- **Pending:** commit (manual); ask Adhishree and Bhavna to pull `dev` after the merge.

### 15 December 2026 — Third team member (Bhavna) and new plan [Rochan]
- Bhavna joined. Work was taken from both Rochan and Adhishree: Bhavna owns WorldCover/DEM/slope, the dashboard, PDF and GeoJSON export, Monte Carlo, hardware profiling, the offline test, source verification (MPCB notice) and the pitch materials.
- SPDD: Sections 0.3 to 0.8 rewritten, new 0.10 (handoffs H1-H6), owner labels updated in 4.3, 5.4, Phases 2, 6 and 7 and the master matrix.
- `src/common/contracts.py`: added `slope_deg` and the proposed results file (`RESULT_COLUMNS`, `check_results`). **Adhishree must confirm or change the columns** (shared file, DEV-S-10).
- New `BHAVNA_SETUP.md`; `ADHISHREE_SETUP.md` updated; `PLAN.md` rewritten as a three-person schedule to 16 Dec night.
- Verified: contracts import and `check_results` run. Nothing else was run.
- **Pending:** commit (manual); tell Adhishree and add Bhavna on GitHub.

### 16 December 2026 — Task split updated [Rochan]
- Rochan: adds the PDF report and the offline test. Adhishree: adds the scorecard and the GeoJSON / PDF download buttons. Bhavna: research and documentation.
- Updated SPDD Part 0 and owner labels, `PLAN.md`, both guides and the ownership comments in `contracts.py` (no change to names, columns or paths).
- Deviation: DEV-S-13.
- **Pending:** commit and pull request into `dev` (manual); ask Adhishree and Bhavna to pull or read the new docs.

### 16 December 2026 — Agentic layer scoped as optional [Rochan]
- Designed an optional layer on top of the pipeline: investigator agent + verifier agent, coordinated by a plain-Python orchestrator, writing an inspection brief per mine (SPDD 0.12, `PLAN.md`).
- Only if time permits and the rest of the project works. The base system does not depend on it. Nothing implemented yet.
- Deviation: DEV-S-14.

### 16 December 2026 — Plan redone for the 17 Dec presentation [Rochan]
- Prototype presentation is 17 Dec at 16:00. Code freeze moved to 17 Dec 12:00.
- `PLAN.md` rewritten as a two-day schedule, with quality items Q1-Q9 (full-area Module 1, calibration, low-confidence outlines, TATR boundary, bank-ochre decision, Prithvi on our imagery, measured accuracy) ahead of new features.
- Handoff times updated in SPDD 0.10 and both guides. Diagram generator added as `docs/diagrams/make_diagrams.py`. No design change, so the diagrams themselves are unchanged.
- Deviation: DEV-S-15.

## Rochan

- [x] Stage 0: repository, `.gitignore`, `requirements.txt`, `contracts.py`, config split, move `build_vectors.py`
- [x] Problems 8-10 (offline model load, `flush_gpu`, `PROJ_DATA`)
- [ ] Ingestion and median composites
- [ ] AMD go/no-go test
- [ ] Tile engine
- [ ] Module 1
- [ ] Module 2
- [ ] PDF report
- [ ] Calibration, hardware profiling and offline test

### Entries
### 15 December 2026 — F1 GPU memory release and PROJ path (SPDD 0.2, problems 9 and 10)
- `config/env_guards.py`: `flush_gpu()` no longer takes a model; PROJ path forced to the conda environment's copy.
- `scripts/stage_models.py`: deletes its model before calling `flush_gpu()` (syntax checked; script not re-run).
- Verified: CRS calls succeed with the PostGIS `PROJ_LIB` set (they fail without the guard); GPU memory 1.29 GB loaded, 0.01 GB after cleanup.
- Shared file changed (DEV-R-07): Adhishree should pull.
- Committed and pushed (`7abe5d9`).

### 15 December 2026 — F2 Offline Prithvi loader (SPDD 0.2, problems 7 and 8)
- Added `src/engine/prithvi.py`: `load_prithvi`, `prepare_input`, `water_probability`.
- Verified with Hugging Face offline: strict weight load; inputs match terratorch normalisation (max difference 0.001); 2.02 GB peak at 256 px, batch 2.
- Sample image: water 47.0% against 45.4% from MNDWI, overlap (IoU) 0.93. This is agreement with an index, not accuracy against labels.
- The originally listed statistics gave IoU 0.92 on the same image, so their effect there was small.
- Open risk: the model was fine-tuned on top-of-atmosphere (L1C) images, we feed surface reflectance (L2A). Check on Chandrapur pixels at the AMD go/no-go test.
- Deviation DEV-R-04 done.
- **Pending:** commit, push, pull request (manual). **Next:** ingestion of Sentinel-2 composites.

---

### 15 December 2026 — I1 Sentinel-2 composites [Rochan]
- New `src/ingest/composite.py` and `scripts/run_ingest.py`; `config/thresholds.yaml` gains `min_clear_obs: 3` and `bad_scl_classes: [0, 1, 3, 8, 9, 10, 11]`.
- Method: scenes under 15% cloud, per-pixel cloud/shadow mask from SCL, minus 1000 DN (baseline 05.x), 0-1 reflectance, per-band median, written in 1024-pixel blocks.
- Bug found and fixed: scene footprints are on the assets (`proj:bbox`), not on the item, so the first version read scenes that did not touch a block and stalled. It now skips them (the code raises an error if a footprint is missing).
- Durgapur 5 km test (`docs/progress/06_composite_test.png`): live 29 scenes, 7-8 clear observations per pixel; baseline 20 scenes, 4-6; all values in [0, 1]; live and baseline medians agree (B03 0.078 / 0.079), so no offset bias; no tile seams or visible cloud. Water patches lose one scene as shadow, which is harmless.
- Full-area run started in the background (live, then baseline). Not yet verified.
- Handoff H2 (composites to everyone) is pending until the run passes `check_raster`.
- **Pending:** wait for the run; check outputs; commit (manual).

### 15 December 2026 — Module 1 (dust and green belt) code [Rochan]
- New `src/modules/spectral.py` (NDVI, NDRE, MNDWI, AWEI_sh, VNIR albedo, water mask; Module 2 reuses it), `src/modules/m1_dust_greenbelt.py` and `scripts/run_rasters.py`; `config/thresholds.yaml` gains `a_coal`, `a_soil`, `water_mndwi_min`, `bare_ndvi_max`, `veg_ndvi_min`, `greenbelt_ndvi_min`, `greenbelt_ndre_min` (all provisional).
- Rules as in SPDD 3.1 (Revision 2): water masked first; FCD is albedo-based and only on bare, non-water pixels under the albedo gate; green belt = NDVI >= 0.45 and NDRE >= 0.30; NDRE anomaly = NDRE minus the upwind control mean on vegetated pixels. WorldCover (cropland exclusion) is optional.
- Tested on the Durgapur 5 km window (`docs/progress/07_module1_test.png`): FCD is nodata on all water pixels; 2.5% of bare pixels have FCD above 0.5 (live) and 4.3% (baseline). Flagged pixels are small patches (rail sidings, a few dark pit ponds), not whole areas. FCD values are provisional until `a_coal` and `a_soil` are calibrated on real pixels. The test used a dense-forest patch as the control; the real run uses Adhishree's `upwind_forest_control` polygon.
- Not yet run on the full grid: needs the composites (run in progress). Not yet checked at the other four mines.
- **Pending:** full-grid run and contract checks, check at all five mines, commit (manual).

### 16 December 2026 — Composite builder made resumable; live composite done [Rochan]
- `src/ingest/composite.py`: per-read retries, an unreadable scene is skipped within a block, finished blocks are saved so a restart resumes, and temp files are closed before deletion (Windows file lock).
- Live composite (Nov-Dec 2026) built for the full area and passed the contract check. 100% of pixels, and 100% inside each of the five mine outlines, have at least 3 clear observations (median 8).
- Baseline composite (Nov-Dec 2024) built for the full area on 16 Dec 06:33 and passed the contract check. No nodata in a downsampled read; green band (B03) median 0.084 against 0.076 in the live composite.
- **Pending:** commit on `rochan/composite-resume` and pull request into `dev` (manual); Module 1 full-area run.

### 16 December 2026 — Q1 Module 1 on the full area [Rochan]
- Ran `python -m scripts.run_rasters m1` with no code or threshold changes (13 s). Six `m1_*` rasters written for 2026 and 2024, all pass `contracts.check_raster`.
- Value checks pass in both years: FCD within 0-1, no dust, green-belt or stress value on any water pixel, nodata matches the composites.
- Looked at all five mines in both years. Picture (2026): `docs/progress/08_module1_full_run.png`. All numbers below are uncalibrated; there is no measured accuracy.
- Looks right: large dark areas appear on visible coal yards southwest of Durgapur and northeast and east of Ghugus, in both years.
- Problem for Q3 (dust): pond and river edges are flagged as dark. 24% (2026) and 39% (2024) of pixels with FCD > 0.5 are within 30 m of detected water, which is under 2% of the area. At Padmapur inside the outline it is 98%, at Durgapur inside the outline 89% (2026).
- Problem for Q4 (green belt): the rule also flags crop fields. Flagged share of the whole area is 74.5% in 2024 and 52.1% in 2026, so the year-on-year change must not be reported as vegetation loss.
- Problem for Q2 (stress): the control circle is dense forest (94% with NDVI >= 0.6), but farmland scores as "stressed" against it. Median anomaly of vegetation within 500 m of the mines is -0.173, and more than 5 km from any mine -0.185 (2024: -0.145 and -0.113). The layer is not usable as a mine-stress signal as it is.
- For Q5 (outlines): the Lalpeth outline includes a southern rectangle that is village and farmland, and the northern Bhatadi box is mostly fields and scrub.
- No deviations.
- **Pending:** send rasters over Drive (H4a); commit on `rochan/m1-full-run` (manual).

### 16 December 2026 — WorldCover 2021 on the common grid [Rochan]
- New `src/ingest/worldcover.py`; `scripts/run_ingest.py` gains a `worldcover` option. Output `data/raw_stac/worldcover_2021.tif` (one ESA tile, 8 s), passes `contracts.check_raster`.
- Whole area: cropland 52.5%, trees 24.8%, grassland 13.1%, built-up 3.1%, shrubland 2.7%, bare 2.5%, water 1.5%.
- Alignment check: the control forest circle is 94.0% trees in WorldCover.
- Supports the Q4 diagnosis: of the pixels the current green-belt rule flags, 47% (2026) and 56% (2024) are WorldCover cropland. Of WorldCover tree pixels, 88.0% (2026) and 93.2% (2024) pass the rule.
- Module 1 does not use it yet; its rasters are unchanged. No deviations.
- **Pending:** commit (manual). **Next:** water-edge fix for the dust map.

### 16 December 2026 — Q3 (part): water-edge fix for the dust map [Rochan]
- `m1_dust_greenbelt.py` gives no FCD within 20 m of water in either year; new `water_buffer_m: 20` in `thresholds.yaml`. Deviation DEV-R-08.
- Distance chosen by comparing 0, 10, 20 and 30 m (`docs/progress/09_water_edge_fix.png`). At 20 m, dark area (FCD > 0.5, 2026) inside the Padmapur outline goes 3.8 to 0.1 ha and inside Durgapur 10.7 to 1.4 ha, while the large coal yards near Durgapur (47.5 ha) and Ghugus (30 ha) are unchanged. 30 m adds almost nothing.
- Whole area: dark area 1335 to 996 ha (2026), 646 to 393 ha (2024).
- Rerun on both years: contract and value checks pass; green-belt and stress rasters are byte-identical to before.
- Still open for Q3: `a_coal` / `a_soil` are uncalibrated; shadows, ash pond and dark soil not checked. No measured accuracy.
- **Pending:** commit (manual). **Next:** green belt restricted to trees (Q4).

### 16 December 2026 — Q4: green belt restricted to trees [Rochan]
- `m1_dust_greenbelt.py`: a pixel is green belt only if it passes the NDVI/NDRE rule and is trees in WorldCover 2021. If WorldCover is missing the run logs it and continues without the restriction. Deviation DEV-R-09.
- Whole area: 52.1% to 21.9% (2026), 74.5% to 23.1% (2024). The gap between the years goes from 22.4 points to 1.2.
- Looked at Bhatadi, Durgapur and Lalpeth before and after (`docs/progress/10_greenbelt_fix.png`): fields drop out, forest and riverside trees stay.
- Rerun on both years: contract and value checks pass; dust and stress rasters are byte-identical to before.
- Limits: WorldCover is from 2021, so newer plantations are missed, and vegetated dumps it calls grass or shrub do not count (Padmapur outline drops from 13.8% to 0.3%). NDVI/NDRE thresholds were not retuned. No measured accuracy.
- **Pending:** commit (manual). **Next:** stress layer, trees against trees (Q2).

### 16 December 2026 — Q2: stress layer test, trees against trees [Rochan]
- Read-only test, no code or raster changes. Median NDRE of WorldCover tree pixels within 500 m of each mine, ranked against the same-shaped ring at 300 random locations more than 5 km from any mine. Pass mark fixed beforehand: lowest 5% in both years.
- Durgapur, Bhatadi, Lalpeth, Padmapur: no signal. Ghugus: NDRE 0.350 in 2026 (lowest 1%) and 0.427 in 2024 (lowest 3%), against 0.447 and 0.486 for trees far from any mine.
- Not evidence of cause: Ghugus also has a town and heavy industry next to it.
- Approved and implemented the same day, see the next entry.

### 16 December 2026 — Stress layer changed, Lalpeth outline fixed, bank-ochre dropped [Rochan]
- `m1_ndre_anomaly` is now tree pixels only, minus the median NDRE of trees more than 5 km from any mine (0.449 in 2026, 0.487 in 2024). DEV-R-10. Median within 500 m, 2026: Durgapur -0.019, Bhatadi +0.028, Lalpeth +0.015, Padmapur +0.008, Ghugus -0.098.
- Rerun on both years: contract and value checks pass; dust and green-belt rasters are byte-identical. Placebo test repeated with the new Lalpeth outline: same result, only Ghugus passes.
- Lalpeth outline is now the pit only (340 to 119 ha). Lalpeth buffers, both Lalpeth reaches and the ROI rebuilt offline; checked that the other four mines and all other layers are unchanged. DEV-S-17. The two GeoPackages and `aoi_mines.yaml` go to Adhishree to commit.
- Bank-ochre indicator dropped from the MVP (DEV-S-16). The rest of Module 2 is unchanged.
- Diagrams regenerated for the new Module 1 rules.
- **Pending:** commit, Drive upload and message to Adhishree (manual). **Next:** Module 2.

### 16 December 2026 — Final Module 1 picture [Rochan]
- `docs/progress/11_module1_final.png`: all five mines with the current dust, green-belt and tree-health maps. Replaces 08.
- Robustness check for the Ghugus result: with only still-green tree pixels (NDVI >= 0.45), Ghugus is still lowest (0% in 2026, 1% in 2024) and no other mine passes. Land cleared since 2021 does not explain it.

### 16 December 2026 — Padmapur outline is a flooding pit [Rochan]
- Read-only check for Q5. Water inside the Padmapur outline: 26% in Nov-Dec 2024, 37% in Nov-Dec 2026 (WorldCover 2021: 5%). Consistent with a mothballed pit filling up. Identity still unconfirmed; to be checked by Bhavna.

### 16 December 2026 — Module 1 verified before handoff [Rochan]
- Rerun from scratch reproduces all six rasters byte for byte; contract, value and fix-specific checks pass; handoff zips match the current files.
- Still open: a_coal / a_soil calibration and remaining dust false-positive checks (Q3), measured accuracy (Q9), run_manifest.json.

### 16 Dec 2026: chatbot agent and Module 5 added to the plan (Rochan)
- Added a third optional agent (Q&A chatbot) to SPDD 0.12, PLAN.md and the architecture and pipeline diagrams. Deviation DEV-S-18. Not built.
- Added Module 5 (coal-dust impact on solar panels) as future scope in SPDD 0.13 and PLAN.md. Not in the diagrams. Not built.

### 16 Dec 2026: 2024 vs 2026 comparison picture, Module 6 as future scope (Rochan)
- New picture `docs/progress/12_change_2024_2026.png`: green belt kept / lost / new at all five mines. Share of 2024-green trees no longer green: Ghugus 29%, Durgapur 11%, Lalpeth 9%, Padmapur 6%, Bhatadi 6%, against 6% for trees more than 5 km from any mine. Not validated, cause not established.
- Farmland class and vegetation impact added as future scope Module 6 (SPDD 0.14, PLAN.md). Not built, not in the diagrams.

### 16 Dec 2026: soil contamination added to future Module 6 (Rochan, proposal by Adhishree)
- Module 6 is now soil contamination plus farmland and vegetation impact (SPDD 0.14, PLAN.md). Future scope only: not built, not in the diagrams.

## Adhishree

- [x] Stage 0: review and agree the interface contract
- [x] Trace mine outlines and water reaches
- [x] Official TATR ESZ KML; redraw ash bund
- [x] Mock rasters
- [x] Zonal statistics, score, Monte Carlo
- [x] Dashboard: map, scorecard, GeoJSON and PDF download buttons
- [x] Sanity check of the scores

### Entries
_None yet._

### 15 December 2026 — Stage 0 contract confirmation and H1 mock outputs [Adhishree]
- Confirmed contracts.RESULT_COLUMNS (22 columns) and config/scoring.yaml.
- Added scripts/make_mock_outputs.py and generated data/outputs/compliance_scores.geojson, data/outputs/compliance_scores.csv (5 mines, including insufficient data cases and empty MC fields for Bhavna), and 9 verified mock module rasters in data/outputs/rasters/.
- Shared compliance_scores files with Bhavna via team chat (Handoff H1).
- **Next:** fix water reaches + Durgapur outfall polygon and stage official TATR ESZ KML (Handoff H4).

### 15 December 2026 — Mine outlines fixed [Rochan, on Adhishree's files]
- `scripts/fetch_osm_mine_polygons.py` fetched five OSM outlines (`overpass.openstreetmap.fr`; the working User-Agent is `chandrapur-mine-compliance-check/0.1`).
- `src/vectors/build_vectors.py`: uses the outlines instead of circles/boxes (no quarry merge on them), working Overpass servers, new columns `outline_source` and `outline_confidence` in `zone_a_mines`.
- `config/aoi_mines.yaml`: corrected coordinates and `outline:` blocks.
- Rebuilt `chandrapur_zones.gpkg` (not committed; Adhishree commits it). Checked: no overlaps between mines, all nine layers and contract columns present, ash bund overlaps no mine. Mapped area: Durgapur 1156 ha, Bhatadi 993 (OSM pit plus clearance box), Lalpeth 340, Padmapur 101, Ghugus 350.
- Still open (Adhishree): river reaches (not re-measured; they are still 30 m buffers of river lines), official TATR KML (placeholder still covers 92% of Padmapur, 6% of Durgapur), Padmapur and Lalpeth identity, Bhatadi lease shape. Progress pictures 02 and 04 not regenerated.
- Deviations: DEV-A-05 to DEV-A-07 done.
- **Pending:** commit and push (manual); tell Adhishree.

### 16 December 2026 — Real Module 1 Zonal Stats, Compliance Scoring, Monte Carlo & Dashboard [Adhishree]
- Built src/fusion/zonal_stats.py, src/fusion/compliance.py, and scripts/run_compliance.py aligned with contracts.py and DEV-S-16 (bank-ochre dropped; green-belt evaluated inside the 500 m peripheral buffer zone_b_air_500m against the 33% norm; m1_ndre_anomaly aggregated via median over zone_b_air_500m).
- Executed on real 2024/2026 Module 1 rasters (--m1-only, water_status = "insufficient data" until Module 2 arrives at 21:00) with 2,000-trial Monte Carlo 90% confidence intervals (compliance_scores.csv & compliance_scores.geojson): ghugus_oc (35.2, [28.3, 41.5]), hatadi_oc (24.9, [17.9, 31.2]), padmapur_oc (24.0, [17.1, 30.3]), durgapur_oc (12.6, [5.7, 19.0]), hindustan_lalpeth_oc ( .0, [0.0, 6.3]).
- Built the offline-capable Streamlit dashboard (pp/streamlit_app.py, pp/map_view.py, pp/scorecard.py) with interactive Folium layers, local raster PNG overlays, five-mine ranked scorecard, provisional triage disclaimer, and GeoJSON/PDF download buttons.

### 16 December 2026 ? H4 Vectors, Official TATR ESZ KML & Durgapur Mainstem Reach Extension [Adhishree]
- Integrated official Chandrapur District TATR Eco-Sensitive Zone boundary (`data/vectors/tatr_esz.kml`, 10,491.22 ha; 0.00 ha overlap with all five mines) and committed updated `chandrapur_zones.gpkg` (including Rochan's 118.51 ha Lalpeth pit-only update per DEV-S-17), `aoi_mines.yaml`, `mine_outlines_osm.gpkg`, and `src/vectors/build_vectors.py` (`PR #18`, commit `c8e8420`).
- Extended `durgapur_oc` `downstream_impact` reach into the mainstem Erai River below the Motghat Nalla confluence (820.48 ha; DEV-A-08), increasing captured water pixels on `m2_water.tif` from `0` to `303` (`>= 30` minimum; `243` upstream) so all five mines compute valid Module 2 water indicators.

### 16 December 2026 ? Full M1 + M2 Compliance Scoring, Offline Map & Dashboard Finalization [Adhishree]
- Ran full Module 1 + Module 2 compliance scoring (`scripts/run_compliance.py`) on Rochan's `3_module2_rasters.zip` using reach medians (`downstream - upstream`) and `< 30` pixel gating (`water_status = ok` across all five mines).
- Applied final scoring and dashboard updates (`PR #19`, DEV-A-09 to DEV-A-14):
  - **Offline map rendering (`app/map_view.py`, `app/streamlit_app.py`):** Cached local Leaflet, jQuery, and Bootstrap JS/CSS assets in `app/static/` and inlined them directly into the rendered HTML (stripping external CDN URLs) so the interactive map loads with Wi-Fi off in a fresh browser window.
  - **Water score (`S2`) & dust threshold (`src/fusion/compliance.py`, `src/fusion/zonal_stats.py`):** Removed uncalibrated hue angle from `S2` (scored on ferric iron ratio `delta_fi_rb` only) and updated the dust area threshold from `FCD > 0.25` to `FCD > 0.5`.
  - **Risk cut-offs & mine labels (`compliance.py`, `scorecard.py`, `map_view.py`, `aoi_mines.yaml`, `chandrapur_zones.gpkg`):** Updated risk tier cut-offs to `50 / 80` (`Low` < 50, `Watch` 50?79.9, `Critical` >= 80) to match SPDD; changed `ghugus_oc` status to `"coal exhausted"`; added `"outline unconfirmed"` labels on `padmapur_oc` and `hindustan_lalpeth_oc`; added red map pins and `"Unusual water, sample recommended"` warning badges for mines with flagged pools in `m2_water_pools.geojson` without altering `CRS`.
  - **Live analysis UI (`app/streamlit_app.py`):** Wired the `"Analyse a mine"` (`src.analyse`) UI block into the dashboard (awaiting `dev` merge of `src/analyse.py` and the three `data/raw_stac/` GeoTIFFs).

## Bhavna

### Checklist
- [ ] MPCB notice check
- [ ] TATR boundary source
- [ ] Notes on the five mines, references
- [ ] Slides, demo script and video, judge Q&A sheet
- [ ] README

### Entries
(Bhavna adds entries here.)

Chandrapur Mine Environmental Compliance and Ground Stability.

**How to use:** add an entry after each step, only in your own section (or in Shared for joint work). Newest entry goes at the bottom of its section. Plan changes go in `DEVIATIONS.md`. Early setup history is in `Logs.txt`.

## Status Board

| Stage (SPDD 0.6) | Rochan | Adhishree |
| :--- | :--- | :--- |
| 0. Setup | In progress (S0.5 done, S0.6 pending) | Done (contract reviewed, env ready) |
| 1. Foundations | In progress (F1, F2 done) | Done (H1 mock outputs & H4 vectors/TATR KML done) |
| 2. Go/No-Go | Not started | Done (reach pixel & vector checks passed) |
| 3. Core | Not started | Done (zonal_stats, compliance, Monte Carlo) |
| 4. Integration | Not started | Done (M1+M2 scoring & offline dashboard) |

Update only your own column.

---

## Shared

### Before 15 December 2026 (from `Logs.txt`)
- Conda env `mine_comp` (Python 3.11), geospatial stack, PyTorch 2.5.1+cu121 and libraries installed; PROJ path fixed.
- Smoke test passed: CUDA FP16 and remote Sentinel-2 read.
- `config/env_guards.py` and `config/aoi_mines.yaml` created.
- Pillow DLL load order fixed; Prithvi-Sen1Floods11 staged.
- HydroRIVERS clipped; `chandrapur_zones.gpkg` built with placeholder geometry (all Overpass servers failed).

### 15 December 2026 — Review of SPDD and code (read-only)
- Verified: Sentinel-2 availability (29 live, 20 baseline scenes); Prithvi loads and uses 2.02 GB.
- Found: river reaches hold almost no water; mine polygons are placeholders that overlap; several formula errors; `flush_gpu` frees nothing.
- Full list: SPDD Section 0.2.

### 15 December 2026 — SPDD Revision 2
- Added Part 0: status, known problems, team division, file ownership, interface contract, build order.
- Corrected formulas and model settings in Part I and Part II.
- Saved the previous version as `SPDD_v1_original_backup.md`.
- Created `PROGRESS_LOG.md` and `DEVIATIONS.md`.
- No code changed.

**Next:** fix the current issues (SPDD 0.2), starting with Stage 0.

### 15 December 2026 — Adhishree setup guide
- Added `ADHISHREE_SETUP.md`: tasks that can start now, environment setup after the repository exists, daily git workflow.
- **Next:** Stage 0 (repository and shared files), then share the link with Adhishree.

### 15 December 2026 — Working rules and member labels
- Added working rules (SPDD 0.7) and Stage 0 steps (SPDD 0.8).
- Labelled every phase, step and module in the SPDD with its member.
- **Next:** S0.1, waiting for approval.

### 15 December 2026 — S0.1 Make the folder safe to commit [Rochan]
- Added root `.gitignore`; updated `chandrapur-mine-compliance/.gitignore` (models, rasters and outputs excluded; river and vector files now included).
- Removed the personal contact address from the User-Agent in `build_vectors.py`.
- Dry run: 29 files, about 800 KB, no model files, no email address.
- Repository: https://github.com/Macbeth1501/Mine_Environmental_Compliance_and_Ground_Stability (empty and public at the time of checking).
- Added the repository URL to `ADHISHREE_SETUP.md`.
- No deviations in this step.
- **Pending:** `git init` and first commit (run manually). **Next:** S0.2 `requirements.txt`.

### 15 December 2026 — Commit authorship rule
- Added rule 5 to SPDD 0.7: one author per commit, no co-author or attribution lines.
- No deviations. `git init` and first commit still pending.

### 15 December 2026 — First push [S0.1 done, Rochan]
- Commit `3da5823` pushed to `main`: 29 files, single author, no model files.
- No deviations.
- **Next:** S0.2 `requirements.txt`.

### 15 December 2026 — S0.2 Requirement files [Rochan]
- Added `requirements.txt` and `requirements-ml.txt` with versions from the `mine_comp` environment; conda packages listed as an install command.
- Dry run: every pip requirement already satisfied; `pip check` reports no broken requirements. A fresh install on a second machine is not yet tested.
- Updated `ADHISHREE_SETUP.md` section B2. Deviation: DEV-S-05.
- **Pending:** commit and push (manual). **Next:** S0.3 `contracts.py`.

### 15 December 2026 — S0.3 Interface contract [Rochan; Adhishree to review]
- Added `src/common/__init__.py` and `src/common/contracts.py` (grid, raster specs, vector layers, mine IDs, `raster_path`, `raster_profile`, `check_raster`).
- Verified: grid bounds and size match the AOI; layers, columns, mine IDs and reach types match the current GeoPackage and config.
- `check_raster` accepts correct test files and rejects wrong dtype, shifted grid and wrong nodata. It does not check pixel values.
- No deviations.
- **Pending:** Adhishree review. S0.2 and S0.3 committed and pushed (`6b22119`).

### 15 December 2026 — S0.4 Config split [Rochan; Adhishree to review]
- `aoi_mines.yaml` now holds only the area and mines; added `thresholds.yaml` (Rochan) and `scoring.yaml` (Adhishree).
- Marked simulation-derived limits as provisional; added `delta_ndti_crit: 0.15` and `critical_hue_max_deg: 65.0`.
- Verified: no previous value lost or changed. Deviation DEV-S-02 done.

### 15 December 2026 — S0.5 Move vector script [Rochan]
- `src/ingest/build_vectors.py` moved to `src/vectors/build_vectors.py` (run as `python -m src.vectors.build_vectors`).
- Verified in a scratch folder with Overpass stubbed: all layers identical to the current GeoPackage. Deviation DEV-S-03 done.
- **Pending:** commit and push (manual). **Next:** S0.6 invite Adhishree.

### 15 December 2026 — Names instead of member numbers
- Rochan and Adhishree replace the member labels in all documents and code comments; the setup guide is now `ADHISHREE_SETUP.md`; branch prefixes are `rochan/` and `adhishree/`; deviation IDs are `DEV-R-nn` and `DEV-A-nn`.
- S0.4 and S0.5 committed (`5e8a4cc`).

### 15 December 2026 — Progress pictures and mine location check [Rochan]
- `docs/progress/01-03`: study area on a real Sentinel-2 image, each mine with current layers and water-model mask, model check on its sample image.
- `docs/progress/04_outline_verification.png` and `docs/outline_verification.md`: placeholders compared with OpenStreetMap mine polygons, Global Energy Monitor points and place names.
- Result: Durgapur, Bhatadi (pit) and Ghugus located with high confidence, 2.2-2.5 km from the placeholders; Padmapur and Lalpeth candidates only (low to medium). Two official documents could not be read.
- Found working OpenStreetMap servers (the ones in `build_vectors.py` fail).
- Pull request #1 merged (F1, F2).
- Deviations: DEV-S-06, DEV-A-05 to DEV-A-07 (for Adhishree to act on).
- **Pending:** commit and push (manual); tell Adhishree. **Next:** I1 Sentinel-2 composites.

### 15 December 2026 — Adhishree's three suggestions evaluated [Rochan]
- Checked hybrid AI + spectral, bank-ochre and combined map/scorecard against code and imagery; decisions recorded in SPDD Section 0.9 (also edited: Sections 3.2, 5.4, Step 7.1).
- Bank-ochre test on 28 Nov 2026 imagery at five sites: rule is not specific (picture `docs/progress/05_bank_ochre_test.png`). `m2_bank_ochre.tif` is not built yet.
- Deviations: DEV-S-07 to DEV-S-09. No code changed; contract unchanged.
- **Pending:** commit (manual); tell Adhishree. Outline fix (DEV-A-05 to A-07) is paused.

---

### 15 December 2026 — Branch structure [Rochan]
- Rochan set the structure: `main` (stable, only Rochan merges), `dev` (integration), personal branches `<name>/<task>` from `dev`. Written in SPDD 0.11 (rules and the verification gate), 0.4, `PLAN.md` and both setup guides.
- **Rochan to do once:** create `dev` from `main` and push it; protect `main` and `dev` in GitHub settings (may need a paid plan for private repositories). Merge the `rochan/add-bhavna` pull request into `main` first so `dev` starts with these documents.
- Deviation: DEV-S-11.

### 15 December 2026 — Task list rebalanced [Rochan]
- Tasks redistributed across the three people (SPDD 0.3, 0.4, 0.5, 0.6, 0.9, 0.10 and the labels in 4.3, 5.4, Phases 2, 6, 7 updated; `PLAN.md`, `BHAVNA_SETUP.md`, `ADHISHREE_SETUP.md` rewritten).
- Rochan: WorldCover, DEM, slope and hardware profiling. Adhishree: Monte Carlo, dashboard page and map, overlays. Bhavna: scorecard, PDF and GeoJSON export, MPCB notice check, offline test, slides, video, README.
- Handoffs renumbered H1-H5 (SPDD 0.10). `contracts.py` comments updated (no change to names or columns).
- Deviation: DEV-S-12.
- **Pending:** commit (manual); ask Adhishree and Bhavna to pull `dev` after the merge.

### 15 December 2026 — Third team member (Bhavna) and new plan [Rochan]
- Bhavna joined. Work was taken from both Rochan and Adhishree: Bhavna owns WorldCover/DEM/slope, the dashboard, PDF and GeoJSON export, Monte Carlo, hardware profiling, the offline test, source verification (MPCB notice) and the pitch materials.
- SPDD: Sections 0.3 to 0.8 rewritten, new 0.10 (handoffs H1-H6), owner labels updated in 4.3, 5.4, Phases 2, 6 and 7 and the master matrix.
- `src/common/contracts.py`: added `slope_deg` and the proposed results file (`RESULT_COLUMNS`, `check_results`). **Adhishree must confirm or change the columns** (shared file, DEV-S-10).
- New `BHAVNA_SETUP.md`; `ADHISHREE_SETUP.md` updated; `PLAN.md` rewritten as a three-person schedule to 16 Dec night.
- Verified: contracts import and `check_results` run. Nothing else was run.
- **Pending:** commit (manual); tell Adhishree and add Bhavna on GitHub.

### 16 December 2026 — Task split updated [Rochan]
- Rochan: adds the PDF report and the offline test. Adhishree: adds the scorecard and the GeoJSON / PDF download buttons. Bhavna: research and documentation.
- Updated SPDD Part 0 and owner labels, `PLAN.md`, both guides and the ownership comments in `contracts.py` (no change to names, columns or paths).
- Deviation: DEV-S-13.
- **Pending:** commit and pull request into `dev` (manual); ask Adhishree and Bhavna to pull or read the new docs.

### 16 December 2026 — Agentic layer scoped as optional [Rochan]
- Designed an optional layer on top of the pipeline: investigator agent + verifier agent, coordinated by a plain-Python orchestrator, writing an inspection brief per mine (SPDD 0.12, `PLAN.md`).
- Only if time permits and the rest of the project works. The base system does not depend on it. Nothing implemented yet.
- Deviation: DEV-S-14.

### 16 December 2026 — Plan redone for the 17 Dec presentation [Rochan]
- Prototype presentation is 17 Dec at 16:00. Code freeze moved to 17 Dec 12:00.
- `PLAN.md` rewritten as a two-day schedule, with quality items Q1-Q9 (full-area Module 1, calibration, low-confidence outlines, TATR boundary, bank-ochre decision, Prithvi on our imagery, measured accuracy) ahead of new features.
- Handoff times updated in SPDD 0.10 and both guides. Diagram generator added as `docs/diagrams/make_diagrams.py`. No design change, so the diagrams themselves are unchanged.
- Deviation: DEV-S-15.

## Rochan

- [x] Stage 0: repository, `.gitignore`, `requirements.txt`, `contracts.py`, config split, move `build_vectors.py`
- [x] Problems 8-10 (offline model load, `flush_gpu`, `PROJ_DATA`)
- [ ] Ingestion and median composites
- [ ] AMD go/no-go test
- [ ] Tile engine
- [ ] Module 1
- [ ] Module 2
- [ ] PDF report
- [ ] Calibration, hardware profiling and offline test

### Entries
### 15 December 2026 — F1 GPU memory release and PROJ path (SPDD 0.2, problems 9 and 10)
- `config/env_guards.py`: `flush_gpu()` no longer takes a model; PROJ path forced to the conda environment's copy.
- `scripts/stage_models.py`: deletes its model before calling `flush_gpu()` (syntax checked; script not re-run).
- Verified: CRS calls succeed with the PostGIS `PROJ_LIB` set (they fail without the guard); GPU memory 1.29 GB loaded, 0.01 GB after cleanup.
- Shared file changed (DEV-R-07): Adhishree should pull.
- Committed and pushed (`7abe5d9`).

### 15 December 2026 — F2 Offline Prithvi loader (SPDD 0.2, problems 7 and 8)
- Added `src/engine/prithvi.py`: `load_prithvi`, `prepare_input`, `water_probability`.
- Verified with Hugging Face offline: strict weight load; inputs match terratorch normalisation (max difference 0.001); 2.02 GB peak at 256 px, batch 2.
- Sample image: water 47.0% against 45.4% from MNDWI, overlap (IoU) 0.93. This is agreement with an index, not accuracy against labels.
- The originally listed statistics gave IoU 0.92 on the same image, so their effect there was small.
- Open risk: the model was fine-tuned on top-of-atmosphere (L1C) images, we feed surface reflectance (L2A). Check on Chandrapur pixels at the AMD go/no-go test.
- Deviation DEV-R-04 done.
- **Pending:** commit, push, pull request (manual). **Next:** ingestion of Sentinel-2 composites.

---

### 15 December 2026 — I1 Sentinel-2 composites [Rochan]
- New `src/ingest/composite.py` and `scripts/run_ingest.py`; `config/thresholds.yaml` gains `min_clear_obs: 3` and `bad_scl_classes: [0, 1, 3, 8, 9, 10, 11]`.
- Method: scenes under 15% cloud, per-pixel cloud/shadow mask from SCL, minus 1000 DN (baseline 05.x), 0-1 reflectance, per-band median, written in 1024-pixel blocks.
- Bug found and fixed: scene footprints are on the assets (`proj:bbox`), not on the item, so the first version read scenes that did not touch a block and stalled. It now skips them (the code raises an error if a footprint is missing).
- Durgapur 5 km test (`docs/progress/06_composite_test.png`): live 29 scenes, 7-8 clear observations per pixel; baseline 20 scenes, 4-6; all values in [0, 1]; live and baseline medians agree (B03 0.078 / 0.079), so no offset bias; no tile seams or visible cloud. Water patches lose one scene as shadow, which is harmless.
- Full-area run started in the background (live, then baseline). Not yet verified.
- Handoff H2 (composites to everyone) is pending until the run passes `check_raster`.
- **Pending:** wait for the run; check outputs; commit (manual).

### 15 December 2026 — Module 1 (dust and green belt) code [Rochan]
- New `src/modules/spectral.py` (NDVI, NDRE, MNDWI, AWEI_sh, VNIR albedo, water mask; Module 2 reuses it), `src/modules/m1_dust_greenbelt.py` and `scripts/run_rasters.py`; `config/thresholds.yaml` gains `a_coal`, `a_soil`, `water_mndwi_min`, `bare_ndvi_max`, `veg_ndvi_min`, `greenbelt_ndvi_min`, `greenbelt_ndre_min` (all provisional).
- Rules as in SPDD 3.1 (Revision 2): water masked first; FCD is albedo-based and only on bare, non-water pixels under the albedo gate; green belt = NDVI >= 0.45 and NDRE >= 0.30; NDRE anomaly = NDRE minus the upwind control mean on vegetated pixels. WorldCover (cropland exclusion) is optional.
- Tested on the Durgapur 5 km window (`docs/progress/07_module1_test.png`): FCD is nodata on all water pixels; 2.5% of bare pixels have FCD above 0.5 (live) and 4.3% (baseline). Flagged pixels are small patches (rail sidings, a few dark pit ponds), not whole areas. FCD values are provisional until `a_coal` and `a_soil` are calibrated on real pixels. The test used a dense-forest patch as the control; the real run uses Adhishree's `upwind_forest_control` polygon.
- Not yet run on the full grid: needs the composites (run in progress). Not yet checked at the other four mines.
- **Pending:** full-grid run and contract checks, check at all five mines, commit (manual).

### 16 December 2026 — Composite builder made resumable; live composite done [Rochan]
- `src/ingest/composite.py`: per-read retries, an unreadable scene is skipped within a block, finished blocks are saved so a restart resumes, and temp files are closed before deletion (Windows file lock).
- Live composite (Nov-Dec 2026) built for the full area and passed the contract check. 100% of pixels, and 100% inside each of the five mine outlines, have at least 3 clear observations (median 8).
- Baseline composite (Nov-Dec 2024) built for the full area on 16 Dec 06:33 and passed the contract check. No nodata in a downsampled read; green band (B03) median 0.084 against 0.076 in the live composite.
- **Pending:** commit on `rochan/composite-resume` and pull request into `dev` (manual); Module 1 full-area run.

### 16 December 2026 — Q1 Module 1 on the full area [Rochan]
- Ran `python -m scripts.run_rasters m1` with no code or threshold changes (13 s). Six `m1_*` rasters written for 2026 and 2024, all pass `contracts.check_raster`.
- Value checks pass in both years: FCD within 0-1, no dust, green-belt or stress value on any water pixel, nodata matches the composites.
- Looked at all five mines in both years. Picture (2026): `docs/progress/08_module1_full_run.png`. All numbers below are uncalibrated; there is no measured accuracy.
- Looks right: large dark areas appear on visible coal yards southwest of Durgapur and northeast and east of Ghugus, in both years.
- Problem for Q3 (dust): pond and river edges are flagged as dark. 24% (2026) and 39% (2024) of pixels with FCD > 0.5 are within 30 m of detected water, which is under 2% of the area. At Padmapur inside the outline it is 98%, at Durgapur inside the outline 89% (2026).
- Problem for Q4 (green belt): the rule also flags crop fields. Flagged share of the whole area is 74.5% in 2024 and 52.1% in 2026, so the year-on-year change must not be reported as vegetation loss.
- Problem for Q2 (stress): the control circle is dense forest (94% with NDVI >= 0.6), but farmland scores as "stressed" against it. Median anomaly of vegetation within 500 m of the mines is -0.173, and more than 5 km from any mine -0.185 (2024: -0.145 and -0.113). The layer is not usable as a mine-stress signal as it is.
- For Q5 (outlines): the Lalpeth outline includes a southern rectangle that is village and farmland, and the northern Bhatadi box is mostly fields and scrub.
- No deviations.
- **Pending:** send rasters over Drive (H4a); commit on `rochan/m1-full-run` (manual).

### 16 December 2026 — WorldCover 2021 on the common grid [Rochan]
- New `src/ingest/worldcover.py`; `scripts/run_ingest.py` gains a `worldcover` option. Output `data/raw_stac/worldcover_2021.tif` (one ESA tile, 8 s), passes `contracts.check_raster`.
- Whole area: cropland 52.5%, trees 24.8%, grassland 13.1%, built-up 3.1%, shrubland 2.7%, bare 2.5%, water 1.5%.
- Alignment check: the control forest circle is 94.0% trees in WorldCover.
- Supports the Q4 diagnosis: of the pixels the current green-belt rule flags, 47% (2026) and 56% (2024) are WorldCover cropland. Of WorldCover tree pixels, 88.0% (2026) and 93.2% (2024) pass the rule.
- Module 1 does not use it yet; its rasters are unchanged. No deviations.
- **Pending:** commit (manual). **Next:** water-edge fix for the dust map.

### 16 December 2026 — Q3 (part): water-edge fix for the dust map [Rochan]
- `m1_dust_greenbelt.py` gives no FCD within 20 m of water in either year; new `water_buffer_m: 20` in `thresholds.yaml`. Deviation DEV-R-08.
- Distance chosen by comparing 0, 10, 20 and 30 m (`docs/progress/09_water_edge_fix.png`). At 20 m, dark area (FCD > 0.5, 2026) inside the Padmapur outline goes 3.8 to 0.1 ha and inside Durgapur 10.7 to 1.4 ha, while the large coal yards near Durgapur (47.5 ha) and Ghugus (30 ha) are unchanged. 30 m adds almost nothing.
- Whole area: dark area 1335 to 996 ha (2026), 646 to 393 ha (2024).
- Rerun on both years: contract and value checks pass; green-belt and stress rasters are byte-identical to before.
- Still open for Q3: `a_coal` / `a_soil` are uncalibrated; shadows, ash pond and dark soil not checked. No measured accuracy.
- **Pending:** commit (manual). **Next:** green belt restricted to trees (Q4).

### 16 December 2026 — Q4: green belt restricted to trees [Rochan]
- `m1_dust_greenbelt.py`: a pixel is green belt only if it passes the NDVI/NDRE rule and is trees in WorldCover 2021. If WorldCover is missing the run logs it and continues without the restriction. Deviation DEV-R-09.
- Whole area: 52.1% to 21.9% (2026), 74.5% to 23.1% (2024). The gap between the years goes from 22.4 points to 1.2.
- Looked at Bhatadi, Durgapur and Lalpeth before and after (`docs/progress/10_greenbelt_fix.png`): fields drop out, forest and riverside trees stay.
- Rerun on both years: contract and value checks pass; dust and stress rasters are byte-identical to before.
- Limits: WorldCover is from 2021, so newer plantations are missed, and vegetated dumps it calls grass or shrub do not count (Padmapur outline drops from 13.8% to 0.3%). NDVI/NDRE thresholds were not retuned. No measured accuracy.
- **Pending:** commit (manual). **Next:** stress layer, trees against trees (Q2).

### 16 December 2026 — Q2: stress layer test, trees against trees [Rochan]
- Read-only test, no code or raster changes. Median NDRE of WorldCover tree pixels within 500 m of each mine, ranked against the same-shaped ring at 300 random locations more than 5 km from any mine. Pass mark fixed beforehand: lowest 5% in both years.
- Durgapur, Bhatadi, Lalpeth, Padmapur: no signal. Ghugus: NDRE 0.350 in 2026 (lowest 1%) and 0.427 in 2024 (lowest 3%), against 0.447 and 0.486 for trees far from any mine.
- Not evidence of cause: Ghugus also has a town and heavy industry next to it.
- Approved and implemented the same day, see the next entry.

### 16 December 2026 — Stress layer changed, Lalpeth outline fixed, bank-ochre dropped [Rochan]
- `m1_ndre_anomaly` is now tree pixels only, minus the median NDRE of trees more than 5 km from any mine (0.449 in 2026, 0.487 in 2024). DEV-R-10. Median within 500 m, 2026: Durgapur -0.019, Bhatadi +0.028, Lalpeth +0.015, Padmapur +0.008, Ghugus -0.098.
- Rerun on both years: contract and value checks pass; dust and green-belt rasters are byte-identical. Placebo test repeated with the new Lalpeth outline: same result, only Ghugus passes.
- Lalpeth outline is now the pit only (340 to 119 ha). Lalpeth buffers, both Lalpeth reaches and the ROI rebuilt offline; checked that the other four mines and all other layers are unchanged. DEV-S-17. The two GeoPackages and `aoi_mines.yaml` go to Adhishree to commit.
- Bank-ochre indicator dropped from the MVP (DEV-S-16). The rest of Module 2 is unchanged.
- Diagrams regenerated for the new Module 1 rules.
- **Pending:** commit, Drive upload and message to Adhishree (manual). **Next:** Module 2.

### 16 December 2026 — Final Module 1 picture [Rochan]
- `docs/progress/11_module1_final.png`: all five mines with the current dust, green-belt and tree-health maps. Replaces 08.
- Robustness check for the Ghugus result: with only still-green tree pixels (NDVI >= 0.45), Ghugus is still lowest (0% in 2026, 1% in 2024) and no other mine passes. Land cleared since 2021 does not explain it.

### 16 December 2026 — Padmapur outline is a flooding pit [Rochan]
- Read-only check for Q5. Water inside the Padmapur outline: 26% in Nov-Dec 2024, 37% in Nov-Dec 2026 (WorldCover 2021: 5%). Consistent with a mothballed pit filling up. Identity still unconfirmed; to be checked by Bhavna.

### 16 December 2026 — Module 1 verified before handoff [Rochan]
- Rerun from scratch reproduces all six rasters byte for byte; contract, value and fix-specific checks pass; handoff zips match the current files.
- Still open: a_coal / a_soil calibration and remaining dust false-positive checks (Q3), measured accuracy (Q9), run_manifest.json.

### 16 Dec 2026: chatbot agent and Module 5 added to the plan (Rochan)
- Added a third optional agent (Q&A chatbot) to SPDD 0.12, PLAN.md and the architecture and pipeline diagrams. Deviation DEV-S-18. Not built.
- Added Module 5 (coal-dust impact on solar panels) as future scope in SPDD 0.13 and PLAN.md. Not in the diagrams. Not built.

### 16 Dec 2026: 2024 vs 2026 comparison picture, Module 6 as future scope (Rochan)
- New picture `docs/progress/12_change_2024_2026.png`: green belt kept / lost / new at all five mines. Share of 2024-green trees no longer green: Ghugus 29%, Durgapur 11%, Lalpeth 9%, Padmapur 6%, Bhatadi 6%, against 6% for trees more than 5 km from any mine. Not validated, cause not established.
- Farmland class and vegetation impact added as future scope Module 6 (SPDD 0.14, PLAN.md). Not built, not in the diagrams.

### 16 Dec 2026: soil contamination added to future Module 6 (Rochan, proposal by Adhishree)
- Module 6 is now soil contamination plus farmland and vegetation impact (SPDD 0.14, PLAN.md). Future scope only: not built, not in the diagrams.

### 16 Dec 2026: Module 2 built and run on both years (Rochan)
- New `src/modules/m2_water.py`; `python -m scripts.run_rasters m2`. 8 rasters, all pass the contract check, rerun is byte-identical. Handoff: `data/outputs/handoff_16dec/3_module2_rasters.zip`.
- Rivers: no iron-ratio shift across Ghugus, Bhatadi or Padmapur in either year. Durgapur and Lalpeth cannot be compared until two reach polygons are moved onto water (Adhishree).
- Pit water: the reddest pool inside Durgapur had a higher iron ratio and was muddier than every lake more than 5 km from any mine, in both years (94 and 86 lakes). Cause not established, needs a water sample.
- Pictures `13_module2_water.png` and `14_durgapur_red_water.png`. Deviations DEV-R-11, DEV-R-12. SPDD 3.2 Revision 4.
- Still open: Prithvi on our imagery (Q8), accuracy on labelled points (Q9), hue sensor correction.

### 16 Dec 2026: live analysis added to the plan (Rochan)
- Planned an Analyse button: run vegetation, tree change, dust or water on a mine or a drawn box. SPDD 0.12a, PLAN.md, DEV-S-19, diagrams 01-03 updated. Not built yet.

### 16 Dec 2026: Module 2 pool screening (Rochan)
- New `src/modules/m2_pools.py`; `python -m scripts.run_rasters pools`. Output `data/outputs/m2_water_pools.geojson`.
- Flagged: 2 of 11 water bodies at the mines in 2024 (Durgapur, Bhatadi), 1 of 8 in 2026 (Durgapur); 3 of 86 and 3 of 94 lakes far from mines. Bhatadi is a weak case (pale green, borderline).
- Checks: values recomputed from raw bands match exactly; Durgapur is flagged in all 28 of 32 setting combinations where its pool is large enough to be tested. Cause not established.
- Pictures `15_water_pool_screening.png`, `16_flagged_pools_photos.png`. DEV-R-13.

### 16 Dec 2026: water change 2024 to 2026 (Rochan)
- Compared the two water maps per mine (outline + 300 m). Padmapur +40% (26 to 37 ha) while water more than 5 km from any mine fell 11%. Durgapur +4%, Ghugus -10%, Bhatadi -45% (from 10 ha), Lalpeth +1 ha.
- Checks: identical when recomputed from raw bands; Padmapur is +37% to +44% across three water thresholds. Cause not established.
- Picture `17_water_change_2024_2026.png`; Technical_details 10.12.

### 16 Dec 2026: Bhavna's research checked (Rochan)
- TATR boundary: verified. Our KML is the file linked from chanda.nic.in (same file id).
- Padmapur and Lalpeth: not confirmed. The Padmapur point is inside our Durgapur outline; the Lalpeth box is 80% farmland (`docs/progress/20_lalpeth_which_pit.png`). Outlines unchanged.
- MPCB notice B-2501140004: **verified**. The first copy of the PDF had no links; the second has the direct MPCB download, which I opened and read (pH 2-3 into Motghat Nalla). Saved as `docs/research/mpcb_notice_2025-01-14.pdf`.
- Lalpeth Google Maps plus code in the research decodes to 19.9277, 79.3121, 0.9 km from our pit. Consistent, not proof.
- Ghugus: research says the Wardha is ~3 km east; our mapped river line is 0.14 km from the pit outline. To recheck before it goes on a slide.

### 16 Dec 2026: unused vision model removed (Rochan)
- Removed an unused feature-only vision model from the requirements, `stage_models.py`, docs and diagrams. No pipeline code used it, so no results change.

### 16 Dec 2026: Reasoning agent added to the plan (Rochan)
- Agentic layer: new Reasoning agent ("what else could explain this?") split out from the verifier, plus a self-correcting loop routed by rejection reason (DEV-S-20). Designed, not built.
- SPDD, PLAN, DEVIATIONS, Technical_details and diagrams updated.

### 16 Dec 2026: live Analyse function (Rochan)
- New `src/analyse.py`: `analyse(mine_id, kind)` returns a map PNG and the numbers. Kinds: vegetation, tree_change, coal_dust, water.
- Computed on the spot with the Module 1 and 2 functions. All 20 combinations run in 0.3-1.4 s and match the saved rasters on every pixel (0 differences). Writes nothing.
- Dashboard snippet tested in Streamlit's test runner with outbound connections blocked. Picture: `docs/progress/21_analyse_function.png`.
- Pending: Adhishree adds the button. Drawn-box version not started (optional).

### 16 Dec 2026: coal dust calibration and false-alarm check (Rochan)
- 12 largest dust detections checked against the photo: all real coal. Bare farmland away from coal: 0.63% flagged (2026), 0.38% (2024).
- Measured end members on our composite; kept the existing a_coal / a_soil (better precision). No rasters or scores changed.
- Found that the 2026 composite is ~10% darker than 2024, so dust change between years is not reported (DEV-R-14). Fly-ash test inconclusive.
- Pictures `18_dust_audit.png`, `19_dust_false_alarms.png`.

## Adhishree

- [x] Stage 0: review and agree the interface contract
- [x] Trace mine outlines and water reaches
- [x] Official TATR ESZ KML; redraw ash bund
- [x] Mock rasters
- [x] Zonal statistics, score, Monte Carlo
- [x] Dashboard: map, scorecard, GeoJSON and PDF download buttons
- [x] Sanity check of the scores

### Entries
_None yet._

### 15 December 2026 — Stage 0 contract confirmation and H1 mock outputs [Adhishree]
- Confirmed contracts.RESULT_COLUMNS (22 columns) and config/scoring.yaml.
- Added scripts/make_mock_outputs.py and generated data/outputs/compliance_scores.geojson, data/outputs/compliance_scores.csv (5 mines, including insufficient data cases and empty MC fields for Bhavna), and 9 verified mock module rasters in data/outputs/rasters/.
- Shared compliance_scores files with Bhavna via team chat (Handoff H1).
- **Next:** fix water reaches + Durgapur outfall polygon and stage official TATR ESZ KML (Handoff H4).

### 15 December 2026 — Mine outlines fixed [Rochan, on Adhishree's files]
- `scripts/fetch_osm_mine_polygons.py` fetched five OSM outlines (`overpass.openstreetmap.fr`; the working User-Agent is `chandrapur-mine-compliance-check/0.1`).
- `src/vectors/build_vectors.py`: uses the outlines instead of circles/boxes (no quarry merge on them), working Overpass servers, new columns `outline_source` and `outline_confidence` in `zone_a_mines`.
- `config/aoi_mines.yaml`: corrected coordinates and `outline:` blocks.
- Rebuilt `chandrapur_zones.gpkg` (not committed; Adhishree commits it). Checked: no overlaps between mines, all nine layers and contract columns present, ash bund overlaps no mine. Mapped area: Durgapur 1156 ha, Bhatadi 993 (OSM pit plus clearance box), Lalpeth 340, Padmapur 101, Ghugus 350.
- Still open (Adhishree): river reaches (not re-measured; they are still 30 m buffers of river lines), official TATR KML (placeholder still covers 92% of Padmapur, 6% of Durgapur), Padmapur and Lalpeth identity, Bhatadi lease shape. Progress pictures 02 and 04 not regenerated.
- Deviations: DEV-A-05 to DEV-A-07 done.
- **Pending:** commit and push (manual); tell Adhishree.

## Bhavna

### Checklist
- [ ] MPCB notice check
- [ ] TATR boundary source
- [ ] Notes on the five mines, references
- [ ] Slides, demo script and video, judge Q&A sheet
- [ ] README

### Entries
(Bhavna adds entries here.)
﻿# Progress Log

Chandrapur Mine Environmental Compliance and Ground Stability.

**How to use:** add an entry after each step, only in your own section (or in Shared for joint work). Newest entry goes at the bottom of its section. Plan changes go in `DEVIATIONS.md`. Early setup history is in `Logs.txt`.

## Status Board

As of 16 December 2026, evening.

| Area | State | Owner |
| :--- | :--- | :--- |
| Satellite composites, 2024 and 2026 | Done | Rochan |
| Module 1: coal dust, green belt, tree health | Done, accuracy measured on 400 points (two rounds of 200) | Rochan |
| Module 2: water and water-colour indicators | Done, cross-checked with Prithvi | Rochan |
| Live Analyse function | Done; dashboard button pending | Rochan (function), Adhishree (button) |
| Zones, per-mine scores, dashboard | First version done; fixes pending | Adhishree |
| PDF inspection report | Not started | Rochan |
| Offline (Wi-Fi off) test of the whole demo | Not done | Rochan, Adhishree |
| Research: MPCB notice, TATR source | Done | Bhavna |
| Slides, demo script, judge Q&A | Not done | Bhavna |
| README | Not started | Rochan, Bhavna |

Update only your own column.

---

## Shared

### Before 15 December 2026 (from `Logs.txt`)
- Conda env `mine_comp` (Python 3.11), geospatial stack, PyTorch 2.5.1+cu121 and libraries installed; PROJ path fixed.
- Smoke test passed: CUDA FP16 and remote Sentinel-2 read.
- `config/env_guards.py` and `config/aoi_mines.yaml` created.
- Pillow DLL load order fixed; Prithvi-Sen1Floods11 staged.
- HydroRIVERS clipped; `chandrapur_zones.gpkg` built with placeholder geometry (all Overpass servers failed).

### 15 December 2026 — Review of SPDD and code (read-only)
- Verified: Sentinel-2 availability (29 live, 20 baseline scenes); Prithvi loads and uses 2.02 GB.
- Found: river reaches hold almost no water; mine polygons are placeholders that overlap; several formula errors; `flush_gpu` frees nothing.
- Full list: SPDD Section 0.2.

### 15 December 2026 — SPDD Revision 2
- Added Part 0: status, known problems, team division, file ownership, interface contract, build order.
- Corrected formulas and model settings in Part I and Part II.
- Saved the previous version as `SPDD_v1_original_backup.md`.
- Created `PROGRESS_LOG.md` and `DEVIATIONS.md`.
- No code changed.

**Next:** fix the current issues (SPDD 0.2), starting with Stage 0.

### 15 December 2026 — Adhishree setup guide
- Added `ADHISHREE_SETUP.md`: tasks that can start now, environment setup after the repository exists, daily git workflow.
- **Next:** Stage 0 (repository and shared files), then share the link with Adhishree.

### 15 December 2026 — Working rules and member labels
- Added working rules (SPDD 0.7) and Stage 0 steps (SPDD 0.8).
- Labelled every phase, step and module in the SPDD with its member.
- **Next:** S0.1, waiting for approval.

### 15 December 2026 — S0.1 Make the folder safe to commit [Rochan]
- Added root `.gitignore`; updated `chandrapur-mine-compliance/.gitignore` (models, rasters and outputs excluded; river and vector files now included).
- Removed the personal contact address from the User-Agent in `build_vectors.py`.
- Dry run: 29 files, about 800 KB, no model files, no email address.
- Repository: https://github.com/Macbeth1501/Mine_Environmental_Compliance_and_Ground_Stability (empty and public at the time of checking).
- Added the repository URL to `ADHISHREE_SETUP.md`.
- No deviations in this step.
- **Pending:** `git init` and first commit (run manually). **Next:** S0.2 `requirements.txt`.

### 15 December 2026 — Commit authorship rule
- Added rule 5 to SPDD 0.7: one author per commit, no co-author or attribution lines.
- No deviations. `git init` and first commit still pending.

### 15 December 2026 — First push [S0.1 done, Rochan]
- Commit `3da5823` pushed to `main`: 29 files, single author, no model files.
- No deviations.
- **Next:** S0.2 `requirements.txt`.

### 15 December 2026 — S0.2 Requirement files [Rochan]
- Added `requirements.txt` and `requirements-ml.txt` with versions from the `mine_comp` environment; conda packages listed as an install command.
- Dry run: every pip requirement already satisfied; `pip check` reports no broken requirements. A fresh install on a second machine is not yet tested.
- Updated `ADHISHREE_SETUP.md` section B2. Deviation: DEV-S-05.
- **Pending:** commit and push (manual). **Next:** S0.3 `contracts.py`.

### 15 December 2026 — S0.3 Interface contract [Rochan; Adhishree to review]
- Added `src/common/__init__.py` and `src/common/contracts.py` (grid, raster specs, vector layers, mine IDs, `raster_path`, `raster_profile`, `check_raster`).
- Verified: grid bounds and size match the AOI; layers, columns, mine IDs and reach types match the current GeoPackage and config.
- `check_raster` accepts correct test files and rejects wrong dtype, shifted grid and wrong nodata. It does not check pixel values.
- No deviations.
- **Pending:** Adhishree review. S0.2 and S0.3 committed and pushed (`6b22119`).

### 15 December 2026 — S0.4 Config split [Rochan; Adhishree to review]
- `aoi_mines.yaml` now holds only the area and mines; added `thresholds.yaml` (Rochan) and `scoring.yaml` (Adhishree).
- Marked simulation-derived limits as provisional; added `delta_ndti_crit: 0.15` and `critical_hue_max_deg: 65.0`.
- Verified: no previous value lost or changed. Deviation DEV-S-02 done.

### 15 December 2026 — S0.5 Move vector script [Rochan]
- `src/ingest/build_vectors.py` moved to `src/vectors/build_vectors.py` (run as `python -m src.vectors.build_vectors`).
- Verified in a scratch folder with Overpass stubbed: all layers identical to the current GeoPackage. Deviation DEV-S-03 done.
- **Pending:** commit and push (manual). **Next:** S0.6 invite Adhishree.

### 15 December 2026 — Names instead of member numbers
- Rochan and Adhishree replace the member labels in all documents and code comments; the setup guide is now `ADHISHREE_SETUP.md`; branch prefixes are `rochan/` and `adhishree/`; deviation IDs are `DEV-R-nn` and `DEV-A-nn`.
- S0.4 and S0.5 committed (`5e8a4cc`).

### 15 December 2026 — Progress pictures and mine location check [Rochan]
- `docs/progress/01-03`: study area on a real Sentinel-2 image, each mine with current layers and water-model mask, model check on its sample image.
- `docs/progress/04_outline_verification.png` and `docs/outline_verification.md`: placeholders compared with OpenStreetMap mine polygons, Global Energy Monitor points and place names.
- Result: Durgapur, Bhatadi (pit) and Ghugus located with high confidence, 2.2-2.5 km from the placeholders; Padmapur and Lalpeth candidates only (low to medium). Two official documents could not be read.
- Found working OpenStreetMap servers (the ones in `build_vectors.py` fail).
- Pull request #1 merged (F1, F2).
- Deviations: DEV-S-06, DEV-A-05 to DEV-A-07 (for Adhishree to act on).
- **Pending:** commit and push (manual); tell Adhishree. **Next:** I1 Sentinel-2 composites.

### 15 December 2026 — Adhishree's three suggestions evaluated [Rochan]
- Checked hybrid AI + spectral, bank-ochre and combined map/scorecard against code and imagery; decisions recorded in SPDD Section 0.9 (also edited: Sections 3.2, 5.4, Step 7.1).
- Bank-ochre test on 28 Nov 2026 imagery at five sites: rule is not specific (picture `docs/progress/05_bank_ochre_test.png`). `m2_bank_ochre.tif` is not built yet.
- Deviations: DEV-S-07 to DEV-S-09. No code changed; contract unchanged.
- **Pending:** commit (manual); tell Adhishree. Outline fix (DEV-A-05 to A-07) is paused.

---

### 15 December 2026 — Branch structure [Rochan]
- Rochan set the structure: `main` (stable, only Rochan merges), `dev` (integration), personal branches `<name>/<task>` from `dev`. Written in SPDD 0.11 (rules and the verification gate), 0.4, `PLAN.md` and both setup guides.
- **Rochan to do once:** create `dev` from `main` and push it; protect `main` and `dev` in GitHub settings (may need a paid plan for private repositories). Merge the `rochan/add-bhavna` pull request into `main` first so `dev` starts with these documents.
- Deviation: DEV-S-11.

### 15 December 2026 — Task list rebalanced [Rochan]
- Tasks redistributed across the three people (SPDD 0.3, 0.4, 0.5, 0.6, 0.9, 0.10 and the labels in 4.3, 5.4, Phases 2, 6, 7 updated; `PLAN.md`, `BHAVNA_SETUP.md`, `ADHISHREE_SETUP.md` rewritten).
- Rochan: WorldCover, DEM, slope and hardware profiling. Adhishree: Monte Carlo, dashboard page and map, overlays. Bhavna: scorecard, PDF and GeoJSON export, MPCB notice check, offline test, slides, video, README.
- Handoffs renumbered H1-H5 (SPDD 0.10). `contracts.py` comments updated (no change to names or columns).
- Deviation: DEV-S-12.
- **Pending:** commit (manual); ask Adhishree and Bhavna to pull `dev` after the merge.

### 15 December 2026 — Third team member (Bhavna) and new plan [Rochan]
- Bhavna joined. Work was taken from both Rochan and Adhishree: Bhavna owns WorldCover/DEM/slope, the dashboard, PDF and GeoJSON export, Monte Carlo, hardware profiling, the offline test, source verification (MPCB notice) and the pitch materials.
- SPDD: Sections 0.3 to 0.8 rewritten, new 0.10 (handoffs H1-H6), owner labels updated in 4.3, 5.4, Phases 2, 6 and 7 and the master matrix.
- `src/common/contracts.py`: added `slope_deg` and the proposed results file (`RESULT_COLUMNS`, `check_results`). **Adhishree must confirm or change the columns** (shared file, DEV-S-10).
- New `BHAVNA_SETUP.md`; `ADHISHREE_SETUP.md` updated; `PLAN.md` rewritten as a three-person schedule to 16 Dec night.
- Verified: contracts import and `check_results` run. Nothing else was run.
- **Pending:** commit (manual); tell Adhishree and add Bhavna on GitHub.

### 16 December 2026 — Task split updated [Rochan]
- Rochan: adds the PDF report and the offline test. Adhishree: adds the scorecard and the GeoJSON / PDF download buttons. Bhavna: research and documentation.
- Updated SPDD Part 0 and owner labels, `PLAN.md`, both guides and the ownership comments in `contracts.py` (no change to names, columns or paths).
- Deviation: DEV-S-13.
- **Pending:** commit and pull request into `dev` (manual); ask Adhishree and Bhavna to pull or read the new docs.

### 16 December 2026 — Agentic layer scoped as optional [Rochan]
- Designed an optional layer on top of the pipeline: investigator agent + verifier agent, coordinated by a plain-Python orchestrator, writing an inspection brief per mine (SPDD 0.12, `PLAN.md`).
- Only if time permits and the rest of the project works. The base system does not depend on it. Nothing implemented yet.
- Deviation: DEV-S-14.

### 16 December 2026 — Plan redone for the 17 Dec presentation [Rochan]
- Prototype presentation is 17 Dec at 16:00. Code freeze moved to 17 Dec 12:00.
- `PLAN.md` rewritten as a two-day schedule, with quality items Q1-Q9 (full-area Module 1, calibration, low-confidence outlines, TATR boundary, bank-ochre decision, Prithvi on our imagery, measured accuracy) ahead of new features.
- Handoff times updated in SPDD 0.10 and both guides. Diagram generator added as `docs/diagrams/make_diagrams.py`. No design change, so the diagrams themselves are unchanged.
- Deviation: DEV-S-15.

## Rochan

- [x] Stage 0: repository, `.gitignore`, `requirements.txt`, `contracts.py`, config split, move `build_vectors.py`
- [x] Problems 8-10 (offline model load, `flush_gpu`, `PROJ_DATA`)
- [ ] Ingestion and median composites
- [ ] AMD go/no-go test
- [ ] Tile engine
- [ ] Module 1
- [ ] Module 2
- [ ] PDF report
- [ ] Calibration, hardware profiling and offline test

### Entries
### 15 December 2026 — F1 GPU memory release and PROJ path (SPDD 0.2, problems 9 and 10)
- `config/env_guards.py`: `flush_gpu()` no longer takes a model; PROJ path forced to the conda environment's copy.
- `scripts/stage_models.py`: deletes its model before calling `flush_gpu()` (syntax checked; script not re-run).
- Verified: CRS calls succeed with the PostGIS `PROJ_LIB` set (they fail without the guard); GPU memory 1.29 GB loaded, 0.01 GB after cleanup.
- Shared file changed (DEV-R-07): Adhishree should pull.
- Committed and pushed (`7abe5d9`).

### 15 December 2026 — F2 Offline Prithvi loader (SPDD 0.2, problems 7 and 8)
- Added `src/engine/prithvi.py`: `load_prithvi`, `prepare_input`, `water_probability`.
- Verified with Hugging Face offline: strict weight load; inputs match terratorch normalisation (max difference 0.001); 2.02 GB peak at 256 px, batch 2.
- Sample image: water 47.0% against 45.4% from MNDWI, overlap (IoU) 0.93. This is agreement with an index, not accuracy against labels.
- The originally listed statistics gave IoU 0.92 on the same image, so their effect there was small.
- Open risk: the model was fine-tuned on top-of-atmosphere (L1C) images, we feed surface reflectance (L2A). Check on Chandrapur pixels at the AMD go/no-go test.
- Deviation DEV-R-04 done.
- **Pending:** commit, push, pull request (manual). **Next:** ingestion of Sentinel-2 composites.

---

### 15 December 2026 — I1 Sentinel-2 composites [Rochan]
- New `src/ingest/composite.py` and `scripts/run_ingest.py`; `config/thresholds.yaml` gains `min_clear_obs: 3` and `bad_scl_classes: [0, 1, 3, 8, 9, 10, 11]`.
- Method: scenes under 15% cloud, per-pixel cloud/shadow mask from SCL, minus 1000 DN (baseline 05.x), 0-1 reflectance, per-band median, written in 1024-pixel blocks.
- Bug found and fixed: scene footprints are on the assets (`proj:bbox`), not on the item, so the first version read scenes that did not touch a block and stalled. It now skips them (the code raises an error if a footprint is missing).
- Durgapur 5 km test (`docs/progress/06_composite_test.png`): live 29 scenes, 7-8 clear observations per pixel; baseline 20 scenes, 4-6; all values in [0, 1]; live and baseline medians agree (B03 0.078 / 0.079), so no offset bias; no tile seams or visible cloud. Water patches lose one scene as shadow, which is harmless.
- Full-area run started in the background (live, then baseline). Not yet verified.
- Handoff H2 (composites to everyone) is pending until the run passes `check_raster`.
- **Pending:** wait for the run; check outputs; commit (manual).

### 15 December 2026 — Module 1 (dust and green belt) code [Rochan]
- New `src/modules/spectral.py` (NDVI, NDRE, MNDWI, AWEI_sh, VNIR albedo, water mask; Module 2 reuses it), `src/modules/m1_dust_greenbelt.py` and `scripts/run_rasters.py`; `config/thresholds.yaml` gains `a_coal`, `a_soil`, `water_mndwi_min`, `bare_ndvi_max`, `veg_ndvi_min`, `greenbelt_ndvi_min`, `greenbelt_ndre_min` (all provisional).
- Rules as in SPDD 3.1 (Revision 2): water masked first; FCD is albedo-based and only on bare, non-water pixels under the albedo gate; green belt = NDVI >= 0.45 and NDRE >= 0.30; NDRE anomaly = NDRE minus the upwind control mean on vegetated pixels. WorldCover (cropland exclusion) is optional.
- Tested on the Durgapur 5 km window (`docs/progress/07_module1_test.png`): FCD is nodata on all water pixels; 2.5% of bare pixels have FCD above 0.5 (live) and 4.3% (baseline). Flagged pixels are small patches (rail sidings, a few dark pit ponds), not whole areas. FCD values are provisional until `a_coal` and `a_soil` are calibrated on real pixels. The test used a dense-forest patch as the control; the real run uses Adhishree's `upwind_forest_control` polygon.
- Not yet run on the full grid: needs the composites (run in progress). Not yet checked at the other four mines.
- **Pending:** full-grid run and contract checks, check at all five mines, commit (manual).

### 16 December 2026 — Composite builder made resumable; live composite done [Rochan]
- `src/ingest/composite.py`: per-read retries, an unreadable scene is skipped within a block, finished blocks are saved so a restart resumes, and temp files are closed before deletion (Windows file lock).
- Live composite (Nov-Dec 2026) built for the full area and passed the contract check. 100% of pixels, and 100% inside each of the five mine outlines, have at least 3 clear observations (median 8).
- Baseline composite (Nov-Dec 2024) built for the full area on 16 Dec 06:33 and passed the contract check. No nodata in a downsampled read; green band (B03) median 0.084 against 0.076 in the live composite.
- **Pending:** commit on `rochan/composite-resume` and pull request into `dev` (manual); Module 1 full-area run.

### 16 December 2026 — Q1 Module 1 on the full area [Rochan]
- Ran `python -m scripts.run_rasters m1` with no code or threshold changes (13 s). Six `m1_*` rasters written for 2026 and 2024, all pass `contracts.check_raster`.
- Value checks pass in both years: FCD within 0-1, no dust, green-belt or stress value on any water pixel, nodata matches the composites.
- Looked at all five mines in both years. Picture (2026): `docs/progress/08_module1_full_run.png`. All numbers below are uncalibrated; there is no measured accuracy.
- Looks right: large dark areas appear on visible coal yards southwest of Durgapur and northeast and east of Ghugus, in both years.
- Problem for Q3 (dust): pond and river edges are flagged as dark. 24% (2026) and 39% (2024) of pixels with FCD > 0.5 are within 30 m of detected water, which is under 2% of the area. At Padmapur inside the outline it is 98%, at Durgapur inside the outline 89% (2026).
- Problem for Q4 (green belt): the rule also flags crop fields. Flagged share of the whole area is 74.5% in 2024 and 52.1% in 2026, so the year-on-year change must not be reported as vegetation loss.
- Problem for Q2 (stress): the control circle is dense forest (94% with NDVI >= 0.6), but farmland scores as "stressed" against it. Median anomaly of vegetation within 500 m of the mines is -0.173, and more than 5 km from any mine -0.185 (2024: -0.145 and -0.113). The layer is not usable as a mine-stress signal as it is.
- For Q5 (outlines): the Lalpeth outline includes a southern rectangle that is village and farmland, and the northern Bhatadi box is mostly fields and scrub.
- No deviations.
- **Pending:** send rasters over Drive (H4a); commit on `rochan/m1-full-run` (manual).

### 16 December 2026 — WorldCover 2021 on the common grid [Rochan]
- New `src/ingest/worldcover.py`; `scripts/run_ingest.py` gains a `worldcover` option. Output `data/raw_stac/worldcover_2021.tif` (one ESA tile, 8 s), passes `contracts.check_raster`.
- Whole area: cropland 52.5%, trees 24.8%, grassland 13.1%, built-up 3.1%, shrubland 2.7%, bare 2.5%, water 1.5%.
- Alignment check: the control forest circle is 94.0% trees in WorldCover.
- Supports the Q4 diagnosis: of the pixels the current green-belt rule flags, 47% (2026) and 56% (2024) are WorldCover cropland. Of WorldCover tree pixels, 88.0% (2026) and 93.2% (2024) pass the rule.
- Module 1 does not use it yet; its rasters are unchanged. No deviations.
- **Pending:** commit (manual). **Next:** water-edge fix for the dust map.

### 16 December 2026 — Q3 (part): water-edge fix for the dust map [Rochan]
- `m1_dust_greenbelt.py` gives no FCD within 20 m of water in either year; new `water_buffer_m: 20` in `thresholds.yaml`. Deviation DEV-R-08.
- Distance chosen by comparing 0, 10, 20 and 30 m (`docs/progress/09_water_edge_fix.png`). At 20 m, dark area (FCD > 0.5, 2026) inside the Padmapur outline goes 3.8 to 0.1 ha and inside Durgapur 10.7 to 1.4 ha, while the large coal yards near Durgapur (47.5 ha) and Ghugus (30 ha) are unchanged. 30 m adds almost nothing.
- Whole area: dark area 1335 to 996 ha (2026), 646 to 393 ha (2024).
- Rerun on both years: contract and value checks pass; green-belt and stress rasters are byte-identical to before.
- Still open for Q3: `a_coal` / `a_soil` are uncalibrated; shadows, ash pond and dark soil not checked. No measured accuracy.
- **Pending:** commit (manual). **Next:** green belt restricted to trees (Q4).

### 16 December 2026 — Q4: green belt restricted to trees [Rochan]
- `m1_dust_greenbelt.py`: a pixel is green belt only if it passes the NDVI/NDRE rule and is trees in WorldCover 2021. If WorldCover is missing the run logs it and continues without the restriction. Deviation DEV-R-09.
- Whole area: 52.1% to 21.9% (2026), 74.5% to 23.1% (2024). The gap between the years goes from 22.4 points to 1.2.
- Looked at Bhatadi, Durgapur and Lalpeth before and after (`docs/progress/10_greenbelt_fix.png`): fields drop out, forest and riverside trees stay.
- Rerun on both years: contract and value checks pass; dust and stress rasters are byte-identical to before.
- Limits: WorldCover is from 2021, so newer plantations are missed, and vegetated dumps it calls grass or shrub do not count (Padmapur outline drops from 13.8% to 0.3%). NDVI/NDRE thresholds were not retuned. No measured accuracy.
- **Pending:** commit (manual). **Next:** stress layer, trees against trees (Q2).

### 16 December 2026 — Q2: stress layer test, trees against trees [Rochan]
- Read-only test, no code or raster changes. Median NDRE of WorldCover tree pixels within 500 m of each mine, ranked against the same-shaped ring at 300 random locations more than 5 km from any mine. Pass mark fixed beforehand: lowest 5% in both years.
- Durgapur, Bhatadi, Lalpeth, Padmapur: no signal. Ghugus: NDRE 0.350 in 2026 (lowest 1%) and 0.427 in 2024 (lowest 3%), against 0.447 and 0.486 for trees far from any mine.
- Not evidence of cause: Ghugus also has a town and heavy industry next to it.
- Approved and implemented the same day, see the next entry.

### 16 December 2026 — Stress layer changed, Lalpeth outline fixed, bank-ochre dropped [Rochan]
- `m1_ndre_anomaly` is now tree pixels only, minus the median NDRE of trees more than 5 km from any mine (0.449 in 2026, 0.487 in 2024). DEV-R-10. Median within 500 m, 2026: Durgapur -0.019, Bhatadi +0.028, Lalpeth +0.015, Padmapur +0.008, Ghugus -0.098.
- Rerun on both years: contract and value checks pass; dust and green-belt rasters are byte-identical. Placebo test repeated with the new Lalpeth outline: same result, only Ghugus passes.
- Lalpeth outline is now the pit only (340 to 119 ha). Lalpeth buffers, both Lalpeth reaches and the ROI rebuilt offline; checked that the other four mines and all other layers are unchanged. DEV-S-17. The two GeoPackages and `aoi_mines.yaml` go to Adhishree to commit.
- Bank-ochre indicator dropped from the MVP (DEV-S-16). The rest of Module 2 is unchanged.
- Diagrams regenerated for the new Module 1 rules.
- **Pending:** commit, Drive upload and message to Adhishree (manual). **Next:** Module 2.

### 16 December 2026 — Final Module 1 picture [Rochan]
- `docs/progress/11_module1_final.png`: all five mines with the current dust, green-belt and tree-health maps. Replaces 08.
- Robustness check for the Ghugus result: with only still-green tree pixels (NDVI >= 0.45), Ghugus is still lowest (0% in 2026, 1% in 2024) and no other mine passes. Land cleared since 2021 does not explain it.

### 16 December 2026 — Padmapur outline is a flooding pit [Rochan]
- Read-only check for Q5. Water inside the Padmapur outline: 26% in Nov-Dec 2024, 37% in Nov-Dec 2026 (WorldCover 2021: 5%). Consistent with a mothballed pit filling up. Identity still unconfirmed; to be checked by Bhavna.

### 16 December 2026 — Module 1 verified before handoff [Rochan]
- Rerun from scratch reproduces all six rasters byte for byte; contract, value and fix-specific checks pass; handoff zips match the current files.
- Still open: a_coal / a_soil calibration and remaining dust false-positive checks (Q3), measured accuracy (Q9), run_manifest.json.

### 16 Dec 2026: chatbot agent and Module 5 added to the plan (Rochan)
- Added a third optional agent (Q&A chatbot) to SPDD 0.12, PLAN.md and the architecture and pipeline diagrams. Deviation DEV-S-18. Not built.
- Added Module 5 (coal-dust impact on solar panels) as future scope in SPDD 0.13 and PLAN.md. Not in the diagrams. Not built.

### 16 Dec 2026: 2024 vs 2026 comparison picture, Module 6 as future scope (Rochan)
- New picture `docs/progress/12_change_2024_2026.png`: green belt kept / lost / new at all five mines. Share of 2024-green trees no longer green: Ghugus 29%, Durgapur 11%, Lalpeth 9%, Padmapur 6%, Bhatadi 6%, against 6% for trees more than 5 km from any mine. Not validated, cause not established.
- Farmland class and vegetation impact added as future scope Module 6 (SPDD 0.14, PLAN.md). Not built, not in the diagrams.

### 16 Dec 2026: soil contamination added to future Module 6 (Rochan, proposal by Adhishree)
- Module 6 is now soil contamination plus farmland and vegetation impact (SPDD 0.14, PLAN.md). Future scope only: not built, not in the diagrams.

### 16 Dec 2026: Module 2 built and run on both years (Rochan)
- New `src/modules/m2_water.py`; `python -m scripts.run_rasters m2`. 8 rasters, all pass the contract check, rerun is byte-identical. Handoff: `data/outputs/handoff_16dec/3_module2_rasters.zip`.
- Rivers: no iron-ratio shift across Ghugus, Bhatadi or Padmapur in either year. Durgapur and Lalpeth cannot be compared until two reach polygons are moved onto water (Adhishree).
- Pit water: the reddest pool inside Durgapur had a higher iron ratio and was muddier than every lake more than 5 km from any mine, in both years (94 and 86 lakes). Cause not established, needs a water sample.
- Pictures `13_module2_water.png` and `14_durgapur_red_water.png`. Deviations DEV-R-11, DEV-R-12. SPDD 3.2 Revision 4.
- Still open: Prithvi on our imagery (Q8), accuracy on labelled points (Q9), hue sensor correction.

### 16 Dec 2026: live analysis added to the plan (Rochan)
- Planned an Analyse button: run vegetation, tree change, dust or water on a mine or a drawn box. SPDD 0.12a, PLAN.md, DEV-S-19, diagrams 01-03 updated. Not built yet.

### 16 Dec 2026: Module 2 pool screening (Rochan)
- New `src/modules/m2_pools.py`; `python -m scripts.run_rasters pools`. Output `data/outputs/m2_water_pools.geojson`.
- Flagged: 2 of 11 water bodies at the mines in 2024 (Durgapur, Bhatadi), 1 of 8 in 2026 (Durgapur); 3 of 86 and 3 of 94 lakes far from mines. Bhatadi is a weak case (pale green, borderline).
- Checks: values recomputed from raw bands match exactly; Durgapur is flagged in all 28 of 32 setting combinations where its pool is large enough to be tested. Cause not established.
- Pictures `15_water_pool_screening.png`, `16_flagged_pools_photos.png`. DEV-R-13.

### 16 Dec 2026: water change 2024 to 2026 (Rochan)
- Compared the two water maps per mine (outline + 300 m). Padmapur +40% (26 to 37 ha) while water more than 5 km from any mine fell 11%. Durgapur +4%, Ghugus -10%, Bhatadi -45% (from 10 ha), Lalpeth +1 ha.
- Checks: identical when recomputed from raw bands; Padmapur is +37% to +44% across three water thresholds. Cause not established.
- Picture `17_water_change_2024_2026.png`; Technical_details 10.12.

### 16 Dec 2026: Bhavna's research checked (Rochan)
- TATR boundary: verified. Our KML is the file linked from chanda.nic.in (same file id).
- Padmapur and Lalpeth: not confirmed. The Padmapur point is inside our Durgapur outline; the Lalpeth box is 80% farmland (`docs/progress/20_lalpeth_which_pit.png`). Outlines unchanged.
- MPCB notice B-2501140004: **verified**. The first copy of the PDF had no links; the second has the direct MPCB download, which I opened and read (pH 2-3 into Motghat Nalla). Saved as `docs/research/mpcb_notice_2025-01-14.pdf`.
- Lalpeth Google Maps plus code in the research decodes to 19.9277, 79.3121, 0.9 km from our pit. Consistent, not proof.
- Ghugus: research says the Wardha is ~3 km east; our mapped river line is 0.14 km from the pit outline. To recheck before it goes on a slide.

### 16 Dec 2026: unused vision model removed (Rochan)
- Removed an unused feature-only vision model from the requirements, `stage_models.py`, docs and diagrams. No pipeline code used it, so no results change.

### 16 Dec 2026: Reasoning agent added to the plan (Rochan)
- Agentic layer: new Reasoning agent ("what else could explain this?") split out from the verifier, plus a self-correcting loop routed by rejection reason (DEV-S-20). Designed, not built.
- SPDD, PLAN, DEVIATIONS, Technical_details and diagrams updated.

### 16 Dec 2026: live Analyse function (Rochan)
- New `src/analyse.py`: `analyse(mine_id, kind)` returns a map PNG and the numbers. Kinds: vegetation, tree_change, coal_dust, water.
- Computed on the spot with the Module 1 and 2 functions. All 20 combinations run in 0.3-1.4 s and match the saved rasters on every pixel (0 differences). Writes nothing.
- Dashboard snippet tested in Streamlit's test runner with outbound connections blocked. Picture: `docs/progress/21_analyse_function.png`.
- Pending: Adhishree adds the button. Drawn-box version not started (optional).

### 16 Dec 2026: Bhavna's second research document checked (Rochan)
- Ghugus river: resolved, the Wardha is adjacent. 50 m embankment confirmed in WCL's June 2026 compliance report (saved in `docs/research/`).
- Same report: Ghugus coal is exhausted and there is no mining activity. Our data says active; Adhishree to change the status.
- Padmapur pin falls inside our outline, but it was taken from our own picture and OSM way, so it is not an independent confirmation. Label stays "unconfirmed".
- References list still mostly links to homepages; needs the deep links.

### 16 Dec 2026: Prithvi on our images (Rochan, Q8)
- New `scripts/run_prithvi.py`. Ran Prithvi on the 2026 composite at all 5 mines and compared with `m2_water.tif`: overlap 73%; 92% of Prithvi's water is also ours; Prithvi finds 77% of ours. Per mine 38% (Lalpeth) to 94% (Padmapur).
- Prithvi misses parts of dark deep lakes; our formula misses some narrow river. Picture: `docs/progress/22_prithvi_vs_our_water.png`.
- Agreement between two methods, not accuracy. No map or score changed.

### 16 Dec 2026: accuracy labelling tool (Rochan, Q9)
- New `scripts/validate_accuracy.py`: `label` opens a blind labelling page for 200 stratified random points, `score` computes precision, recall and area-weighted accuracy.
- Tested end to end in a temporary folder. Labelling not done yet, so there is no accuracy number yet.

### 16 Dec 2026: accuracy measured (Rochan, Q9)
- 200 points labelled blind, 181 usable. Right when flagged: water 98% (89-100), healthy trees 100% (93-100), coal 73% (58-84). Area-weighted overall 62%, mainly because we miss trees.
- Answers in `chandrapur-mine-compliance/data/validation/`; details in Technical_details section 13.

### 16 Dec 2026: picture of the zones and scores (Rochan)
- Added `docs/progress/23_adhishree_zones_and_scores.png` from Adhishree's zones and scoring code, for explaining their part.

### 16 Dec 2026: coal dust calibration and false-alarm check (Rochan)
- 12 largest dust detections checked against the photo: all real coal. Bare farmland away from coal: 0.63% flagged (2026), 0.38% (2024).
- Measured end members on our composite; kept the existing a_coal / a_soil (better precision). No rasters or scores changed.
- Found that the 2026 composite is ~10% darker than 2024, so dust change between years is not reported (DEV-R-14). Fly-ash test inconclusive.
- Pictures `18_dust_audit.png`, `19_dust_false_alarms.png`.

## Adhishree

- [x] Stage 0: review and agree the interface contract
- [ ] Trace mine outlines and water reaches
- [ ] Official TATR ESZ KML; redraw ash bund
- [x] Mock rasters
- [ ] Zonal statistics, score, Monte Carlo
- [ ] Dashboard: map, scorecard, GeoJSON and PDF download buttons
- [ ] Sanity check of the scores

### Entries
_None yet._

### 15 December 2026 — Stage 0 contract confirmation and H1 mock outputs [Adhishree]
- Confirmed contracts.RESULT_COLUMNS (22 columns) and config/scoring.yaml.
- Added scripts/make_mock_outputs.py and generated data/outputs/compliance_scores.geojson, data/outputs/compliance_scores.csv (5 mines, including insufficient data cases and empty MC fields for Bhavna), and 9 verified mock module rasters in data/outputs/rasters/.
- Shared compliance_scores files with Bhavna via team chat (Handoff H1).
- **Next:** fix water reaches + Durgapur outfall polygon and stage official TATR ESZ KML (Handoff H4).

### 15 December 2026 — Mine outlines fixed [Rochan, on Adhishree's files]
- `scripts/fetch_osm_mine_polygons.py` fetched five OSM outlines (`overpass.openstreetmap.fr`; the working User-Agent is `chandrapur-mine-compliance-check/0.1`).
- `src/vectors/build_vectors.py`: uses the outlines instead of circles/boxes (no quarry merge on them), working Overpass servers, new columns `outline_source` and `outline_confidence` in `zone_a_mines`.
- `config/aoi_mines.yaml`: corrected coordinates and `outline:` blocks.
- Rebuilt `chandrapur_zones.gpkg` (not committed; Adhishree commits it). Checked: no overlaps between mines, all nine layers and contract columns present, ash bund overlaps no mine. Mapped area: Durgapur 1156 ha, Bhatadi 993 (OSM pit plus clearance box), Lalpeth 340, Padmapur 101, Ghugus 350.
- Still open (Adhishree): river reaches (not re-measured; they are still 30 m buffers of river lines), official TATR KML (placeholder still covers 92% of Padmapur, 6% of Durgapur), Padmapur and Lalpeth identity, Bhatadi lease shape. Progress pictures 02 and 04 not regenerated.
- Deviations: DEV-A-05 to DEV-A-07 done.
- **Pending:** commit and push (manual); tell Adhishree.

### 16 December 2026 — Real Module 1 Zonal Stats, Compliance Scoring, Monte Carlo & Dashboard [Adhishree]
- Built src/fusion/zonal_stats.py, src/fusion/compliance.py, and scripts/run_compliance.py aligned with contracts.py and DEV-S-16 (bank-ochre dropped; green-belt evaluated inside the 500 m peripheral buffer zone_b_air_500m against the 33% norm; m1_ndre_anomaly aggregated via median over zone_b_air_500m).
- Executed on real 2024/2026 Module 1 rasters (--m1-only, water_status = "insufficient data" until Module 2 arrives at 21:00) with 2,000-trial Monte Carlo 90% confidence intervals (compliance_scores.csv & compliance_scores.geojson): ghugus_oc (35.2, [28.3, 41.5]), bhatadi_oc (24.9, [17.9, 31.2]), padmapur_oc (24.0, [17.1, 30.3]), durgapur_oc (12.6, [5.7, 19.0]), hindustan_lalpeth_oc (0.0, [0.0, 6.3]).
- Built the offline-capable Streamlit dashboard (app/streamlit_app.py, app/map_view.py, app/scorecard.py) with interactive Folium layers, local raster PNG overlays, five-mine ranked scorecard, provisional triage disclaimer, and GeoJSON/PDF download buttons.

## Bhavna

### Checklist
- [x] MPCB notice check
- [x] TATR boundary source
- [ ] Notes on the five mines, references
- [ ] Slides, demo script and video, judge Q&A sheet
- [ ] README

### Entries
(Bhavna adds entries here.)

### 17 Dec 2026: second accuracy round and coal small-patch filter (Rochan, Q9)
- Labelled a second, fresh set of 200 points (50 each of water, coal, trees, none; none within 5 px of the first set). Right when flagged: water 96% (87-99), healthy trees 100% (93-100), coal 81% (68-90), none 60%. Area-weighted overall 71% (62% in round 1). We still miss trees: 15 of 42 "none" points were trees.
- Coal small-patch filter: patches under 25 px (0.25 ha, touching sides or corners) are dropped. Round 1 (the points used to pick 25 px): coal 73% to 82%. Fresh round 2: 81% to 86%, 36 of 39 real coal points kept. Pooled: 77% to 84%, 68 of 71 kept. The gain is small and the ranges overlap, so we quote "about 8 in 10", not 86%. Decision (Rochan): keep the filter.
- Code: new `dust_mask()` in `src/analyse.py` (`DUST_MIN_PATCH_PX = 25`), used by the Analyse coal view. `scripts/validate_accuracy.py` has new `label-fresh` and `score-fresh` commands and a shared point-drawing function (checked: it regenerates the round 1 points byte for byte). Saved rasters (`m1_fcd.tif`) are unchanged: the filter is applied when the mask is built.
- Not applied yet: Adhishree's scorecard and dashboard still count dust without the filter. To tell Adhishree: use `src.analyse.dust_mask(fcd)` when counting dust hectares (with the 0.5 threshold).
- Files: `data/validation/fresh_points.csv`, `fresh_labels.csv`. Details in Technical_details section 13.
- Moved Bhavna's/our two KMZ exports to `chandrapur-mine-compliance/data/vectors/source_kmz/` (Lalpeth.kmz, Padmapur.kmz). Both are OpenStreetMap exports, the same source as our outlines: Lalpeth is the same way with a larger extent (145 ha against our 119 ha, tagged "update extent"); Padmapur is the same way, 109 ha against 101 ha. Not official boundaries, so both outlines stay "unconfirmed" and the layer is unchanged.
