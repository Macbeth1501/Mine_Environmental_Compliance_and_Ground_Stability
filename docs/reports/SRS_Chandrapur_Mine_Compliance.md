# Software Requirements Specification: Chandrapur Mine Environmental Compliance

Dec 18, 2026

## 1. Introduction

The system screens five open-cast coal mines in Chandrapur district (Durgapur, Bhatadi Expansion, Hindustan Lalpeth, Padmapur, Ghugus) from satellite images and ranks them for field inspection. It does not measure pollution or make legal findings.

| Scope | Contents |
| :--- | :--- |
| Release | Coal dust and green belt (Module 1), water colour (Module 2), scoring, dashboard, PDF, GeoJSON |
| Optional | AI briefs and Q&A, screening beyond 500 m |
| Later | Dump stability (3), encroachment (4), solar panel dust (5), soil contamination (6) |

**Terms:** *ring*: 500 m band outside a mine outline. *FCD*: coal dust fraction (0–1). *Iron index*: red ÷ blue water reflectance (B04/B02); high means red-brown water (iron oxide, red soil or algae). *NDTI*: turbidity index. *NDVI, NDRE*: vegetation indices. *TATR ESZ*: Tadoba-Andhari Tiger Reserve Eco-Sensitive Zone.

## 2. Overall description

A batch pipeline and local dashboard turn free satellite and map data into per-mine scores and reports.

![System architecture. Solid boxes are the release; dashed boxes are optional or later.](../diagrams/02_architecture.png)

- **Users:** Maharashtra Pollution Control Board, District Mineral Foundation, Forest Department, inspecting officers.
- **Environment:** Windows 11, Core i5, 16 GB RAM, Intel integrated GPU (8 GB); Python, Streamlit, Folium. Internet is needed only to fetch data.
- **Constraints:** zero cost; open data and models; deterministic scoring without AI.
- **Assumptions:** Planetary Computer stays available (Element 84 as fallback); October to December is mostly cloud-free; open outlines substitute for official boundaries.

## 3. Functional requirements

### 3.1 Ingestion and analysis

| ID | The system shall |
| :--- | :--- |
| FR-01 | Fetch Sentinel-2 L2A scenes under 15% cloud for Nov–Dec 2026 and 2024. |
| FR-02 | Remove the 1000 DN offset, scale to 0–1 and mask SCL classes 0, 1, 3, 8, 9, 10, 11. |
| FR-03 | Build median composites, mark pixels with 3+ clear scenes, log a run manifest. |
| FR-04 | Hold outlines, buffers, river stretches, control forest, ash bund and TATR ESZ in one GeoPackage. |
| FR-05 | Find dust on bare ground (NDVI < 0.25; no cropland, water or 20 m water margin) with albedo < 0.08: FCD = (0.10 − albedo)/0.06, limited to 0–1. |
| FR-06 | Map dust where FCD > 0.5 over 25+ pixels, 2026 only. |
| FR-07 | Count healthy trees: WorldCover tree, NDVI ≥ 0.45, NDRE ≥ 0.30. |
| FR-08 | Measure tree stress as NDRE minus the median of trees over 5 km from all mines; report 2024–2026 tree loss, unscored. |
| FR-09 | Classify water (MNDWI > 0.15 and AWEI_sh > 0) and compute iron index, NDTI and hue. Call the iron index red-brown water colour, never proof of iron, acid or pollution. |
| FR-10 | Compare downstream and upstream median iron index; under 30 pixels in either is "insufficient data". |
| FR-11 | Flag, without scoring, water bodies of 1 ha+ within 300 m of a mine whose iron index and NDTI exceed the 95th percentile of distant bodies. |
| FR-12 | Show the Prithvi-EO-2.0 water map as a separate cross-check. |

### 3.2 Scoring

| ID | The system shall |
| :--- | :--- |
| FR-13 | Land score = 0.5 green belt + 0.3 dust + 0.2 tree stress, in the ring. |
| FR-14 | Points (0–100): green belt (33 − tree %)/33 × 100; dust 100 × 90th-percentile FCD; stress (−median anomaly)/0.25 × 100. |
| FR-15 | Water score = iron index rise/2.5 × 100, limited to 0–100. |
| FR-16 | Score = 0.5 land + 0.5 water, or land alone if water data is insufficient. |
| FR-17 | Add 15 points (maximum 100) when iron rise > 1.5, hue < 65° and NDTI rise > 0.15 together. |
| FR-18 | Band Low (< 50), Watch (50 to < 80) or Critical (≥ 80), with a 90% range from 2,000 noisy re-runs. |
| FR-19 | Give a confidence tier (unconfirmed outline cannot be High); leave missing values empty, never zero. |

### 3.3 Dashboard and reports

| ID | The system shall |
| :--- | :--- |
| FR-20 | Show a layered risk map, ranking and per-mine scorecard on one page. |
| FR-21 | Analyse each of the five mines offline without changing saved results (drawn-box analysis is planned). |
| FR-22 | Refresh scores, generate a PDF, export CSV and GeoJSON. |
| FR-23 | Give each mine two PDF pages (map, findings, three places to visit, score arithmetic) after a ranked cover. |
| FR-24 | State accuracy, unconfirmed outlines, screening limits and the source of any notice or site status. |

### 3.4 Optional and later

| ID | Requirement |
| :--- | :--- |
| FR-25 | AI briefs and Q&A only read results, reject unsupported numbers and claims, never change scores. |
| FR-26 | Dump stability: slope limits 28° and 33.7°, Sentinel-1 coherence and deformation. |
| FR-27 | Encroachment: persistent excavation against TATR ESZ and forest outlines, 20 m deadband. |
| FR-28 | Screening beyond 500 m: rings 0.5–1, 1–2 and 2–5 km (green belt, tree stress, forest cover, dust), red-water index downstream and distance to TATR ESZ. Label outputs "screening, not a forecast"; the score stays on the 500 m ring. |

## 4. Interfaces and data

| Item | Requirement |
| :--- | :--- |
| Inputs | Sentinel-2 L2A (10 bands), ESA WorldCover 2021, OpenStreetMap, HydroRIVERS, TATR ESZ; GLO-30 DEM later |
| Grid | EPSG:32644, 10 m, 3730 × 5908 pixels, bounds (295440, 2164680, 332740, 2223760) |
| Rasters | float32 (nodata −9999); uint8 (nodata 255) |
| Contract | Names follow `src/common/contracts.py` |
| Results | `compliance_scores.csv` and `.geojson`, one row per mine |
| Repository | No model files, raw rasters or outputs committed |

## 5. Non-functional requirements

| ID | Requirement |
| :--- | :--- |
| NFR-01 | Peak RAM below 12 GB; no dedicated GPU needed. |
| NFR-02 | Dashboard, analysis and reports work offline. |
| NFR-03 | Missing optional inputs are logged and skipped. |
| NFR-04 | Scores are reproducible from displayed parts and formulas (scene IDs not yet recorded). |
| NFR-05 | No output claims pH, metal levels, cause or violation from imagery. |
| NFR-06 | API keys stay in an untracked file; the base system needs none. |

## 6. Verification and acceptance

**Accept when** the pipeline runs end to end, checks pass, all mines are scored or marked insufficient, dashboard, PDF and posters agree, and offline and memory limits are met.

**Accuracy** (371 points, one labeller, no ground visit): water flags 97% correct, healthy trees 100%, coal or dust 77% (84% for 25+ pixel patches). Trees are undercounted: 33 of 81 points left as "none" were trees.

| Mine (17 Dec 2026) | Score (90% range) | Note |
| :--- | :--- | :--- |
| Ghugus | 17.6 (13.1–24.1) | Mining stopped |
| Padmapur | 14.2 (9.4–19.5) | Mothballed; outline unconfirmed |
| Bhatadi Expansion | 12.4 (8.7–18.2) | Active; outline partly unconfirmed |
| Durgapur | 6.7 (3.3–11.8) | Sample unusual pit water |
| Hindustan Lalpeth | 2.5 (0.0–7.4) | Outline unconfirmed |

All are Low, and overlapping ranges make the order unreliable.

## 7. Open issues and limitations

| No. | To decide before baselining |
| :--- | :--- |
| 1 | The FR-17 hue threshold is not directly valid, as hue has no sensor correction. |
| 2 | The 33% green-belt norm applies to the leasehold, but the score measures the ring. |
| 3 | Bhatadi outline (OSM pit plus a box, 993 ha against an 847 ha lease): pit alone moved its score from 12.4 to about 24.9 in one test. |

**Limitations:** dark soil and shadows can look like coal; water colour is not acidity; pit lakes are unscored; weights and scales are uncalibrated.
