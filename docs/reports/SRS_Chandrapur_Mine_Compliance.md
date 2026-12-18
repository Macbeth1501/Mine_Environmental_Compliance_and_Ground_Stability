# Software Requirements Specification: Chandrapur Mine Environmental Compliance

Dec 18, 2026 · Version 1.1 (corrected after review against the code, configuration and results)

## 1. Introduction

The system screens five open-cast coal mines in Chandrapur district (Durgapur, Bhatadi Expansion, Hindustan Lalpeth, Padmapur, Ghugus) from satellite images and ranks them for field inspection. It does not measure pollution or make legal findings.

| Scope | Contents |
| :--- | :--- |
| Release | Coal dust and green belt (Module 1), water colour (Module 2), scoring, dashboard, PDF and GeoJSON |
| Optional | AI briefs and Q&A, screening beyond 500 m |
| Phase 2 | Dump stability (Module 3), encroachment (Module 4) |
| Future | Solar panel dust (Module 5), soil contamination (Module 6) |

**Terms:** *ring* = 500 m band outside a mine outline; *FCD* = coal dust fraction (0–1); *iron index* = red ÷ blue reflectance of water (B04/B02); a high value means red-brown water, which can come from iron oxide, red soil washed in, or algae; *NDTI* = turbidity index; *NDVI, NDRE* = vegetation indices; *TATR ESZ* = Tadoba-Andhari Tiger Reserve Eco-Sensitive Zone.

**Sources:** implementation plan (updated 17 December 2026), three posters, inspection report and project diagrams. Later as-built records override the original design.

## 2. Overall description

A batch pipeline and local dashboard turn free satellite and map data into per-mine scores and reports.

![System architecture. Solid boxes are the release; dashed boxes are optional or Phase 2.](../diagrams/02_architecture.png)

System architecture. Solid boxes are the release; dashed boxes are optional or Phase 2.

- **Users:** Maharashtra Pollution Control Board (sampling, dust control), District Mineral Foundation (remediation funds), Forest Department (tree loss), inspecting officers (places to visit).
- **Environment:** Windows 11, Core i7, 16 GB RAM, RTX 3050 with 4 GB VRAM; Python, Streamlit, Folium. Internet is needed only to fetch data.
- **Constraints:** zero cost; open data and models; deterministic scoring that needs no AI.
- **Assumptions:** Planetary Computer stays available (Element 84 as fallback); October to December is mostly cloud-free; open outlines substitute for official boundaries.

## 3. Functional requirements

### 3.1 Ingestion

| ID | The system shall |
| :--- | :--- |
| FR-01 | Fetch Sentinel-2 L2A scenes under 15% cloud for Nov–Dec 2026 and Nov–Dec 2024. |
| FR-02 | Remove the 1000 DN offset, scale to 0–1 and mask SCL classes 0, 1, 3, 8, 9, 10 and 11 (no data, saturated, cloud shadow, cloud, cirrus, snow). |
| FR-03 | Build median composites on the common grid, mark pixels with 3 or more clear scenes, and log a run manifest. |
| FR-04 | Supply mine outlines, buffers, river stretches, control forest, ash bund and TATR ESZ in one GeoPackage. |

### 3.2 Land and water analysis

| ID | The system shall |
| :--- | :--- |
| FR-05 | Find dust on bare ground (NDVI < 0.25; no cropland, water or 20 m water margin) where albedo < 0.08: FCD = (0.10 − albedo)/0.06, limited to 0–1. |
| FR-06 | Map dust where FCD > 0.5 over at least 25 pixels, for 2026 only. |
| FR-07 | Count healthy trees where WorldCover says tree, NDVI ≥ 0.45 and NDRE ≥ 0.30. |
| FR-08 | Measure tree stress as NDRE minus the median of trees over 5 km from all mines; report 2024–2026 tree loss, unscored. |
| FR-09 | Classify water where MNDWI > 0.15 and AWEI_sh > 0; compute iron index, NDTI and hue on water. Describe the iron index as red-brown water colour, never as proof of iron, acid or pollution. |
| FR-10 | Compare median iron index downstream and upstream; under 30 pixels in either means "insufficient data". |
| FR-11 | Flag for sampling, without scoring, water bodies of 1 ha or more within 300 m of a mine whose iron index and NDTI exceed the 95th percentile of distant bodies. |
| FR-12 | Show the Prithvi-EO-2.0 water map as a separate cross-check. |

### 3.3 Scoring

| ID | The system shall |
| :--- | :--- |
| FR-13 | Land score = 0.5 green belt + 0.3 dust + 0.2 tree stress, measured in the ring. |
| FR-14 | Points (0–100): green belt (33 − tree %)/33 × 100; dust 100 × 90th-percentile FCD; stress (−median anomaly)/0.25 × 100. |
| FR-15 | Water score = iron index rise/2.5 × 100, limited to 0–100. |
| FR-16 | Score = 0.5 land + 0.5 water, or land alone if water data is insufficient. |
| FR-17 | Add 15 points (maximum 100) when iron rise > 1.5, hue < 65° and NDTI rise > 0.15 together. |
| FR-18 | Band as Low (< 50), Watch (50 to < 80) or Critical (≥ 80), with a 90% range from 2,000 noisy re-runs. |
| FR-19 | Give a confidence tier from clear pixels and boundary source (an unconfirmed outline cannot be High); leave missing values empty, never zero. |

### 3.4 Dashboard and reports

| ID | The system shall |
| :--- | :--- |
| FR-20 | Show a layered risk map, ranking and per-mine scorecard on one page, linked by mine selection. |
| FR-21 | Analyse each of the five mines offline (vegetation, tree change, coal dust or water view), without changing saved results. Analysis of a user-drawn box is planned, not in the release. |
| FR-22 | Refresh scores, generate a PDF and export CSV and GeoJSON. |
| FR-23 | Give each mine two PDF pages: map, findings, three places to visit and score arithmetic, after a ranked cover. |
| FR-24 | State accuracy, unconfirmed outlines, screening limits and the source of any notice or site status. |

### 3.5 Optional and Phase 2

| ID | Requirement |
| :--- | :--- |
| FR-25 | Optional AI briefs and Q&A read results only, reject unsupported numbers and claims, never change scores and can be removed safely. |
| FR-26 | Phase 2 dump stability: slope limits of 28° and 33.7°, plus Sentinel-1 radar coherence and deformation. |
| FR-27 | Phase 2 encroachment: persistent excavation against TATR ESZ and forest outlines, with a 20 m deadband on open outlines. |
| FR-28 | Planned and optional: screening beyond 500 m. Report, for rings of 0.5–1, 1–2 and 2–5 km around each mine, green belt, tree-stress anomaly, forest cover and dust fraction; the red-water index along the nearest river downstream; and the distance to the TATR and its ESZ. Label every output "screening of where the signal reaches, not a forecast; two dates, uncalibrated, no field data". The compliance score stays on the 500 m ring. |

## 4. Interfaces and data

| Item | Requirement |
| :--- | :--- |
| Inputs | Sentinel-2 L2A (10 bands), ESA WorldCover 2021, OpenStreetMap, HydroRIVERS, TATR ESZ; GLO-30 DEM in Phase 2 |
| Grid | EPSG:32644, 10 m, 3730 × 5908 pixels, bounds (295440, 2164680, 332740, 2223760) |
| Rasters | float32 with nodata −9999; uint8 with nodata 255 |
| Contract | File, layer and column names follow `src/common/contracts.py` |
| Results | `compliance_scores.csv` and `.geojson`, one row per mine |
| Repository | No model files, raw rasters or outputs committed |

## 5. Non-functional requirements

| ID | Requirement |
| :--- | :--- |
| NFR-01 | Peak RAM below 12 GB and VRAM at most 3.5 GB. |
| NFR-02 | Dashboard, analysis and reports work offline. |
| NFR-03 | Missing optional inputs are logged and skipped. |
| NFR-04 | Scores are reproducible from the displayed parts and formulas. Recording the Sentinel-2 scene IDs in the run manifest is a known gap (`scene_ids` is empty today; see open issue 8). |
| NFR-05 | No output claims pH, metal levels, cause or violation from imagery. |
| NFR-06 | API keys stay in an untracked file; the base system needs none. |

## 6. Verification and acceptance

**Accept when** the pipeline runs end to end, raster and results checks pass, all mines are scored or marked insufficient, dashboard, PDF and posters agree, and the offline and memory limits are met.

**Accuracy** (371 points labelled by one person, no ground visit): water flags 97% correct, healthy trees 100%, coal or dust 77% (84% for patches of 25+ pixels). The tree map misses trees: 33 of the 81 points the map left as "none" were trees to the labeller (18 of 39 in round 1, 15 of 42 in round 2), so green-belt area is probably undercounted. No recall figure is quoted because the sample is too small.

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
| 1 | Padmapur, the mothballed control, ranks second although the plan expects it lowest. |
| 2 | The plan calls Ghugus active; the report says mining has stopped. |
| 3 | Ghugus tree loss is quoted for two areas: 29% (166 ha) in the Module 1 poster, over the wider analysis zone, and 26% (80 ha) in the report, for the mine and its 500 m ring. Both are against 6% far from any mine. Each figure should state its area. |
| 4 | The FR-17 hue threshold is not directly valid, as hue has no sensor correction. |
| 5 | All five mines show High confidence in `compliance_scores.csv` and the GeoJSON, including Padmapur, Lalpeth and Bhatadi, whose outlines are unconfirmed. This breaks FR-19. The dashboard caps these three at Medium; the saved files do not yet. |
| 6 | The 33% green-belt norm applies to the leasehold, but the score measures the ring. |
| 7 | The Bhatadi outline is the OSM pit (292 ha) plus a rectangular clearance-document box, 993 ha against an 847 ha lease. In one sensitivity test, using the pit alone moved its land score from 24.9 to about 49.7 and its combined score from 12.4 to about 24.9. Decide which outline to use before baselining. |
| 8 | Sentinel-2 scene IDs are not recorded in the run manifest, so NFR-04 is only partly met. |

**Limitations:** dark soil and shadows can look like coal; 10 m pixels miss small features; tree loss has unknown causes; water colour is not acidity (iron oxide, red soil or algae can all cause it); other minerals and dissolved metals cannot be seen by Sentinel-2; pit lakes are unscored; weights and scales are uncalibrated design choices.
