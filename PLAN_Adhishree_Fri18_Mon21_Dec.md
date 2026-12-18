# Adhishree: plan for Friday 18 Dec and Monday 21 Dec 2026

Rochan is away on these two days and is back on **Tuesday 22 Dec**, then carries on from what is done here. This file says what to do, in what order, what to leave alone, and what to hand back.

The prototype was released on 17 Dec (`main` tag `v1.0`, `dev` tag `v1.0-dev`). The diagrams and posters stay as in v1 until Rochan updates them on Tuesday: do not edit them.

## Rules for these two days
1. **One branch per task**, named `adhishree/<task>`, made from the latest `dev`. Pull request into `dev` (GitHub offers `main` by default: change the base to `dev`). Never commit to `main` or `dev` directly.
2. **One author per commit.** No Co-Authored-By line and no AI attribution in commits or pull requests.
3. **Do not change the headline scores on `dev` on your own.** The Bhatadi outline (task F3) and the stress double-count fix (task F5) change the scores and the ranking. Build them, show before and after, and leave them switched off or on a branch. Rochan decides on Tuesday, because the posters, PDF report, diagrams and md files all have to change together.
4. **Never run `scripts/make_mock_outputs.py`** on a laptop that has the real rasters: it writes fake files to the same paths as the real ones.
5. **Never present mock or unvalidated numbers as real.** Everything new in tasks M1 to M3 is labelled "screening, two dates, uncalibrated".
6. **Never commit** `data/raw_stac/`, `data/outputs/`, `data/models/`, `.env` or any API key.
7. After each task: add an entry to `PROGRESS_LOG.md`; if you deviated from a plan, add a row to `DEVIATIONS.md` (your own section); keep your own notes of what you ran.
8. If a task is blocked or runs long, skip to the next one and write the reason in the hand-back. Do not leave a half-working feature on `dev`.

## Before you start (Friday morning)
- [ ] Pull the latest `dev` and check that the dashboard opens on your laptop.
- [ ] Get `data/raw_stac/` (about 1.2 GB: the two composites and WorldCover) and the latest `data/outputs/rasters/` from Rochan's Drive. Without these, the Analyse and refresh buttons and tasks F3, F5, M1 to M3 cannot run. **If you still do not have them on Friday morning, message Rochan before he leaves.**
- [ ] Check `data/validation/` has `labels.csv`, `points.csv`, `fresh_labels.csv`, `fresh_points.csv` (the 400 hand-labelled points; needed for the optional tests).

## Friday 18 Dec: make the current five mines more correct

| # | Task | Why | Files (yours unless noted) | Done when |
| :--- | :--- | :--- | :--- | :--- |
| F1 | **Say what "red" means** in the dashboard text. The red index (B04/B02) means "water that looks red-brown". It can come from iron oxide in acid drainage, red soil washed in, or algae; the colour alone cannot tell which. It is a flag for a site visit, not proof of iron or acid. | "Iron" overclaims. | Captions and help text in `app/scorecard.py`, `app/streamlit_app.py`, `app/map_view.py`. Do **not** change the score or formulas. Diagrams, posters and the PDF text stay for Rochan. | No visible text says the water "is iron" or "has acid"; the word used is "red-brown colour (iron index)". Dashboard loads for all 5 mines. |
| F2 | **Show "outline unconfirmed" for Bhatadi** (add `bhatadi_oc` to `UNCONFIRMED_MINES`). | Bhatadi's outline is the OSM pit (292 ha) plus a rectangular clearance-document box; 993 ha mapped against an 847 ha lease. The badge now covers only Padmapur and Lalpeth. | `app/scorecard.py` | Badge shows for Bhatadi. Scores unchanged. |
| F3 | **Bhatadi outline, three versions.** Run the score on (a) the current outline, (b) the OSM pit only, (c) the official lease if Bhavna has it. Report all three side by side. Do not replace the current outline on `dev`. | Rochan's test: pit only moves the land score from 24.9 to about 49.7 and the combined score from 12.4 to about 24.9 (Bhatadi would rank first, still Low). The decision is Rochan's on Tuesday; the numbers must be ready. | `config/aoi_mines.yaml` (new optional entries only), `src/fusion/zonal_stats.py`, a small script under `scripts/`; the same for Padmapur and Lalpeth if time allows | A table of the three versions per mine, with the 90% range, in `PROGRESS_LOG.md`. Current scores on `dev` unchanged. |
| F4 | **Confidence label follows the outline.** An unconfirmed outline cannot be labelled "High confidence". | The gpkg and config say Bhatadi "high", which is not honest. | `config/scoring.yaml` or `src/fusion/compliance.py` | Padmapur, Lalpeth and Bhatadi show a lower confidence. Scores unchanged. |
| F5 | **Stress double-count fix (DEV-S-22, "V2").** Measure tree stress only on trees that still pass the green belt. Build it behind a switch in `config/scoring.yaml`, **off by default**, and write the before and after for all 5 mines. | A stressed tree is counted twice (it leaves the green belt and also adds to stress). Rochan's test under the new formula: Ghugus 17.6 to 16.1, Durgapur 6.7 to 5.9, ranking unchanged. | `src/fusion/compliance.py`, `config/scoring.yaml` | With the switch off, the scores are identical to today (compare `compliance_scores.csv` byte for byte). With it on, they match Rochan's numbers above or you explain the difference. |
| F6 | **One dust-hectare rule.** The scorecard counts FCD above 0.5; the PDF report counts only patches of 25 pixels or more. Make the dashboard use the same function as the report (`dust_mask`), or label both clearly. | Two different hectare figures for the same mine confuse readers. | `app/scorecard.py`; `src/reporting/` is Rochan's: read only, do not edit | Dashboard and report give the same hectares for every mine, or a caption says why they differ. |
| F7 | **Fix the "none" class** (missed trees; right only 60% of the time) using the WorldCover tree mask, test only, no merge. | It is the weakest part of the accuracy table. | A scratch script. Rochan owns `src/modules/`; report the finding, do not edit those files. | A short note: how many of the missed trees WorldCover recovers on the labelled points. |

## Monday 21 Dec: one new capability, labelled "screening"

| # | Task | Why | Files | Done when |
| :--- | :--- | :--- | :--- | :--- |
| M1 | **Reach screening beyond 500 m: trees, dust, water, Tadoba.** For each mine, rings at 0 to 0.5 km (as now), 0.5 to 1, 1 to 2 and 2 to 5 km. Per ring: green-belt %, tree-stress anomaly, forest cover, coal-dust fraction. Along the nearest river downstream of each mine: the red-water index per distance step, and what lies near it (villages, farmland, the Erai intake). Tadoba: distance from each mine outline to the reserve boundary and the eco-sensitive zone (the KML is already in the repo from Q6), and whether a ring touches it. | The 500 m score says what happens at the fence. This asks whether the signal reaches the forest, the reserve or the river further out. Tree stress that fades with distance is evidence the mine is the cause; flat stress suggests drought or fields. The control forest area gives the comparison. | New: `src/screening/reach.py`, `scripts/run_reach.py`, output `data/outputs/reach_screening.csv`, panel `app/reach_view.py` (wire it into `streamlit_app.py` yourself). | Table for all 5 mines. Every table and map says: **"Screening of where the signal reaches and what is at risk. Not a forecast. Two dates, uncalibrated, no field data."** Overlapping rings of neighbouring mines are noted. The CRS (score) is untouched. |
| M2 | **Change over time, 2024 to 2026,** per mine: green belt, tree stress, dust hectares, red-water index. | Both epochs already exist, so it costs little. | New panel or an addition to `app/reach_view.py` | Table per mine. Caption: two dates only; season and weather can look like change (DEV-R-14: no year-to-year dust claims). |
| M3 | **More mines, only with a verified outline.** First check which candidates fall inside our grid (3730 by 5908 pixels, about 37 by 59 km, EPSG:32644). Candidate seen in the research: Dhuptala open-cast near Ballarpur (position not yet checked). An outline that is not verified is marked "outline unconfirmed". | Cheap inside the grid; a new satellite download if outside. Every new mine also needs labelled points before an accuracy can be quoted, so new mines are "experimental". | `config/aoi_mines.yaml`, `data/vectors/` (rebuild the gpkg with `build_vectors`) | Candidate list with inside/outside the grid. Add mines only if inside and the outline is checked on imagery; otherwise leave them out. |

## Optional: not required. Test first, adopt only if it works
Do these only after F1 to F6 and M1 to M3 are done. None of them may go onto `dev` unless it passes its test.

| # | Item | Test before adopting | Adopt only if |
| :--- | :--- | :--- | :--- |
| O1 | **Plain-language assistant** (design: SPDD 0.12). Reads the scores table and answers "why is Ghugus Low?". Rochan's plan used Gemini; Groq (online) or Ollama (on the laptop) are the options now. Using either instead of Gemini is a deviation (log it). Keep the API key in `.env`, never commit it. | Ask 20 test questions about the 5 mines. Count answers that contain a number not in our files. | Zero invented numbers in 20 questions. The verifier step rejects any number not found in our data. It only reads results and never changes a score. |
| O2 | **Clay** (satellite foundation model). Compare its features with our rules on the 371 usable labelled points. | Same points, same labels as our accuracy table. Needs a model download (check it is allowed on the machine). | It beats our water, tree and coal accuracy on the labelled points. Otherwise it stays a note in `PROGRESS_LOG.md`. |
| O3 | **SAM 2** for draft pit outlines. | Try it on 2 or 3 mines; compare with the OSM pit. | The drafts are close enough to help a person trace faster. Its output is never used directly: a person checks every outline. |

## Hand-back for Tuesday 22 Dec (write this at the end of Monday)
- [ ] One entry per task in `PROGRESS_LOG.md`: done, partly done or skipped, and why.
- [ ] Pull requests into `dev`, one per task, with notes on what changed. Do not merge F3, F5 or any change that moves the scores without Rochan.
- [ ] A short list: what is on `dev`, what is on a branch only, and what is blocked.
- [ ] The before and after tables from F3 and F5, and the candidate list from M3.
- [ ] A headless test: the dashboard opens with 0 errors for all 5 mines, both Update-results buttons work, the download button appears.
- [ ] Anything that Rochan has to redo: diagrams and posters (still v1), the PDF report text, and the md files once the Tuesday decisions are made.

## What Rochan does on Tuesday
- Decides the Bhatadi outline and the V2 stress fix, using your tables. If a score changes: update every md file, posters, PDF text and diagrams together.
- Regenerates posters, diagrams and the PDF report, adds "red = red-brown water colour, not only iron" to them, and merges what is ready.

## What others need to send
- **Bhavna:** the official lease boundaries for Bhatadi, Padmapur and Lalpeth (WCL Chandrapur Area, state mining department, Parivesh); the exact green-belt clause; a source for the Tadoba reserve boundary if the KML needs checking.
- **Rochan, before leaving:** `data/raw_stac/` and the latest `data/outputs/rasters/` on Drive.
