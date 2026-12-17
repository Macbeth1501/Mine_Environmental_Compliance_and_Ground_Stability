# Diagram sources

PNG versions are in this folder. Below are Mermaid versions of diagrams 2 and 3: paste into https://mermaid.live to edit or export. GitHub also renders them.

## Architecture

```mermaid
flowchart TB
  subgraph S["1. Data sources"]
    A1["Sentinel-2 L2A"]
    A2["OSM mine outlines"]
    A3["HydroRIVERS + water reaches"]
    A4["GLO-30 DEM + WorldCover"]
    A5["Tiger reserve zone"]
  end
  subgraph I["2. Ingestion"]
    B1["Scene search: 2026 and 2024"] --> B2["Cloud mask + offset correction"] --> B3["Median composites, 10 m grid"]
    B4["Vector build: chandrapur_zones.gpkg"]
  end
  subgraph M["3. Analysis modules"]
    C1["Module 1: dust + green belt"]
    C2["Module 2: water / AMD"]
    C3["Prithvi-EO-2.0-300M: water cross-check"]
    C4["Module 3: dump stability (Phase 2)"]
    C5["Module 4: encroachment (Phase 2)"]
  end
  subgraph X["Optional models (not in MVP)"]
    X1["Dynamic World / WorldCover: green belt cross-check"]
    X2["SAM 2: mine and pit boundaries"]
    X3["Clay: land classes"]
    X4["U-Net / SegFormer: coal and dump segmentation"]
  end
  subgraph F["4. Fusion and scoring (no LLM)"]
    D1["Zonal statistics"] --> D2["Upstream vs downstream"] --> D3["Risk score 0-100"] --> D4["Uncertainty"]
  end
  subgraph O["5. Delivery"]
    E1["compliance_scores.csv / .geojson"]
    E2["Streamlit dashboard<br/>+ live Analyse on a mine or area"]
    E3["PDF audit report"]
    E1 --> E2
    E1 --> E3
  end
  subgraph G["6. Agentic layer (optional)"]
    G1["Orchestrator (Python)"] --> G2["Investigator agent"] --> G3["Verifier agent<br/>true to our data?"]
    G3 -- pass --> G6["Reasoning agent<br/>what else could explain it?"]
    G3 -- reject + reason --> G1
    G6 -- objection + reason --> G1
    G6 -- pass --> G4["Inspection brief JSON"]
    G5["Q&A agent (chatbot), read-only tools"]
  end
  A1 --> B1
  A2 --> B4
  A3 --> B4
  A5 --> B4
  A4 --> C1
  B3 --> C1
  B3 --> C2
  B3 --> C3
  B4 --> D1
  C1 --> D1
  C2 --> D1
  C3 -.-> C2
  X1 -.-> C1
  X2 -.-> C5
  X3 -.-> C1
  X4 -.-> C1
  C4 -.-> D1
  C5 -.-> D1
  D4 --> E1
  E1 -.-> G1
  G4 -.-> E2
  G4 -.-> E3
  E1 -.-> G5
  G5 -.-> E2
```

## Pipeline

```mermaid
flowchart TD
  S1["1. Fetch Sentinel-2 scenes<br/>2026 and 2024"] --> S2["2. Clean: cloud mask, offset, reflectance"]
  S2 --> S3["3. Median composite per year"]
  S3 --> S4["4. Mask water<br/>MNDWI > 0.15 and AWEI_sh > 0"]
  S4 -->|land pixels| S5["5. Module 1<br/>coal dust, green belt, stress"]
  S4 -->|water pixels| S6["6. Module 2<br/>turbidity, iron ratio, colour"]
  S5 --> S7["7. Aggregate per mine"]
  S6 --> S7
  S7 --> Q{"Enough valid pixels?"}
  Q -->|no| N["Mark insufficient data"]
  Q -->|yes| S8["8. Risk score 0-100<br/>Low / Watch / Critical"]
  N --> S8
  S8 --> S9["9. Dashboard"]
  S8 --> S10["10. PDF + GeoJSON"]
  S8 -.->|optional| S11["11. Orchestrator"]
  S11 --> S12["Investigator agent"]
  S12 --> S13{"Verifier agent"}
  S13 -->|reject + reason| S11
  S13 -->|pass| S17{"Reasoning agent"}
  S17 -->|objection + reason| S11
  S17 -->|pass| S14["Inspection brief"]
  S14 -.-> S9
  S14 -.-> S10
  S9 -.->|optional: user question| S16["Q&A agent (chatbot)"]
  S9 --> S15["12. Officer inspects on site"]
  S10 --> S15
```
