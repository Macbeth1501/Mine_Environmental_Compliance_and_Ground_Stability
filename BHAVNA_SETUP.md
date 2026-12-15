# Bhavna — Setup Guide

Project: Chandrapur Mine Environmental Compliance and Ground Stability (five open-cast coal mines, Chandrapur, Maharashtra). A Python pipeline reads satellite images, scores each mine for dust, green-belt loss and acid mine drainage, and shows the result on a dashboard.

## What you own

You build the product on top of the results, plus the supporting layers and the verification work. You do **not** need a GPU, PyTorch or the model files.

| Area | Your tasks | Your files |
| :--- | :--- | :--- |
| **Supporting layers** | Download and align ESA WorldCover, the GLO-30 DEM and a slope raster | `src/ingest/ancillary.py` |
| **Dashboard** | One Streamlit tab with the map on top and the scorecard below, linked by `mine_id`; spectral plots; before/after swipe | `app/` |
| **Reports** | PDF audit brief and GeoJSON download | `src/reporting/` |
| **Confidence interval** | Monte Carlo interval on the compliance score | `src/fusion/monte_carlo.py` |
| **Checks** | Hardware profiling, offline (Wi-Fi off) demo test, MPCB notice and source verification | `scripts/profile_hardware.py`, `tests/bhavna/` |
| **Pitch** | Slides, demo video, README | `docs/demo/` |

Read SPDD **Part 0** (`SPDD_Solution_and_Implementation_Plan.md`) first, mainly 0.3 (who does what), 0.4 (your files), 0.5 (file formats), 0.10 (who waits on whom), and `PLAN.md` for the schedule.

## Part A: Install
- Git, Miniconda, VS Code.

## Part B: Clone and create the environment
```powershell
git clone https://github.com/Macbeth1501/Mine_Environmental_Compliance_and_Ground_Stability.git
cd Mine_Environmental_Compliance_and_Ground_Stability\chandrapur-mine-compliance
```
Accept the GitHub collaborator invite first. Then run from `chandrapur-mine-compliance`:
```powershell
conda create -n mine_comp python=3.11 -y
conda activate mine_comp
conda install -c conda-forge gdal=3.12.3 rasterio=1.4.4 rioxarray=0.19.0 geopandas=1.2.1 shapely=2.2.0 pyogrio=0.12.1 pyproj=3.7.2 numpy=2.4.6 pandas=3.1.2 scipy=1.17.1 localtileserver=0.11.0 folium=1.0.0 matplotlib=3.10.9 pillow=13.0.0 requests=2.34.2 -y
pip install -r requirements.txt
pip install pystac-client==0.9.1 planetary-computer==1.0.0
```
You do not need `requirements-ml.txt` (it installs PyTorch). The last line is the only part of it you need, for downloading WorldCover and the DEM.

If a CRS or PROJ error appears later, see step B3 of `ADHISHREE_SETUP.md` (same fix).

### Check it works
```powershell
python -c "import config.env_guards; import geopandas as gpd, pyogrio; p='data/vectors/chandrapur_zones.gpkg'; [print(n, len(gpd.read_file(p, layer=n))) for n,_ in pyogrio.list_layers(p)]"
```
Expected: nine layers, `zone_a_mines` with 5 rows.

## Part C: Daily workflow
```powershell
git checkout dev
git pull
git checkout -b bhavna/<task>
# work, then:
git add <your files>
git commit -m "Short description"
git push -u origin bhavna/<task>
```
Then open a pull request into **`dev`** (not `main`). Rochan checks `dev` and merges it into `main`. Never commit directly to `main` or `dev` (SPDD 0.11).

- Edit only your own files (SPDD 0.4). For anything else, ask the owner.
- Commits have **one author only**: you. No co-author lines.
- After each step, add an entry to **your section** of `PROGRESS_LOG.md`; record any change of plan in **your section** of `DEVIATIONS.md`.
- Never commit `data/models/`, `data/raw_stac/` or `data/outputs/`.
- Use only names, paths and columns from `src/common/contracts.py`. Do not retype them.

## Part D: Your task order
1. **Set up** (Part B) and run the check.
2. **Wait for the results schema and mock file from Adhishree** (about 2 hours after you start). Meanwhile do step 3.
3. **WorldCover, DEM and slope** (`src/ingest/ancillary.py`): write `worldcover_2021.tif`, `glo30_dem.tif` and `slope_deg.tif` to `data/raw_stac/` on the common grid (`contracts.GRID_*`). Check each with `contracts.check_raster(name)`. WorldCover is needed by Rochan by **16 Dec 10:00**.
4. **Dashboard** on the mock results: map on top (five mines, layers), ranking table below, click a mine to select its scorecard (key: `mine_id`). Cache the data loading, because Streamlit reruns on every click.
5. **Monte Carlo** interval, **PDF and GeoJSON export**, spectral tab.
6. **Swap in real rasters and real results** after the 13:00 merge on 16 Dec.
7. **Checks and pitch:** hardware profiling, Wi-Fi-off test, MPCB notice (find the 14 January 2025 notice, `No. MPCB/ROC/TB/PD/B-2501140004`, and report whether it exists as described), slides, demo video, README.

## Rules that protect you from waiting
- If a file from Rochan or Adhishree is not there yet, use the mock. Do not wait.
- Optional inputs (`ai_*.tif`, the confidence interval) must never crash the dashboard when missing.
- A reach with fewer than 30 water pixels is shown as `insufficient data`, never as zero.
- Every result needs the satellite-triage disclaimer: these are spectral indicators, not laboratory measurements.
