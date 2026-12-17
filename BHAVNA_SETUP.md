# Bhavna: Task Guide

Project: Chandrapur Mine Environmental Compliance and Ground Stability. The project uses satellite images to check five open-cast coal mines near Chandrapur for coal dust, green-belt loss and acid mine drainage, scores each mine and shows the result on a dashboard.

## What you own

You own **research and documentation** for the project.

| Area | Deliverable | File |
| :--- | :--- | :--- |
| **MPCB notice** | Does the 14 January 2025 notice to WCL Durgapur (`No. MPCB/ROC/TB/PD/B-2501140004`) exist as described? Link or PDF if yes, where you searched if no | `docs/research/mpcb_notice.md` |
| **Tiger reserve boundary** | Where to download the official Tadoba-Andhari (TATR) Eco-Sensitive Zone boundary, ideally as a KML file. Start at the [Chandrapur district page](https://chanda.nic.in/en/tadoba-andhari-tiger-reserve/) | `docs/research/tatr_boundary.md` |
| **The five mines** | For each mine: operator, active or closed, area, nearest river, news or official reports. Especially: are we looking at the right pit for **Padmapur** and **Hindustan Lalpeth**? | `docs/research/mines.md` |
| **Sources** | Datasets and regulations we cite, each with a working link | `docs/research/references.md` |
| **Pitch** | Slides, demo script, demo video, judge Q&A sheet | `docs/demo/` |
| **README** | What the project does, in plain language, with screenshots. Ask Rochan for the run commands | `README.md` |

## Before you start
Read, in this order:
1. `PLAN.md`: the schedule up to the presentation.
2. SPDD sections 1.1 and 2.1: the problem and the five mines.
3. `docs/outline_verification.md`: what we already know about the mine locations.

## How to add your work
You can do all of it on github.com:
1. Open the repository and switch the branch dropdown from `main` to `dev`.
2. **Add file** > **Create new file** (or **Upload files**). Type the path, for example `docs/research/mines.md`.
3. Choose **Create a new branch for this commit and start a pull request**, and name it `bhavna/<task>`.
4. Check that the pull request goes into **`dev`**, then create it. Rochan reviews and merges.

If you prefer to write in Google Docs first, that is fine; move the final text into the files above.

## Your task order

The prototype presentation is on **17 Dec at 16:00** (**update 17 Dec: now by 17:00, DEV-S-23**).

| By | Task |
| :--- | :--- |
| 16 Dec 12:00 | TATR boundary source, and whether we have the right pits for Padmapur and Hindustan Lalpeth. Send both to Adhishree |
| 16 Dec 15:00 | MPCB notice check; notes on the other three mines |
| 16 Dec 18:00 | References and slide draft |
| 16 Dec 22:00 | Demo script and README text |
| 17 Dec 10:00 | Judge Q&A sheet |
| 17 Dec 12:00 | Slides with real numbers and screenshots (from Rochan and Adhishree) |
| 17 Dec 14:00 | Demo video and final slides |
| 17 Dec 14:00-15:30 | Rehearsal with the team |

## Rules
- Every factual claim needs a source link. If you cannot find one, write "not verified".
- Do not put a number in the slides or README that did not come from a source or from our results. Ask if unsure.
- Our results are satellite indicators for prioritising inspections. They are not laboratory measurements and not proof of a violation; keep that wording in the slides.
- If something takes more than 20 minutes to find, message the group and move to the next task.
