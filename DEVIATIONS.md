# Deviations and Additions

Everything that differs from the original plan (`SPDD_v1_original_backup.md`): changes, drops, added features and new issues that force a change of approach.

**How to use:** add a row in your own section before or when you make the change. IDs: `DEV-S-nn` (shared), `DEV-M1-nn`, `DEV-M2-nn`. Status is `Planned`, `Done` or `Rejected`. A change to a shared file or to the interface contract needs both members to agree.

## Shared

| ID | Date | Original plan | New approach | Reason | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| DEV-S-01 | 2026-12-15 | One builder, hour-by-hour plan | Two members with file ownership and a file-based interface contract | Group project; avoid merge conflicts | Done (documented) |
| DEV-S-02 | 2026-12-15 | Thresholds, mines and weights in `aoi_mines.yaml` | Split into `aoi_mines.yaml`, `thresholds.yaml`, `scoring.yaml` | One owner per file | Planned |
| DEV-S-03 | 2026-12-15 | `build_vectors.py` in `src/ingest/` | Move to `src/vectors/` | Ingestion and vectors have different owners | Planned |
| DEV-S-04 | 2026-12-15 | Stages run on an hour-by-hour schedule | One step at a time, explained and approved before implementation; git commands run manually | Team working rule (SPDD 0.7) | Done |
| DEV-S-05 | 2026-12-15 | One `requirements.txt` | `requirements.txt` (common) plus `requirements-ml.txt` (includes the common file) | Member 2 can install without PyTorch and model libraries | Done |

## Member 1

| ID | Date | Original plan | New approach | Reason | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| DEV-M1-01 | 2026-12-15 | FCD from ECDI endmembers | FCD from VNIR albedo | Negative denominator with the SPDD's own values | Planned |
| DEV-M1-02 | 2026-12-15 | Dust gate on NDVI and albedo | Mask water first | Water passed the gate (88% of gated pixels at Padmapur) | Planned |
| DEV-M1-03 | 2026-12-15 | AWEI_sh with B11+B12 and B8 swapped in | Standard AWEI_sh | Formula error | Planned |
| DEV-M1-04 | 2026-12-15 | Prithvi with HLS base statistics | Checkpoint's Sen1Floods11 statistics, `backbone_pretrained=False` | Wrong inputs; offline load failed | Planned |
| DEV-M1-05 | 2026-12-15 | `TSS_proxy` output | Removed | Nearly constant | Planned |
| DEV-M1-06 | 2026-12-15 | Satlas and Clay semantic masks in Module 1 | Indices plus WorldCover; Satlas optional; Clay dropped | No classification head; Clay not staged | Planned |

## Member 2

| ID | Date | Original plan | New approach | Reason | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| DEV-M2-01 | 2026-12-15 | Mine polygons from OSM and Maus v2 | Traced from Sentinel-2 true colour, replacing circles/boxes | Overpass failed; placeholders overlap | Planned |
| DEV-M2-02 | 2026-12-15 | 30 m buffered HydroRIVERS reaches | Traced water polygons | Reaches held 0-3% water | Planned |
| DEV-M2-03 | 2026-12-15 | Upstream/downstream deltas inside Module 2 | Computed in fusion from Module 2 rasters | Clean ownership boundary | Planned |
| DEV-M2-04 | 2026-12-15 | Example score table with TATR override in MVP | Marked illustrative; only AMD override in MVP | Module 4 is inactive in MVP | Done (documented) |
