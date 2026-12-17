# Deviations and Additions

Everything that differs from the original plan (`SPDD_v1_original_backup.md`): changes, drops, added features and new issues that force a change of approach.

**How to use:** add a row in your own section before or when you make the change. IDs: `DEV-S-nn` (shared), `DEV-R-nn`, `DEV-A-nn`. Status is `Planned`, `Done` or `Rejected`. A change to a shared file or to the interface contract needs both members to agree.

## Shared

| ID | Date | Original plan | New approach | Reason | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| DEV-S-01 | 2026-12-15 | One builder, hour-by-hour plan | Two members with file ownership and a file-based interface contract | Group project; avoid merge conflicts | Done (documented) |
| DEV-S-02 | 2026-12-15 | Thresholds, mines and weights in `aoi_mines.yaml` | Split into `aoi_mines.yaml`, `thresholds.yaml`, `scoring.yaml` | One owner per file | Done |
| DEV-S-03 | 2026-12-15 | `build_vectors.py` in `src/ingest/` | Move to `src/vectors/` | Ingestion and vectors have different owners | Done |
| DEV-S-04 | 2026-12-15 | Stages run on an hour-by-hour schedule | One step at a time, explained and approved before implementation; git commands run manually | Team working rule (SPDD 0.7) | Done |
| DEV-S-05 | 2026-12-15 | One `requirements.txt` | `requirements.txt` (common) plus `requirements-ml.txt` (includes the common file) | Adhishree can install without PyTorch and model libraries | Done |
| DEV-S-06 | 2026-12-15 | Progress shown in text only | Progress pictures in `docs/progress/` (study area, per-mine layers and water mask, model check, outline verification) | Rochan wants visual progress | Done |
| DEV-S-07 | 2026-12-15 | Foundation-model land-cover and mine-feature masks | Dropped from MVP claims; Prithvi water shown as a separate `ai_*.tif` layer next to the spectral mask, never merged; scoring works without AI | Would need a trained classifier; Adhishree's hybrid suggestion (SPDD 0.9) | Done (SPDD) |
| DEV-S-08 | 2026-12-15 | Bank-ochre rule `-0.35 < MNDWI <= 0.15`, `NDVI < 0.25`, `B11/B8A > 1.4` as written | Rule needs a 30 m water/outfall gate, `B4/B2`, and calibration; shown as an unvalidated indicator beside the water result; no AMD override | Test on 5 sites: 0-0.4% of flagged pixels near water (`docs/progress/05_bank_ochre_test.png`) | Done (SPDD); raster not built |
| DEV-S-09 | 2026-12-15 | Dashboard Tabs 1 (map) and 2 (scorecard) separate | One combined tab, map on top, scorecard below, linked by `mine_id` | Adhishree's suggestion; UI only | Done (SPDD) |
| DEV-S-10 | 2026-12-15 | Two-person split (Adhishree owns dashboard, PDF, Monte Carlo; Rochan owns WorldCover/DEM, profiling) | Three-person split with Bhavna (SPDD 0.3, 0.4, 0.10); `contracts.py` gains `slope_deg` and the proposed results columns | Bhavna joined; work taken from both sides | Done |
| DEV-S-11 | 2026-12-15 | Merge personal branches straight into `main` | `main` (stable, Rochan merges) + `dev` (integration) + personal branches; verification gate before `dev` goes to `main` (SPDD 0.11) | Rochan wants every merge into `main` verified | Done |
| DEV-S-12 | 2026-12-15 | DEV-S-10 task split (WorldCover/DEM/profiling, Monte Carlo, map with Bhavna) | WorldCover, DEM, slope, profiling back to Rochan; Monte Carlo, dashboard page and map to Adhishree; Bhavna keeps scorecard, PDF/GeoJSON, checks and demo materials | Task list rebalanced after review (SPDD 0.3, 0.10) | Done (docs) |
| DEV-S-13 | 2026-12-16 | DEV-S-12 task split (Bhavna owns scorecard, PDF/GeoJSON, offline test) | Scorecard and GeoJSON/PDF download buttons to Adhishree; PDF report and offline test to Rochan; Bhavna owns research and documentation | Code ownership consolidated for the final day (SPDD 0.3, 0.4, 0.10) | Done (docs) |
| DEV-S-14 | 2026-12-16 | No LLM or agent component in the MVP | Optional agentic layer after scoring: investigator and verifier agents with a plain-Python orchestrator, writing inspection briefs (SPDD 0.12) | Adds explanation and demo value; isolated so the base system is unchanged without it | Planned, only if time permits |
| DEV-S-15 | 2026-12-16 | Deadline 16 Dec night, code freeze 16 Dec 18:00 | Prototype presentation 17 Dec 16:00, code freeze 17 Dec 12:00; quality items Q1-Q9 scheduled before new features | Deadline moved by a day (`PLAN.md`) | Done (docs) |
| DEV-S-16 | 2026-12-16 | Bank-ochre kept as an unvalidated indicator, 20% of the water score (DEV-S-08) | Dropped from the MVP: no raster, no display, not scored. `bank_ochre_frac` stays as an empty column. Adhishree reweights `S2` over the two remaining terms | It failed its test and there is no time to fix and calibrate it before the freeze | Done (score built without it, PR 19) |
| DEV-S-17 | 2026-12-16 | Lalpeth outline = OSM pit plus clearance-document box (DEV-A-05) | Pit only, 340 to 119 ha; Lalpeth buffers, reaches and the ROI rebuilt, other mines unchanged | The box covers a village and farmland. Done by Rochan in Adhishree's files; Adhishree commits the GeoPackages | Done (merged in PR 19) |
| DEV-S-18 | 2026-12-16 | Agentic layer has two agents; a chatbot over the results was rejected (on stage it could say anything) | Third optional agent: a Q&A chatbot for questions about one mine, on the same read-only tools, with a code check that every number comes from a tool result. Online only, off in the offline demo. Built last or not at all | Lets a user ask things like vegetation change at a mine since 2024; the restrictions address the original objection | Planned |
| DEV-S-19 | 2026-12-16 | Dashboard only displays precomputed files and computes nothing | Add an Analyse action: Module 1 and 2 analyses run live on a selected mine, then on a drawn box up to 10 km, from the composites on disk. Precomputed views and scores unchanged. Function: Rochan, button: Adhishree | A live run is a much stronger demo than saved maps. Hidden if not working by 17 Dec 10:00 | Function done 16 Dec (`src/analyse.py`, 5 mines x 4 analyses). Button pending (Adhishree) |
| DEV-S-20 | 2026-12-16 | Agentic layer: verifier does all checking and a rejected draft is retried once, blind | Fourth optional agent, a Reasoning agent, takes over "what else could explain this?" from the verifier. Rejections carry a reason and the orchestrator routes on it (rewrite, more evidence, soften, drop). Two rounds maximum (SPDD 0.12) | One agent doing fact checks and causal reasoning is overloaded and tends to pass a claim because its numbers are right, e.g. the dust rise that was really a darker image | Planned, only if time permits |
| DEV-S-22 | 2026-12-17 | Tree stress is measured on all tree pixels in the 500 m ring | **Proposed, not in use:** measure it only on trees that still pass the green belt | A stressed tree is counted twice (it leaves the green belt and lowers the stress median). Tested on the real inputs: Ghugus 18.1 to 16.6, Durgapur 6.6 to 5.8, the other three unchanged, same ranking. Needs a one-line change in `zonal_stats.py` (Adhishree) | Proposed. If adopted, update everything in Technical_details section 24.10 |

## Rochan

| ID | Date | Original plan | New approach | Reason | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| DEV-R-01 | 2026-12-15 | FCD from ECDI endmembers | FCD from VNIR albedo | Negative denominator with the SPDD's own values | Done |
| DEV-R-02 | 2026-12-15 | Dust gate on NDVI and albedo | Mask water first | Water passed the gate (88% of gated pixels at Padmapur) | Done |
| DEV-R-03 | 2026-12-15 | AWEI_sh with B11+B12 and B8 swapped in | Standard AWEI_sh | Formula error | Done |
| DEV-R-04 | 2026-12-15 | Prithvi with HLS base statistics | Checkpoint's Sen1Floods11 statistics, `backbone_pretrained=False` | Wrong inputs; offline load failed | Done |
| DEV-R-05 | 2026-12-15 | `TSS_proxy` output | Removed | Nearly constant | Done |
| DEV-R-06 | 2026-12-15 | Clay semantic masks in Module 1 | Indices plus WorldCover; Clay dropped | No classification head; Clay not staged | Done (dropped) |
| DEV-R-07 | 2026-12-15 | `flush_gpu(model)` in shared `env_guards.py` | `flush_gpu()` with no argument; callers `del` their own reference first. `env_guards` also sets `PROJ_DATA`/`PROJ_LIB` | Old form freed nothing; a PostGIS path broke CRS calls | Done |

| DEV-R-08 | 2026-12-16 | Dust scored on all bare pixels that are not water (SPDD 3.1) | Also no dust score within 20 m of water in either epoch (`water_buffer_m`) | Shoreline pixels are dark mixes of water and bank: 24% (2026) of dark pixels were within 30 m of water. Trade-off: real coal right on a bank is not counted | Done |

| DEV-R-09 | 2026-12-16 | Green belt = NDVI and NDRE thresholds on any non-water pixel (SPDD 3.1) | Also requires the pixel to be trees in ESA WorldCover 2021 | 47% (2026) and 56% (2024) of flagged pixels were cropland. Trade-off: plantations since 2021 and dumps mapped as grass or shrub do not count | Done |
| DEV-R-10 | 2026-12-16 | NDRE anomaly = NDRE of any vegetated pixel minus the mean of the upwind forest control | NDRE of tree pixels (WorldCover, 1-pixel edge removed) minus the median NDRE of trees more than 5 km from any mine, per year. `upwind_forest_control` is no longer used by Module 1 | Against dense forest, ordinary farmland scored as stressed and mines could not be told apart. Trees against trees separates Ghugus in both years (placebo test) | Done |
| DEV-R-11 | 2026-12-16 | Hue angle with the published sensor polynomial correction (Pitarch et al. 2021) | Uncorrected hue angle, with R400 = B02 and R710 = B05 | The correction coefficients are not in the project and were not guessed. Angles compare water bodies with each other; the 65-degree threshold is not directly valid | Done |
| DEV-R-12 | 2026-12-16 | AMD triage on river reaches: p90/p10 statistics and fixed alert thresholds | Reach statistics as medians; pit water compared with lakes more than 5 km from any mine | Rivers show no iron-ratio shift (change 0.00 to +0.01 where measurable, threshold +1.0). Bank pixels are mixed with soil and dominate percentiles. Red-brown pit water at Durgapur separates in both years | Done (medians used in the score, PR 19) |
| DEV-R-13 | 2026-12-16 | No per-water-body output; AMD triage only through reaches and fixed thresholds | New screening step `m2_pools`: flag water bodies (1 ha or more) that are above the 95th percentile of far-away lakes in both iron ratio and NDTI. Writes `m2_water_pools.geojson` for dashboard pins; not part of the score | Pit water is where the signal is and the reach comparison cannot see it. About 3% of far-away lakes are flagged; Durgapur is flagged in both years | Done |
| DEV-R-14 | 2026-12-16 | `a_coal` / `a_soil` to be replaced by values measured on our composites; dust compared between 2024 and 2026 | Measured, but the existing values are kept. No dust change between years is reported | Measured values catch 96% vs 89% of confirmed coal but flag 2.29% vs 0.63% of clean bare farmland. The 2026 composite is about 10% darker, which alone inflates the apparent increase from +60% to +153% | Done |
| DEV-R-15 | 2026-12-17 | Analyse pictures draw the mine outline only | The land views also draw the 500 m ring and the water view the upstream and downstream river stretches; a fifth view, `zones`, shows everything the score measures with the scorecard's own numbers | The pictures hid the zones the score uses: the mine squares hold only 10-60% of the river stretches | Done 17 Dec |
| DEV-R-16 | 2026-12-17 | PDF report: one page per mine | Two pages per mine (page 2: the zones and every step of the score arithmetic), and three explanation posters in `docs/posters/` | To show exactly how each score is made, and to explain both modules | Done 17 Dec
| DEV-R-17 | 2026-12-17 | Report, posters, Analyse and `score_explain.py` followed the old score (water = 62.5% iron + 37.5% hue; cut-offs 40/70) | Updated to Adhishree's PR #23: water score is the iron term alone, hue measured and shown but not scored, cut-offs 50/80, status "coal exhausted" for Ghugus; scorecard re-run on this laptop (Ghugus 17.6, Padmapur 14.2, Bhatadi 12.4, Durgapur 6.7, Lalpeth 2.5, all Low) | Keeps every picture and table equal to `compliance.py` (`score_explain.check` passes) | Done |
| DEV-R-18 | 2026-12-17 | The dashboard only reads saved results; scores and the PDF are made from the command line | `app/actions.py` gives the dashboard two buttons that run the same scripts (Refresh scores, Generate inspection report) as separate processes | A fresh laptop has no scores file (it is gitignored), and a manager should not need a terminal. Rasters stay pre-built: too slow and risky for a button | Built, tested headlessly; waiting for Adhishree to wire it into `streamlit_app.py` |

## Adhishree

| ID | Date | Original plan | New approach | Reason | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| DEV-A-01 | 2026-12-15 | Mine polygons from OSM and Maus v2 | Traced from Sentinel-2 true colour, replacing circles/boxes | Overpass failed; placeholders overlap | Superseded by DEV-A-05 |
| DEV-A-02 | 2026-12-15 | 30 m buffered HydroRIVERS reaches | Traced water polygons | Reaches held 0-3% water | Done 16 Dec (PR 19) |
| DEV-A-03 | 2026-12-15 | Upstream/downstream deltas inside Module 2 | Computed in fusion from Module 2 rasters | Clean ownership boundary | Done 16 Dec (PR 19) |
| DEV-A-04 | 2026-12-15 | Example score table with TATR override in MVP | Marked illustrative; only AMD override in MVP | Module 4 is inactive in MVP | Done (documented) |
| DEV-A-05 | 2026-12-15 | Trace mine polygons from scratch (DEV-A-01) | Start from OpenStreetMap polygons, checked on imagery (`docs/outline_verification.md`), and correct or trace only where missing | Polygons found for all five areas; placeholders are 2+ km off for four mines | Done 15 Dec (rebuilt by Rochan on `rochan/fix-mine-outlines`; Adhishree to review) |
| DEV-A-06 | 2026-12-15 | Overpass servers in `build_vectors.py` | Use `overpass.openstreetmap.fr` and `maps.mail.ru`; the old servers fail | Tested 15 Dec 2026 | Done 15 Dec (rebuilt by Rochan on `rochan/fix-mine-outlines`; Adhishree to review) |
| DEV-A-07 | 2026-12-15 | Mine locations from Global Energy Monitor points and clearance bounds | Corrected locations for Durgapur, Bhatadi (pit) and Ghugus; Padmapur and Lalpeth unconfirmed | See `docs/outline_verification.md` | Done 15 Dec (rebuilt by Rochan on `rochan/fix-mine-outlines`; Adhishree to review) |

## Bhavna

| ID | Date | Original plan | What changed | Reason | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
