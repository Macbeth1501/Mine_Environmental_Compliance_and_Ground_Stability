# Chandrapur Mine Environmental Compliance: Progress and Plan for 17 December

**Date:** 16 December 2026
**Team:** Rochan, Adhishree, Bhavna
**Next milestone:** Prototype presentation, Thursday 17 December, 4:00 PM

## 1. What we are building

A screening tool that uses free satellite imagery to check the environment around five open-cast coal mines in Chandrapur (coal dust, tree cover, water) and ranks the mines, so officers know which site to inspect first.

## 2. Progress so far

| Area | Status | Owner |
| :--- | :--- | :--- |
| Satellite imagery for Nov–Dec 2024 and 2026 (Sentinel-2, 10 m) | Done | Rochan |
| Module 1: coal and coal dust, green belt, tree health | Done | Rochan |
| Module 2: water mapping, turbidity and water-colour indicators | Done | Rochan |
| Accuracy check on 200 blind-labelled points | Done | Rochan |
| Cross-check of water detection with IBM–NASA's Prithvi model | Done | Rochan |
| Live analysis of any of the five mines, offline, about 1 second | Done, to be added to the dashboard | Rochan |
| Mine zones, river stretches, official Tadoba Tiger Reserve boundary | Done | Adhishree |
| Per-mine risk score and dashboard | First version working, fixes pending | Adhishree |
| Verification of the January 2025 pollution board notice and other sources | Done | Bhavna |

### Results to date

- **Accuracy.** When the system flags an area, it is correct 98% of the time for water, 100% for healthy tree cover and 73% for coal.
- **AI cross-check.** 92% of the water detected by Prithvi is also detected by our method.
- **Ghugus.** 29% of the tree cover that was green in 2024 is no longer green, compared with 6% away from the mines. Mining there has stopped, and the cause is not yet established.
- **Durgapur.** We found a muddy, unusually coloured pool on site that should be sampled. The Maharashtra Pollution Control Board issued this mine a show-cause notice in January 2025 over acidic water discharge.

## 3. Plan for tomorrow, 17 December

Code freeze is at **12:00 noon**. Everything after that is presentation preparation.

### Morning: finish the product

| By | Task | Owner |
| :--- | :--- | :--- |
| 9:00 | Add the live analysis button to the dashboard | Adhishree |
| 9:00 | Make the dashboard map work without internet | Adhishree |
| 9:30 | Dashboard and score corrections (water colour term, risk category cut-offs, coal threshold, Ghugus status) | Adhishree |
| 10:00 | PDF inspection report per mine, including GPS points for an officer to visit | Rochan |
| 10:30 | Improve coal detection by filtering out very small patches, and re-check accuracy on new points | Rochan |
| 11:00 | README and final documentation | Rochan, Bhavna |
| 11:30 | Full end-to-end test on the presentation laptop with Wi-Fi off, and fixes | Rochan, Adhishree |
| **12:00** | **Code freeze, final merge and version 1.0** | Rochan |

### Afternoon: prepare the presentation

| Time | Task | Owner |
| :--- | :--- | :--- |
| 12:00–2:00 | Final slides with results, screenshots, limitations and references | Bhavna |
| 12:00–2:00 | Record a backup video of the demo | Adhishree |
| 12:00–2:00 | Prepare answers to likely judge questions | Bhavna, Rochan |
| 2:00–3:30 | Two full rehearsals | All |
| 3:30–4:00 | Buffer, no changes | All |
| **4:00** | **Prototype presentation** | All |

## 4. What we will deliver at 4 PM

1. A working dashboard with the five mines, their maps and a provisional priority ranking
2. Live analysis of a mine during the demo, without internet
3. A PDF inspection report per mine
4. Measured accuracy figures and an AI cross-check
5. Slides and a backup demo video

## 5. Risks and how we will handle them

| Risk | Plan |
| :--- | :--- |
| The dashboard map currently needs internet to load | Priority fix for the morning. Fallback: static maps and the recorded video |
| A task is not finished by noon | Drop it from the demo and list it as next steps. The freeze does not move |
| Something fails during the live demo | Switch to the backup video |

## 6. Known limitations, which we will state in the presentation

- This is a screening tool. It cannot measure pH or prove that a mine has broken a rule.
- Accuracy was checked by one person on satellite imagery, with no field visit yet. The system misses a meaningful share of tree cover.
- The risk score is a transparent formula on top of the validated maps. The score itself is not yet validated.
- The boundaries of two mines (Padmapur and Lalpeth) are not yet confirmed.

## 7. After the hackathon

- Field and water sampling with MPCB to calibrate the risk score
- More mines and monthly monitoring
- Dump stability and lease encroachment modules
- AI agents that draft an inspection brief for each flagged mine
