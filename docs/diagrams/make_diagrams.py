"""Regenerate the three diagram PNGs and diagrams.md (needs Microsoft Edge). Edit the content below, then run from the repo root:
    python docs/diagrams/make_diagrams.py docs/diagrams
"""
import subprocess, sys, tempfile
from pathlib import Path

out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True)  # Edge needs an absolute screenshot path
work = Path(tempfile.mkdtemp(prefix="diagrams_"))

BASE = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
body{font-family:'Segoe UI',Arial,sans-serif;background:#f6f7f9;color:#1d2733;width:%dpx;height:%dpx;padding:28px 34px;overflow:hidden}
h1{font-size:28px;font-weight:600}
.sub{font-size:15px;color:#5b6776;margin:4px 0 20px}
.box{background:#fff;border:1.5px solid #c9d1dc;border-radius:10px;padding:10px 13px;font-size:13.5px;line-height:1.4}
.box b{display:block;font-size:15px;margin-bottom:3px}
.box code{font-family:Consolas,monospace;font-size:12px;color:#34506f}
.dash{border-style:dashed}
.muted{color:#6b7685}
%s
</style></head><body>%s</body></html>"""

def render(name, w, h, css, body):
    f = work / f"{name}.html"
    f.write_text(BASE % (w, h, css, body), encoding="utf-8")
    png = out / f"{name}.png"
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not Path(edge).exists():
        edge = r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
        subprocess.run([edge, "--headless", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                        f"--user-data-dir={prof}", "--force-device-scale-factor=2",
                        f"--window-size={w},{h}", f"--screenshot={png}", f.as_uri()],
                       timeout=90, capture_output=True)
    print(png, png.stat().st_size if png.exists() else "FAILED")

# ------------------------------------------------ 1. dashboard mock
css = """
.wrap{display:grid;grid-template-columns:1.25fr 1fr;gap:18px}
.card{background:#fff;border:1px solid #dde3ea;border-radius:12px;padding:14px 16px;margin-bottom:16px}
.card h3{font-size:14px;font-weight:600;margin-bottom:10px;color:#3b4858}
.map{position:relative}
.layers{position:absolute;right:28px;bottom:28px;background:#fff;border:1px solid #dde3ea;border-radius:9px;padding:10px 12px;font-size:12.5px;line-height:1.9}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th{text-align:left;color:#6b7685;font-weight:600;padding:6px 5px;border-bottom:1px solid #dde3ea}
td{padding:9px 5px;border-bottom:1px solid #edf0f4}
.pill{padding:3px 10px;border-radius:20px;color:#fff;font-size:12px;font-weight:600}
.c{background:#d64545}.w{background:#e29a1a}.l{background:#2f9e5b}
.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.kpi{background:#f6f7f9;border-radius:9px;padding:10px}
.kpi i{display:block;font-style:normal;font-size:11.5px;color:#6b7685}
.kpi span{font-size:22px;font-weight:600}
.btn{display:inline-block;background:#1f4e79;color:#fff;border-radius:8px;padding:8px 14px;font-size:13px;margin:12px 8px 0 0}
.brief{background:#f1f5fb;border:1.5px dashed #8aa4c8;border-radius:10px;padding:11px 13px;font-size:13px;line-height:1.5}
.note{background:#fff7e0;border:1px solid #edd98a;border-radius:8px;padding:8px 12px;font-size:12.5px;margin-top:2px}
.badge{float:right;background:#fdeaea;color:#a12727;border-radius:8px;padding:6px 12px;font-size:12.5px;font-weight:600}
"""
def mine(x, y, c, n, sel=False):
    ring = '<circle cx="%d" cy="%d" r="34" fill="none" stroke="#1f4e79" stroke-width="2.5" stroke-dasharray="5 4"/>' % (x, y) if sel else ""
    return f'{ring}<path d="M{x-24},{y-8} L{x-6},{y-24} L{x+22},{y-16} L{x+26},{y+12} L{x},{y+25} L{x-21},{y+14}Z" fill="{c}" fill-opacity=".75" stroke="{c}" stroke-width="2"/><text x="{x}" y="{y+48}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#1d2733">{n}</text>'
svg = ('<svg viewBox="0 0 660 665" width="100%" style="background:#e9efe3;border-radius:9px">'
 '<path d="M400,0 C390,120 470,200 420,320 S330,470 380,690" fill="none" stroke="#7fb3dc" stroke-width="9"/>'
 '<path d="M0,330 C110,360 130,470 230,500 S330,600 380,640" fill="none" stroke="#7fb3dc" stroke-width="12"/>'
 '<text x="436" y="270" font-size="12" fill="#2f6591">Erai River</text><text x="40" y="420" font-size="12" fill="#2f6591">Wardha River</text>'
 + mine(520,120,"#d64545","Durgapur",True) + mine(300,95,"#e29a1a","Bhatadi") + mine(560,250,"#2f9e5b","Padmapur")
 + mine(330,400,"#e29a1a","Lalpeth") + mine(150,285,"#d64545","Ghugus") +
 '<text x="16" y="648" font-size="11.5" fill="#5b6776">Schematic map, not to scale</text></svg>')
body = f"""<span class="badge">MOCK-UP: all scores and values are illustrative</span>
<h1>Chandrapur Mine Environmental Compliance</h1>
<p class="sub">Satellite triage dashboard &nbsp;·&nbsp; Sentinel-2, Nov–Dec 2026 vs Nov–Dec 2024 &nbsp;·&nbsp; MVP mode: Module 1 + Module 2</p>
<div class="wrap"><div class="card map"><h3>Risk map</h3>{svg}
<div class="layers"><b>Layers</b><br>☑ Mine boundaries<br>☑ Coal dust<br>☐ Green belt<br>☐ Water mask<br>☐ Prithvi water (AI)<br>☐ Tiger reserve zone<br><span style="color:#d64545">●</span> Critical &nbsp;<span style="color:#e29a1a">●</span> Watch &nbsp;<span style="color:#2f9e5b">●</span> Low</div></div>
<div><div class="card"><h3>Mine ranking</h3><table>
<tr><th>#</th><th>Mine</th><th>Land score</th><th>Water</th><th>Score</th><th>Risk</th></tr>
<tr><td>1</td><td><b>Durgapur</b></td><td>78</td><td>88</td><td><b>83</b></td><td><span class="pill c">Critical</span></td></tr>
<tr><td>2</td><td>Ghugus</td><td>84</td><td>78</td><td><b>81</b></td><td><span class="pill c">Critical</span></td></tr>
<tr><td>3</td><td>Bhatadi</td><td>64</td><td>insufficient data</td><td><b>64</b></td><td><span class="pill w">Watch</span></td></tr>
<tr><td>4</td><td>Lalpeth</td><td>58</td><td>52</td><td><b>55</b></td><td><span class="pill w">Watch</span></td></tr>
<tr><td>5</td><td>Padmapur</td><td>26</td><td>insufficient data</td><td><b>26</b></td><td><span class="pill l">Low</span></td></tr>
</table></div>
<div class="card"><h3>Selected mine: Durgapur OC</h3>
<div class="kpis"><div class="kpi"><i>Compliance risk score</i><span>83 / 100</span></div><div class="kpi"><i>Green belt (norm 33%)</i><span>18%</span></div><div class="kpi"><i>Change since 2024</i><span>−6 pts</span></div>
<div class="kpi"><i>Coal dust indicator</i><span>High</span></div><div class="kpi"><i>Water iron-colour rise</i><span>Detected</span></div><div class="kpi"><i>Clear pixels</i><span>100%</span></div></div>
<span class="btn" style="background:#2f8a57">&#9654; Analyse this area</span><span class="btn">Refresh scores</span><span class="btn">Generate report</span><span class="btn">Download PDF report</span><span class="btn">Download GeoJSON</span></div>
<div class="card"><h3>AI inspection brief (optional layer)</h3><div class="brief">
<b>Why:</b> green belt is well below the 33% norm and downstream water is more iron-coloured than upstream.<br>
<b>Check on site:</b> 1. Sample water at the outfall. 2. Inspect haul-road dust suppression. 3. Measure plantation cover.<br>
<b>Could not assess:</b> pH or metal concentration.<br><span class="muted">▸ How this was verified</span></div></div>
<div class="note">These are satellite indicators for prioritising field inspection. They are not laboratory measurements or proof of a violation.</div>
</div></div>"""
render("01_dashboard_mockup", 1520, 960, css, body)

# ------------------------------------------------ 2. architecture
css = """
.layer{display:grid;grid-template-columns:165px 1fr;gap:14px;align-items:stretch;border-radius:13px;padding:12px;margin-bottom:0}
.name{font-size:14px;font-weight:600;display:flex;flex-direction:column;justify-content:center}
.name i{font-style:normal;font-weight:400;font-size:12px;color:#5b6776;margin-top:3px}
.row{display:flex;gap:11px}.row .box{flex:1}
.arrow{text-align:center;font-size:19px;color:#7a8696;height:27px;line-height:25px}
.a{background:#e7eef8}.b{background:#e4f1ea}.c{background:#fbeedb}.d{background:#efe9f8}.e{background:#fbe6e6}.f{background:#eceff3;border:2px dashed #8b96a5}
"""
def layer(cls, name, note, boxes):
    bx = "".join(f'<div class="box {d}"><b>{t}</b>{x}</div>' for t, x, d in boxes)
    return f'<div class="layer {cls}"><div class="name">{name}<i>{note}</i></div><div class="row">{bx}</div></div>'
A = '<div class="arrow">▼</div>'
body = ('<h1>System architecture</h1><p class="sub">Chandrapur Mine Environmental Compliance · solid = MVP · dashed = optional or Phase 2</p>' +
 layer("a","1. Data sources","free, open data",[("Sentinel-2 L2A","10 bands, 10–20 m<br>Microsoft Planetary Computer",""),("Mine outlines","OpenStreetMap polygons<br>for 5 open-cast mines",""),("Rivers","HydroRIVERS +<br>traced water reaches",""),("Land cover","ESA WorldCover 2021<br>(terrain DEM: Phase 2)",""),("Protected area","Tadoba-Andhari<br>Eco-Sensitive Zone","")]) + A +
 layer("b","2. Ingestion","rasterio, pystac",[("Scene search","Nov–Dec 2026 (live)<br>Nov–Dec 2024 (baseline)<br>&lt;15% cloud",""),("Cleaning","SCL cloud and shadow mask<br>−1000 DN offset<br>scale to 0–1 reflectance",""),("Median composite","per-band median on a common grid<br>EPSG:32644, 10 m, 3730 × 5908",""),("Vector build","mines, 500 m / 2 km buffers,<br>reaches, control forest<br><code>chandrapur_zones.gpkg</code>","")]) + A +
 layer("c","3. Analysis modules","pixel level",[("Module 1: Dust and green belt","NDVI, NDRE, VNIR albedo<br>coal-dust fraction, tree canopy mask,<br>tree stress vs trees far from mines",""),("Module 2: Water / AMD","MNDWI + AWEI water mask<br>B04/B02 iron ratio (scored),<br>NDTI turbidity and hue angle (shown),<br>pit-water pool flag",""),("Geospatial foundation model","Prithvi-EO-2.0-300M (IBM + NASA)<br>water segmentation,<br>cross-check for Module 2",""),("Module 3: Dump stability","DEM slope + InSAR<br>Phase 2","dash"),("Module 4: Encroachment","lease and forest boundary<br>Phase 2","dash")]) + A +
 layer("f","Optional models","NOT IN MVP<br>can plug in later",[("Dynamic World / WorldCover","ready-made 10 m land cover<br>cross-check for green belt","dash"),("SAM 2","automatic mine and pit boundaries<br>for Module 4","dash"),("Clay","satellite foundation features<br>for pit, dump, vegetation classes","dash"),("U-Net / SegFormer","coal and dump segmentation<br>once labelled data exists","dash")]) + A +
 layer("d","4. Fusion and scoring","deterministic, no LLM",[("Zonal statistics","pixel maps aggregated per mine and zone",""),("Upstream vs downstream","change in iron colour of the river<br>across each mine",""),("Compliance risk score","0–100 = 0.5 × land + 0.5 × water (MVP)<br>water = iron colour only<br>Low / Watch (50+) / Critical (80+)",""),("Uncertainty","Monte Carlo interval<br>“insufficient data” handling","")]) + A +
 layer("e","5. Delivery","works offline",[("Results","<code>compliance_scores.csv</code><br><code>compliance_scores.geojson</code>",""),("Streamlit dashboard","Folium risk map, layers,<br>ranking, per-mine scorecard,<br>live Analyse, refresh and report buttons",""),("PDF inspection report","fpdf2: cover + two pages per mine<br>(map, score, places to visit, zones)",""),("GIS export","GeoJSON for QGIS<br>and agency systems","")]) + A +
 layer("f","6. Agentic layer","OPTIONAL<br>reads results, never scores",[("Orchestrator","plain Python<br>self-correcting loop:<br>routes by reason, max 2 rounds","dash"),("Investigator agent","LLM with read-only tools:<br>get_scores, compare_baseline,<br>zone_stats","dash"),("Verifier agent","code checks + LLM<br>is it true to our data?<br>rejects invented numbers","dash"),("Reasoning agent","self-reasoning<br>what else could explain it?<br>checks against far-from-mine data","dash"),("Q&amp;A agent (chatbot)","answers questions about a mine<br>e.g. vegetation change since 2024<br>same read-only tools","dash"),("Inspection brief","cached JSON, shown in dashboard<br>and PDF only if present","dash")]))
render("02_architecture", 1600, 1250, css, body)

# ------------------------------------------------ 3. pipeline
css = """
.g{display:grid;grid-template-columns:repeat(4,1fr);gap:26px 46px}
.s{position:relative;background:#fff;border:1.5px solid #c9d1dc;border-top:6px solid var(--k);border-radius:11px;padding:12px 14px;font-size:13.5px;line-height:1.45;min-height:232px}
.s b{display:block;font-size:16px;margin-bottom:6px}
.s .n{font-size:12px;color:var(--k);font-weight:600}
.s .out{position:absolute;left:14px;right:14px;bottom:11px;border-top:1px solid #edf0f4;padding-top:7px;font-family:Consolas,monospace;font-size:11.5px;color:#34506f}
.s:not(.end)::after{content:'➜';position:absolute;right:-36px;top:96px;font-size:25px;color:#7a8696}
.opt{border-style:dashed;background:#f0f2f5}
"""
steps = [
 ("#2c66a8","STEP 1","Fetch satellite scenes","Query Sentinel-2 L2A over Chandrapur for Nov–Dec 2026 and Nov–Dec 2024, under 15% cloud.","29 live + 20 baseline scenes",""),
 ("#2c66a8","STEP 2","Clean each scene","Drop cloud, shadow and bad pixels using the SCL band. Remove the 1000 DN offset. Convert to reflectance 0–1.","clear pixels per scene",""),
 ("#2c66a8","STEP 3","Build composites","Take the per-pixel median of all clear observations, per band, on one 10 m grid. One image per year.","s2_live_10b.tif<br>s2_baseline_10b.tif",""),
 ("#2f8a57","STEP 4","Mask water first","Water = MNDWI &gt; 0.15 and AWEI_sh &gt; 0. Done before dust detection, because dark water looks like coal. Prithvi adds an AI cross-check.","m2_water.tif","end"),
 ("#c07c10","STEP 5","Module 1: land","Coal dust: bare, dark, not near water.<br>Green belt: NDVI ≥ 0.45, NDRE ≥ 0.30, trees only.<br>Stress: trees near mines vs trees far away.","m1_fcd.tif<br>m1_greenbelt.tif<br>m1_ndre_anomaly.tif",""),
 ("#c07c10","STEP 6","Module 2: water quality","On water pixels only: iron ratio (B04/B02), which is scored; turbidity (NDTI) and hue angle, which are shown but not scored. Pools of unusual water get a separate flag.","m2_ndti.tif<br>m2_fi_rb.tif<br>m2_hue_deg.tif",""),
 ("#7252b5","STEP 7","Aggregate per mine","Clip maps to each mine and its zones: a 500 m ring for land, two river stretches for water. Compare downstream water with upstream water. Too few pixels = insufficient data.","per-mine statistics",""),
 ("#7252b5","STEP 8","Score and rank","Risk score 0–100: half land (Module 1), half water (iron colour). With a 90% range. Category: Low, Watch (50+), Critical (80+).","compliance_scores.csv<br>compliance_scores.geojson","end"),
 ("#c44141","STEP 9","Dashboard","Risk map with layers, ranking table and a scorecard per mine. Shows saved results. An Analyse button reruns the analysis live on a mine or area. Buttons refresh the scores and make the PDF report. Runs offline.","Streamlit app",""),
 ("#c44141","STEP 10","Report","PDF inspection report: a cover page and two pages per mine (map, score, three places to visit with coordinates; the zones and the score arithmetic). Also a GeoJSON download.","inspection_report.pdf",""),
 ("#697586","STEP 11 · OPTIONAL","Agents investigate","Investigator drafts a brief, verifier checks the facts, reasoning agent asks what else could explain it. Failures loop back with a reason. A chatbot answers questions.","briefs/&lt;mine_id&gt;.json","opt"),
 ("#2f8a57","STEP 12","Field inspection","An officer decides what to inspect and takes samples. The system prioritises; a human confirms.","human in the loop","end"),
]
body = '<h1>End-to-end pipeline</h1><p class="sub">From satellite image to inspection priority · read left to right, row by row</p><div class="g">' + "".join(
 f'<div class="s {"opt dash" if e=="opt" else e}" style="--k:{k}"><span class="n">{n}</span><b>{t}</b>{d}<div class="out">{o}</div></div>' for k,n,t,d,o,e in steps) + "</div>"
render("03_pipeline", 1600, 890, css, body)

md = '''# Diagram sources

PNG versions are in this folder. Below are Mermaid versions of diagrams 2 and 3: paste into https://mermaid.live to edit or export. GitHub also renders them.

## Architecture

```mermaid
flowchart TB
  subgraph S["1. Data sources"]
    A1["Sentinel-2 L2A"]
    A2["OSM mine outlines"]
    A3["HydroRIVERS + water reaches"]
    A4["ESA WorldCover 2021"]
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
'''
(out / "diagrams.md").write_text(md, encoding="utf-8")
