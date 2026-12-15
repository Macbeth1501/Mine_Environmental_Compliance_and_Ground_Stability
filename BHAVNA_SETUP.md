# Bhavna: Setup Guide

Project: Chandrapur Mine Environmental Compliance and Ground Stability. A Python pipeline reads satellite images of five open-cast coal mines near Chandrapur, scores each mine for dust, green-belt loss and acid mine drainage, and shows the result on a dashboard.

## What you own

| Area | Your tasks | Your files |
| :--- | :--- | :--- |
| **Scorecard** | The ranking table, a card per mine, risk colours and the disclaimer, on the dashboard page | `app/scorecard.py` |
| **Reports** | PDF audit brief and GeoJSON download, built from the results file | `src/reporting/` |
| **Checks** | Find the MPCB notice and report whether it exists; test the dashboard with Wi-Fi off | `tests/bhavna/` |
| **Pitch** | Slides, demo video, README | `docs/demo/` |

You work from one input: the results table (`data/outputs/compliance_scores.csv`), one row per mine. Adhishree writes a mock version of it first, so you never have to wait for real data. Adhishree owns the dashboard page and the map; your scorecard sits below the map on the same page.

Before you start, read `PLAN.md` (the schedule) and SPDD Part 0, sections 0.3 (who does what), 0.4 (your files) and 0.11 (branches).

## Part A: Install
Git, Miniconda and VS Code.

## Part B: Get the code
```powershell
git clone https://github.com/Macbeth1501/Mine_Environmental_Compliance_and_Ground_Stability.git
cd Mine_Environmental_Compliance_and_Ground_Stability\chandrapur-mine-compliance
git checkout dev
```
Accept the GitHub collaborator invite first, or the clone will fail.

## Part C: Create the environment
Run from `chandrapur-mine-compliance`:
```powershell
conda create -n mine_comp python=3.11 -y
conda activate mine_comp
conda install -c conda-forge gdal=3.12.3 rasterio=1.4.4 rioxarray=0.19.0 geopandas=1.2.1 shapely=2.2.0 pyogrio=0.12.1 pyproj=3.7.2 numpy=2.4.6 pandas=3.1.2 scipy=1.17.1 localtileserver=0.11.0 folium=1.0.0 matplotlib=3.10.9 pillow=13.0.0 requests=2.34.2 -y
pip install -r requirements.txt
```
You do not need `requirements-ml.txt`. If a command fails, copy the full error message and send it to Rochan.

If you see a PROJ or CRS error later, see step B3 of `ADHISHREE_SETUP.md` (same fix).

### Check that it works
```powershell
python -c "import config.env_guards; import geopandas as gpd, pyogrio; p='data/vectors/chandrapur_zones.gpkg'; [print(n, len(gpd.read_file(p, layer=n))) for n,_ in pyogrio.list_layers(p)]"
```
Expected: nine layers, and `zone_a_mines` with 5 rows.

## Part D: Daily workflow
```powershell
git checkout dev
git pull
git checkout -b bhavna/<task>
# work, then:
git add <your files>
git commit -m "Short description"
git push -u origin bhavna/<task>
```
Then open a pull request into **`dev`** (not `main`). Rochan checks `dev` and merges it into `main`.

- Edit only your own files (SPDD 0.4). For anything else, ask the owner.
- Commits have **one author only**: you. No co-author lines.
- After each step, add an entry to **your section** of `PROGRESS_LOG.md`.
- Never commit `data/models/`, `data/raw_stac/` or `data/outputs/`.
- Use column names from `src/common/contracts.py` (`RESULT_COLUMNS`). Do not retype them.
- If you get stuck for more than 20 minutes, ask. Small questions early are better than long delays.

## Part E: Your task order
1. **Setup** (Parts B and C) and the check above.
2. **Wait for the mock results file** from Adhishree (about 2 hours after she starts). Meanwhile read `PLAN.md` and look at `contracts.RESULT_COLUMNS`.
3. **Scorecard table** (`app/scorecard.py`): show one row per mine, sorted by total score, with the risk category coloured (Low green, Watch amber, Critical red).
4. **KPI cards:** when a mine is selected (`st.session_state["selected_mine"]`, a `mine_id`), show its sub-scores, green-belt percentage, water status and bank-ochre value. A value that is empty must show "no data", and `insufficient data` must show as written, never as zero.
5. **PDF and GeoJSON** (`src/reporting/`): a one-page-per-mine brief built from the results file.
6. **MPCB notice:** look for the 14 January 2025 notice (`No. MPCB/ROC/TB/PD/B-2501140004`) and report whether it exists as described.
7. **After the 13:00 merge on 16 Dec:** switch from the mock to the real results file, run the Wi-Fi-off test, then README, slides and the demo video.

## Rules that stop you waiting
- If a file from someone else is not there yet, use the mock. Do not wait.
- Every result needs the satellite-triage disclaimer: these are spectral indicators, not laboratory measurements.
