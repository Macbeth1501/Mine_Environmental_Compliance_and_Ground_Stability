# Adhishree — Setup Guide

Project: Chandrapur Mine Environmental Compliance and Ground Stability.

## What you own

You turn polygons and rasters into per-mine results: mine outlines, water reaches, TATR boundary, zonal statistics, upstream/downstream deltas and the compliance score. You do **not** need a GPU, PyTorch or the model files.

> **Update (16 Dec, SPDD 0.10):** You own the whole dashboard: page and map (`app/streamlit_app.py`, `app/map_view.py`), the scorecard (`app/scorecard.py`) and the GeoJSON and PDF download buttons, in addition to the polygons, statistics, score and Monte Carlo interval. Rochan builds the PDF itself. Bhavna owns research and documentation, and will send you the TATR boundary source and notes on the mines. The mine outlines are already fixed (OSM polygons); Part A2's outline tracing is replaced by checking them. The prototype presentation is on **17 Dec at 16:00**, code freeze 17 Dec 12:00 (**update 17 Dec: now by 17:00, and the freeze was not kept; see DEV-S-23**). The schedule with times is in `PLAN.md`.

Read SPDD **Part 0** first (`SPDD_Solution_and_Implementation_Plan.md`), mainly 0.3 (work split), 0.4 (which files are yours) and 0.5 (file formats you exchange with Rochan).

## Part A — Start now (no repository needed)

### A1. Install
- Git
- Miniconda
- VS Code
- QGIS (long-term release)

### A2. Trace the mine outlines and river reaches

The current map shapes are placeholders (circles and boxes), so this is the most urgent task.

1. Get a recent cloud-free Sentinel-2 **true colour** image. In [Copernicus Browser](https://browser.dataspace.copernicus.eu) (free account), search the area 19.57-20.10 N, 79.05-79.40 E, November-December 2026, and download it as a GeoTIFF at the highest resolution. Open it in QGIS.
2. Create `mine_outlines.gpkg` (polygons, `EPSG:32644`) with one text field, `mine_id`. Trace the pit and dump area of each mine.

| `mine_id` | Mine | Approximate location (N, E) |
| :--- | :--- | :--- |
| `durgapur_oc` | Durgapur OC | 20.008, 79.299 |
| `bhatadi_oc` | Bhatadi Expansion OC | 20.079, 79.267 |
| `hindustan_lalpeth_oc` | Hindustan Lalpeth OC | 19.897, 79.310 |
| `padmapur_oc` | Padmapur OC | 20.030, 79.314 |
| `ghugus_oc` | Ghugus OC | 19.938, 79.122 |

The locations are unverified, so trust what you see in the image and note any large mismatch. Durgapur and Padmapur are close: their outlines must not overlap.

3. Create `water_reaches.gpkg` (polygons, `EPSG:32644`) with text fields `mine_id` and `reach_type` (`upstream_control` or `downstream_impact`). Draw **only over visible water** (Erai River; Wardha River for Ghugus; pit ponds do not count). The upstream reach is 1-3 km above the mine; the downstream reach is within 5 km below it. If a mine has no visible water, skip it and note that.
4. Trace the fly-ash pond of the Chandrapur Super Thermal Power Station as `ash_bund.gpkg`.

Keep these files. They go into `chandrapur-mine-compliance/data/vectors/external/` once you have the repository.

### A3. TATR boundary
Bhavna finds the source of the official Eco-Sensitive Zone KML (and checks the MPCB notice). When you get it, save it as `tatr_esz.kml` and add it to the vectors.

## Part B — After Rochan shares the repository

The repository and shared files (SPDD Stage 0) are ready. Accept the collaborator invite first.

### B1. Clone
```powershell
git clone https://github.com/Macbeth1501/Mine_Environmental_Compliance_and_Ground_Stability.git
cd Mine_Environmental_Compliance_and_Ground_Stability\chandrapur-mine-compliance
```

### B2. Create the environment
Run from `chandrapur-mine-compliance`:
```powershell
conda create -n mine_comp python=3.11 -y
conda activate mine_comp
conda install -c conda-forge gdal=3.12.3 rasterio=1.4.4 rioxarray=0.19.0 geopandas=1.2.1 shapely=2.2.0 pyogrio=0.12.1 pyproj=3.7.2 numpy=2.4.6 pandas=3.1.2 scipy=1.17.1 localtileserver=0.11.0 folium=1.0.0 matplotlib=3.10.9 pillow=13.0.0 requests=2.34.2 -y
pip install -r requirements.txt
```
You do not need `requirements-ml.txt`. If you need another package, ask Rochan to add it.

### B3. Fix the PROJ path (only if B4 fails with a PROJ or CRS error)
Another program (for example PostgreSQL/PostGIS) may have set a wrong PROJ path.
```powershell
conda env config vars set PROJ_LIB="$env:CONDA_PREFIX\Library\share\proj" PROJ_DATA="$env:CONDA_PREFIX\Library\share\proj"
conda deactivate
conda activate mine_comp
```

### B4. Check it works
Run from `chandrapur-mine-compliance`:
```powershell
python -c "import config.env_guards; import geopandas as gpd, pyogrio; p='data/vectors/chandrapur_zones.gpkg'; [print(n, len(gpd.read_file(p, layer=n))) for n,_ in pyogrio.list_layers(p)]"
```
Expected: nine layers, including `zone_a_mines` with 5 rows.

Do **not** run `src/vectors/build_vectors.py` yet. It overwrites the GeoPackage and still builds placeholder shapes; rewriting it is your first coding task (later run it as `python -m src.vectors.build_vectors`).

## Part C — Daily workflow

```powershell
git checkout dev
git pull
git checkout -b adhishree/<task>
# work, then:
git add <your files>
git commit -m "Short description"
git push -u origin adhishree/<task>
```
Then open a pull request into **`dev`** (not `main`). Rochan checks `dev` and merges it into `main`. Never commit directly to `main` or `dev` (SPDD 0.11).

- Edit only your own files (SPDD 0.4). For anything else, ask Rochan.
- After each step, add an entry to **your section** of `PROGRESS_LOG.md`.
- Record any change of plan or new feature in **your section** of `DEVIATIONS.md`.
- Never commit `data/models/`, `data/raw_stac/` or `data/outputs/`.

## Your task order
1. Part A.
2. Read the interface contract and raise any problem with it.
3. Rewrite `src/vectors/build_vectors.py` to use your traced files.
4. Write `scripts/make_mock_outputs.py` (fake rasters in the SPDD 0.5 format).
5. Zonal statistics, deltas and score.
6. Results files (`compliance_scores.geojson` and `.csv`) and `scripts/run_compliance.py`.
7. Monte Carlo interval, then the map page and layers (`app/map_view.py`).
8. Scorecard below the map (`app/scorecard.py`): one row per mine sorted by total score, risk colours (Low green, Watch amber, Critical red), KPI cards for the selected mine, the satellite-triage disclaimer. Empty values show "no data"; `insufficient data` shows as written, never as zero.
9. Download buttons for `compliance_scores.geojson` and for the PDF in `data/outputs/reports/` (shown only when the file exists).
10. **Optional, only if everything above works and there is time** (SPDD 0.12): for the selected mine, show `data/outputs/briefs/<mine_id>.json` under the scorecard if that file exists. If it does not exist, show nothing.

## Update 17 Dec 2026: your plan for Friday 18 and Monday 21 Dec
See `PLAN_Adhishree_Fri18_Mon21_Dec.md`: tasks, rules and what to hand back. Rochan is back on Tuesday 22 Dec. Get `data/raw_stac/` and the latest rasters from Rochan's Drive before Friday.
