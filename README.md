# Chandrapur Mine Environmental Compliance

A satellite screening tool for five open-cast coal mines near Chandrapur, Maharashtra: Durgapur, Bhatadi, Hindustan Lalpeth, Padmapur and Ghugus. It uses free Sentinel-2 images to rank the mines for inspection, and shows an officer where to look first.

**It is a screening tool, not a measurement and not a legal finding.** A high score means "send someone to check", not "this mine broke a rule". Colour is not acidity: only a water sample measures pH and metals.

## What it does

| Part | Question it answers | Output |
| :--- | :--- | :--- |
| Module 1: land | Is there coal-like dust around the mine? Is the tree belt thin or stressed? | Dust, green-belt and tree-stress maps |
| Module 2: water | Is the river below the mine a different colour from the river above it? Is any pool unusual? | Water maps, iron index, a "sample recommended" flag |
| Score | One number per mine, 0 to 100, with a 90% range | `data/outputs/compliance_scores.csv` |
| Dashboard | Map, scorecard, ranking, downloads, live "Analyse a mine" views | Streamlit app |
| Inspection report | Per mine: map, score, three places to visit with coordinates | `data/outputs/reports/inspection_report.pdf` |
| Posters | Module 1, Module 2 and the score explained, A3 | `docs/posters/` |

## How the score works, in short

- **Land score** (measured in a 500 m ring around the mine) = 50% green-belt shortfall against a 33% target + 30% coal dust + 20% tree stress.
- **Water score** = how much more iron-coloured the river is downstream than upstream. (The colour angle is measured and shown but not scored.)
- **Combined** = 50% land + 50% water. Bands: below 50 Low, 50 to 79.9 Watch, 80 and above Critical.
- The 90% range comes from re-running the score 2,000 times with small random changes.
- The weights, the 33% target and the scales are our design choices, not fitted to measured pollution. **The score ranks mines; it does not measure harm.**

The full arithmetic, with real numbers, is on `docs/posters/03_the_score_poster.png` and in the report's second page for each mine.

## Accuracy, as measured

We labelled 400 random points by eye on the satellite images (371 usable) and compared them with what the maps say.

| Class | Right when flagged |
| :--- | :--- |
| Water | 97% (96 of 99) |
| Healthy trees | 100% (99 of 99) |
| Coal or coal dust | about 8 in 10 (84% with the small-patch filter) |

The maps miss some trees (the "none" class is right 60% of the time). These checks are about the maps, not about pollution. They do not validate the score itself.

## Known limits

- The score is provisional and uncalibrated. The top mines' 90% ranges overlap, so their order is not reliable. All five are currently Low.
- Padmapur and Lalpeth outlines come from OpenStreetMap and are **unconfirmed**; an official boundary is needed.
- Pit lakes inside a mine are not in the water score. They get a separate "unusual water, sample recommended" flag.
- Dust only counts when more than 10% of the ring is dusty.
- Only Nov to Dec 2026 and Nov to Dec 2024 are used; this is a two-date comparison, not a time series.

More detail: `DEVIATIONS.md` (every place we departed from the plan) and `PLAN.md` (what is open).

## Setup (Windows)

From the repository root:

```powershell
cd chandrapur-mine-compliance
conda create -n mine_comp python=3.11 -y
conda activate mine_comp
```

Then install the conda packages and pip packages exactly as listed at the top of `chandrapur-mine-compliance/requirements.txt` (GDAL, rasterio, geopandas and friends come from conda-forge; pip cannot build them reliably on Windows). The Prithvi cross-check needs `requirements-ml.txt` and a GPU is not required.

### Data that is not in git

These folders are gitignored and shared through the team drive:

- `data/raw_stac/` : the Sentinel-2 composites (`s2_live_10b.tif`, `s2_baseline_10b.tif`) and `worldcover_2021.tif`
- `data/models/` : the Prithvi model files
- `data/outputs/` : everything the scripts produce, including the scores

Because `data/outputs/` is not in git, **every laptop must regenerate the scores**. The mine outlines and river stretches are in git (`data/vectors/chandrapur_zones.gpkg`).

## Run it

All commands run from `chandrapur-mine-compliance/` with the `mine_comp` environment active.

```powershell
python -m scripts.run_rasters m1        # Module 1 maps (about 13 s)
python -m scripts.run_rasters m2        # Module 2 maps
python -m scripts.run_rasters pools     # the unusual-water pool screening
python -m scripts.run_compliance        # the scorecard CSV and GeoJSON
python -m scripts.write_manifest      # record what produced these results (code commit, file fingerprints)
python -m streamlit run app/streamlit_app.py   # the dashboard (works with Wi-Fi off)
python -m scripts.run_report            # the PDF inspection report
python -m scripts.make_posters          # the three posters into docs/posters/
```

The rasters are already built on the team laptops, so for a demo you normally only need `run_compliance` and then the dashboard.

Once the dashboard is wired to `app/actions.py` (see `PROGRESS_LOG.md`), it also has an "Update results" panel with two buttons, **Refresh scores** and **Generate inspection report**. They run the same commands as above, a few seconds each. The slow raster step is not a button.

Rebuilding the composites (`python -m scripts.run_ingest live`, `baseline`) needs internet (Microsoft Planetary Computer) and is not needed for the demo.

To check the accuracy numbers again: `python -m scripts.validate_accuracy score`.

> **Warning:** `scripts/make_mock_outputs.py` writes fake rasters to the same paths as the real ones. Do not run it on a laptop that holds real outputs.

## Offline check before presenting

1. Turn Wi-Fi off.
2. Run `python -m scripts.run_compliance`, then start the dashboard.
3. The map must load with tiles and outlines, the scorecard must show five mines, and "Analyse a mine" must draw a view.
4. Run `python -m scripts.run_report` and open the PDF.

## Repository map

| Path | What is there |
| :--- | :--- |
| `chandrapur-mine-compliance/src/ingest/` | Builds the satellite composites |
| `chandrapur-mine-compliance/src/modules/` | Module 1 (dust, green belt) and Module 2 (water, pools) |
| `chandrapur-mine-compliance/src/fusion/` | Zonal statistics and the compliance score |
| `chandrapur-mine-compliance/src/analyse.py` | The live "Analyse a mine" function |
| `chandrapur-mine-compliance/src/reporting/` | The PDF report and the score arithmetic checker |
| `chandrapur-mine-compliance/app/` | The Streamlit dashboard |
| `chandrapur-mine-compliance/config/` | Mine list and scoring settings |
| `chandrapur-mine-compliance/scripts/` | Everything you run from the command line |
| `docs/` | Diagrams, posters, progress pictures and reports |

## Data sources

Sentinel-2 L2A (ESA, via Microsoft Planetary Computer), ESA WorldCover 2021, OpenStreetMap mine outlines, HydroRIVERS, the TATR Eco-Sensitive Zone KML from chanda.nic.in, and the IBM-NASA Prithvi-EO-2.0-300M-TL-Sen1Floods11 model (used as a cross-check only, not in the score).

## Team

Rochan: rasters, Modules 1 and 2, report, posters, accuracy checks. Adhishree: outlines, river stretches, zonal statistics, score and dashboard. Bhavna: research, references and documentation.
