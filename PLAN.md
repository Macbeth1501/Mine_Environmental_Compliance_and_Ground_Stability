# Delivery Plan: prototype presentation on 17 Dec 2026, by 17:00 (was 16:00, DEV-S-23)

Three people: **Rochan** (imagery to rasters, PDF report, integration), **Adhishree** (polygons and rasters to scores, full dashboard), **Bhavna** (research and documentation). Who owns which file: SPDD 0.4. Who waits on whom: SPDD 0.10.

**Deadline: Thu 17 Dec, by 17:00 (5 pm), prototype presentation** (changed from 16:00, DEV-S-23). The 12:00 code freeze was not kept: work continued on 17 Dec after Adhishree's PR #23. Order now: Wi-Fi-off run with Adhishree at 15:00, then merge `dev` into `main` and tag `v1.0`, then present. The schedule tables below are the 16 Dec plan, kept as history.

Branches (SPDD 0.11): personal branch `<name>/<task>` from `dev`, pull request into `dev`, Rochan verifies and merges `dev` into `main`. Never commit directly to `main` or `dev`.

Rules: one step at a time; each person edits only their own files; one author per commit; small pull requests; update `PROGRESS_LOG.md` and `DEVIATIONS.md` after each step; if the design changes, update `docs/diagrams/`; a missing optional file is skipped, never a crash. If a block slips, use the cut list at the bottom instead of moving the freeze.

## Already done (as of 16 Dec, evening)
- Live (Nov-Dec 2026) and baseline (Nov-Dec 2024) Sentinel-2 composites for the full area.
- Mine outlines from OpenStreetMap (Padmapur and Lalpeth still unconfirmed), river reaches, official Tadoba boundary.
- Module 1 and Module 2 run on the full area, both years. Accuracy measured on 200 labelled points.
- Prithvi run on our images as a cross-check for water.
- Per-mine risk scores and a first dashboard on real data.
- Live Analyse function for the five mines.

## Status on 17 Dec (evening, after the demo)
- **Released:** the demo was given on 17 Dec. `dev` was merged into `main` by pull request #13 (merge commit `c6c34a8`, 17:43); `main` and `dev` have identical content. Tags: `v1.0` (annotated, on `main` at `c6c34a8`) and `v1.0-dev` (on the `dev` tip `d835376`).
- **Done today (Rochan):** coal small-patch filter and a second accuracy round; PDF inspection report (cover plus two pages per mine); rings and river stretches drawn in Analyse; three posters; formula update after PR #23 (report, posters, diagrams and md files); README; run manifest; dashboard action buttons (`app/actions.py`); `run_report` now writes to `data/outputs/reports/` so the download button finds it.
- **Done today (Adhishree, PR #23):** water score is the iron term alone, cut-offs 50/80, dust hectares at FCD 0.5, Ghugus "coal exhausted", offline map, Analyse in the dashboard, unusual-water and unconfirmed-outline badges.
- **Reported by Adhishree (not yet verified by Rochan):** dashboard changes pushed to `dev` as commit `12ea941`: `app/actions.py` wired in, duplicate `st.stop()` cleaned up, the "?" encoding fixed, offline map and scorecard. Adhishree needs the `data/raw_stac/` folder (the two composites and WorldCover) to run the Analyse and refresh buttons on their laptop; Rochan's laptop has it, so the full live demo runs on Rochan's.
- **Open:** Rochan pulls `dev` and checks the dashboard (scores Ghugus 17.6, Padmapur 14.2, Bhatadi 12.4, Durgapur 6.7, Lalpeth 2.5; Analyse; both Update-results buttons; download button after the PDF); make the repository private (check the competition rules first); share `data/raw_stac/` with Adhishree; Bhavna's references (real links) and slides; the agent layer (optional, not started); the V2 stress fix (DEV-S-22) is still only proposed.

## Quality items to close before new features

| # | Item | Now | Target | Owner | By |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Q1 | Module 1 on the full area, both years | **Done 16 Dec 08:00.** Uncalibrated; findings for Q2-Q5 in `PROGRESS_LOG.md` | Rasters for both years, checked at all 5 mines | Rochan | 16 Dec 12:00 |
| Q2 | NDRE stress reference | **Done 16 Dec.** Trees compared with trees far from any mine (DEV-R-10); control polygon no longer needed | Real `upwind_forest_control` verified and used | Adhishree (polygon), Rochan (run) | 16 Dec 13:00 |
| Q3 | Coal dust | **Done 16 Dec.** End members measured, current values kept; black soil tested (0.63% false flags); no year-to-year dust claims (DEV-R-14). Ash pond inconclusive | `a_coal` / `a_soil` measured on our composites; false positives checked | Rochan | 16 Dec 15:00 |
| Q4 | Green belt | **Crops removed 16 Dec** (restricted to WorldCover trees). No measured accuracy until Q9 | Thresholds checked at all 5 mines, cross-checked with WorldCover | Rochan | 16 Dec 16:00 |
| Q5 | Padmapur and Lalpeth outlines | Low confidence. Lalpeth cut to the pit only on 16 Dec (DEV-S-17). Research of 16 Dec did not confirm either (Padmapur point is inside Durgapur, Lalpeth box is farmland): keep the "unconfirmed" label | Confirmed or corrected; if neither, labelled "unconfirmed" in the product | Bhavna (research), Adhishree (polygons) | 16 Dec 15:00 |
| Q6 | Tadoba ESZ boundary | **Done 16 Dec.** KML from chanda.nic.in, source verified by file id | Official boundary on the map, or clearly labelled placeholder | Bhavna (source), Adhishree (map) | 16 Dec 15:00 |
| Q7 | Bank-ochre ("rust crust") rule | **Decided 16 Dec: dropped from the MVP** (DEV-S-16) | Decision: fix with a water gate and iron ratio, or remove from the MVP (recommended: remove) | Rochan | 16 Dec 13:00 |
| Q8 | Prithvi on our imagery | **Done 16 Dec.** 73% overlap with our water map at the 5 mines; 92% of Prithvi's water is also ours | Run on the composites, agreement with MNDWI/AWEI mask reported | Rochan | 16 Dec 18:00 |
| Q9 | Measured accuracy | **Done 16-17 Dec.** 400 blind-labelled points in two rounds: right when flagged: water 96-98%, trees 100%, coal 73% then 81% (86% with the 25 px small-patch filter, now on). Misses trees; area-weighted overall 62% then 71% | About 200-300 hand-labelled points; precision and recall for water, coal, vegetation; labelling method stated | Rochan, with Adhishree | 16 Dec 22:00 |
| Q10 | Score design questions | **Open 17 Dec** (decide with Adhishree): (a) stress counted twice with the green belt, fix tested, see DEV-S-22; (b) pit lakes are outside the water score, kept as a separate sample-recommended flag (decided 17 Dec); (c) hue term: **resolved 17 Dec**, removed from the score by Adhishree (PR #23); hue is still measured, shown, and one of the three acid-alert conditions; (d) dust term blunt (90th percentile); (e) band cut-offs: **resolved 17 Dec**, now 50/80 in code and design | Technical_details section 24. If any formula changes, update every md file, the report and the posters (`python -m scripts.make_posters`) | Rochan, Adhishree | after the demo |

## Handoffs

| # | From | To | What | Needed by | If late |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H1 | Adhishree | Rochan | Results schema and mock results file | Done | n/a |
| H2 | Rochan | Everyone | `s2_live_10b.tif`, `quality_clear.tif` | Done | n/a |
| H3 | Adhishree | Rochan | Water reaches and outfall polygon | 16 Dec 13:00 | Module 2 is checked at the pit sumps only |
| H4a | Rochan | Adhishree | Real `m1_*` rasters (sent over Drive) | 16 Dec 14:00 | Adhishree stays on mocks |
| H4b | Rochan | Adhishree | Real `m2_*` rasters (sent over Drive). **Built 16 Dec, `3_module2_rasters.zip`; plus pool screening `m2_water_pools.geojson`** | 16 Dec 21:00 | Scores run with Module 1 only, water shows "insufficient data" |
| H5 | Adhishree | Rochan, Bhavna | Real `compliance_scores` | 17 Dec 10:00 | PDF, scorecard and slides use what exists, anything mock labelled as mock |
| H6 | Bhavna | Adhishree | TATR boundary source and research on the mines | 16 Dec 12:00 | Placeholder boundary stays, labelled as placeholder |

## Day 1: Wed 16 Dec

| Time | Rochan | Adhishree | Bhavna |
| :--- | :--- | :--- | :--- |
| **08:00-13:00** | Q1 Module 1 full run; WorldCover, DEM and slope; Q7 bank-ochre decision | Water reaches and outfall (**H3**); Q2 control forest; zonal statistics on mocks | MPCB notice; TATR source; Padmapur and Lalpeth research (**H6** by 12:00) |
| **13:00-18:00** | Send Module 1 rasters (**H4a**); Q3 dust calibration; Q4 green belt; Q8 Prithvi; start Module 2 | Q5 outlines, Q6 boundary; score and risk categories; first dashboard on real Module 1 data | References and data sources; slide draft |
| **18:00-22:00** | Module 2 full run (**H4b** by 21:00); Q9 validation | Map layers and scorecard; Monte Carlo interval; Q9 labelling with Rochan | Demo script; README text |
| **22:00** | **Merge point:** all open pull requests into `dev`; Rochan runs the verification gate and merges `dev` into `main` | | |

End of day 1: the whole chain runs at least once on real data, even if it looks rough.

## Day 2: Thu 17 Dec

| Time | Rochan | Adhishree | Bhavna |
| :--- | :--- | :--- | :--- |
| **08:00-10:00** | PDF report | Real scores with Module 2 (**H5** by 10:00) | Judge Q&A sheet |
| **10:00-12:00** | PDF with real results; sanity checks; hardware profiling; bug fixes | Real results in dashboard; download buttons; offline cache; bug fixes | Slides with real numbers and screenshots |
| **12:00** | **Code freeze.** Rochan verifies `dev`, merges into `main`, tags `v1.0` | | |
| **12:00-14:00** | Offline (Wi-Fi off) test on the presentation laptop | Record the dashboard walkthrough | Demo video; final slides |
| **14:00-15:30** | Full rehearsal, at least twice, with judge questions | Full rehearsal | Full rehearsal |
| **15:30-16:00** | Buffer. No changes | Buffer | Buffer |
| **16:00** | **Prototype presentation** | | |

## Open items (no blockers)
- MPCB 14 Jan 2025 notice (Bhavna). **Found and verified 16 Dec:** `docs/research/mpcb_notice_2025-01-14.pdf`. Can stay in the demo script, described as a show-cause notice.
- Make the GitHub repository private (Rochan), after the submission rules are checked.
- **Bhatadi outline (found 17 Dec):** the polygon is the OSM pit (292 ha) plus a rectangular box from a clearance document. Using the pit alone would move its land score from 24.9 to about 49.7 and its combined score from 12.4 to about 24.9 (first place, still Low). Decide: keep and label "outline partly unconfirmed", or switch to the pit alone as was done for Lalpeth (DEV-S-17). Owner: Adhishree (polygon), Rochan (report, posters, docs). Lease shape research: Bhavna.

## Run analysis on a mine or area (added 16 Dec)
The user picks a mine or draws a box, presses Analyse and sees vegetation, tree change, dust or water computed live. Design: SPDD 0.12a.

| Step | What | Who | Done by |
| :--- | :--- | :--- | :--- |
| 1 | Analysis function: area in, maps and numbers out, for the 5 mines. **Done 16 Dec**, `src/analyse.py` | Rochan | 16 Dec 22:00 |
| 2 | Analyse button and result panel in the dashboard | Adhishree | 17 Dec 09:00 |
| 3 | Same thing for a box drawn on the map | Rochan + Adhishree | 17 Dec 10:00 |
| 4 | Test with Wi-Fi off; hide the button if it is not reliable | Both | 17 Dec 12:00 |

Comes before the agentic layer. If behind, drop step 3 first, then the whole feature; the precomputed dashboard does not depend on it.

## Optional, only if time permits: agentic inspection briefs
**Update 17 Dec:** moved to optional task O1 for 18/21 Dec (see above); test first, build only if it works; Groq or Ollama replace Gemini (DEV-S-24).
An extra layer on top of the finished project: an investigator agent drafts a short inspection brief per mine, a verifier agent checks it against our data and a reasoning agent checks whether something else could explain it, with a plain-Python orchestrator running the self-correcting loop between them. A fourth Q&A agent (chatbot) answers typed questions about a mine. Design: SPDD 0.12.

**The project works with or without it.** Nothing in the schedule above depends on it, and no task above waits for it.

Start only if real scores are showing in the dashboard by **08:00 on 17 Dec**; otherwise it becomes a roadmap slide.

| Phase | What | Who | Time |
| :--- | :--- | :--- | :--- |
| A | Investigator with two read-only tools, one mine, in the terminal | Rochan | 1.5 h |
| B | Verifier, reasoning agent and self-correcting loop, all five mines | Rochan | 2.5 h |
| C | Show the brief in the dashboard and PDF, only when its file exists | Adhishree (dashboard), Rochan (PDF) | 1 h |
| D | Q&A chatbot on the same tools, after A-C work | Rochan (agent), Adhishree (chat box) | 1.5 h |

It does not move the 12:00 freeze. If it is not working by then, it is left out.

## After the demo: what to do for a correct, accurate judgment (added 17 Dec)

**A. Fix the Bhatadi outline first** (found 17 Dec: OSM pit 292 ha plus a rectangular clearance-document box, 993 ha mapped vs 847 ha lease; pit alone would move land score 24.9 to about 49.7)
1. Get the official lease boundary (WCL Chandrapur Area, state mining department, Parivesh clearance portal). Owner: Bhavna asks, Adhishree loads it.
2. Decide what "the mine" means for the score (pit and dumps, or whole lease). Bhavna confirms the exact green-belt clause, which is still unverified.
3. Trace the real working footprint (pit, dumps, haul roads) on finer imagery and compare with the OSM pit.
4. Re-run the score on each outline version (pit only, pit plus box, official lease) and report all three, so outline uncertainty is measured.
5. Do the same for Padmapur and Lalpeth (already unconfirmed).

**B. Make the score defensible**
1. Compare scores with real measurements: MPCB and CPCB water quality (pH, iron, turbidity) for the Erai and Wardha stretches; field samples at the places the report recommends, starting with the Durgapur pool; check whether higher scores go with worse readings.
2. Replace guessed weights (50/30/20), the 33% target and the 0.25 and 2.5 scales with values from expert review or a fitted check.
3. Put all uncertainties in the 90% range: outline choice, labelling error, threshold choice (today: random noise of about 4 points only).
4. Make the confidence label depend on outline confidence: an unconfirmed outline cannot be "High confidence".

**C. Strengthen each measure**
- Water: add a turbidity control or second indicator (the iron index also rises with mud); test more dates (monsoon, summer); decide how pit water enters the score.
- Dust: replace the 90th-percentile rule with an area-based measure; check shadows and the fly-ash pond; use more than one date; compare with wind direction.
- Trees and green belt: improve the tree mask (it misses trees: 'none' class only 60% right); fix the double counting (V2, DEV-S-22); use finer imagery.
- Time: move from two dates to a series so season and weather do not look like change.

**D. Make the checking trustworthy**
1. A second person labels the points independently on finer imagery, so labeller agreement can be measured.
2. More points per mine, with accuracy shown per mine, not pooled.
3. An MPCB or WCL environmental officer reviews the top three places in each report.
4. Record the Sentinel-2 scene IDs in the manifest (empty today).

**E. How to word results until then:** "screening ranking for inspection", never a compliance verdict; show the 90% range and the outline confidence next to every score; do not present a rank difference as real when ranges overlap.

## Friday 18 Dec and Monday 21 Dec: Adhishree's two days (added 17 Dec)
Rochan is away on these days and is back on **Tuesday 22 Dec**. Full task list, rules and hand-back: `PLAN_Adhishree_Fri18_Mon21_Dec.md`. The diagrams and posters stay as in v1 until Rochan updates them on Tuesday.

**Friday 18 Dec: make the five mines more correct**
- F1: dashboard text says "red-brown water colour (iron index)", not "iron" or "acid" (an iron ratio cannot tell iron oxide from red soil or algae). F2: "outline unconfirmed" badge for Bhatadi. F3: Bhatadi scored with three outlines (current, pit only, official lease), side by side. F4: confidence label follows outline confidence. F5: stress double-count fix (DEV-S-22) built behind a switch, off by default. F6: one dust-hectare rule for dashboard and report. F7: test the WorldCover tree mask on the "none" class.
- Anything that moves the headline scores (F3, F5) is not merged until Rochan decides on Tuesday.

**Monday 21 Dec: one new capability, labelled screening, not forecast**
- M1: reach screening beyond 500 m, for trees and green belt, dust, the river downstream, and distance to the Tadoba reserve and its eco-sensitive zone (rings 0.5-1, 1-2, 2-5 km). M2: change over time 2024 to 2026 per mine. M3: more mines, only inside our grid and with a verified outline.

**Optional, not required: test first, adopt only if it works** (only after the above)
- O1: plain-language assistant on Groq or Ollama (zero invented numbers in 20 test questions, or it is dropped). O2: Clay features (adopt only if they beat our accuracy on the 371 labelled points). O3: SAM 2 for draft pit outlines (a person checks every outline).

**Tuesday 22 Dec (Rochan):** decide Bhatadi and V2 from Adhishree's tables; regenerate diagrams, posters and the PDF with the red-water wording; merge what is ready. If a score changes, update every md file, the posters, the PDF text and the diagrams together.

## Future scope (not for this prototype)
- Module 5: track solar panels around Chandrapur to study the effect of coal dust on them. Details: SPDD 0.13.
- Module 6: soil contamination (coal dust vs black soil, acidity, heavy metals) and the impact on farmland and other vegetation. Proposed by Adhishree. Needs lab data. Details: SPDD 0.14.

## Cut list (apply in this order if behind)
0. Agentic inspection briefs.
1. Bank-ochre rule.
2. Tile engine and hardware profiling.
3. Spectral diagnostics tab and before/after swipe.
4. Monte Carlo confidence interval (show the score only).
5. Reduce Q9 to water and vegetation only.
6. Prithvi layer (MNDWI/AWEI only).

**Never cut:** common grid and contract, water-first dust gate, Module 1 and Module 2 rasters, five-mine ranking, "insufficient data" handling, the satellite-triage disclaimer, the offline run, the rehearsal.
