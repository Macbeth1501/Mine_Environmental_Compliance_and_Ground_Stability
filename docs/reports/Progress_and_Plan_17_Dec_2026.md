# Chandrapur Mine Environmental Compliance: Progress and Plan

17 December 2026
Rochan, Adhishree, Bhavna

We are building a tool that looks at satellite images of five open-cast coal mines in Chandrapur and tells officers which mine to inspect first. We will present the prototype by 5 PM today, 17 December.

## What we have done so far

### Module 1: Coal dust and vegetation

We use Sentinel-2 images from the European Space Agency (10 m resolution, downloaded through Microsoft Planetary Computer), comparing Nov–Dec 2024 with Nov–Dec 2026. Land use comes from ESA WorldCover and mine boundaries from OpenStreetMap.

- Coal and coal dust are detected from how dark bare ground is in the visible and near-infrared bands (albedo).
- Healthy tree cover is mapped using NDVI and NDRE, the red-edge index.
- Tree health near a mine is measured by comparing its NDRE with trees more than 5 km from any mine.

### Module 2: Water

This runs on the same Sentinel-2 images.

- Pit lakes, ponds and rivers are detected using MNDWI and AWEI.
- On the water we find, we calculate NDTI for muddiness, the red/blue band ratio as an iron indicator, and the hue angle for water colour. Only the iron indicator goes into the score; muddiness and hue are measured and shown, because the hue angle is not corrected for the sensor.
- We cross-check the water detection with Prithvi-EO-2.0, a 300M parameter geospatial AI model from IBM and NASA, which we run locally on a laptop.

### Scoring and dashboard

Adhishree takes the maps from both modules, measures them around each mine and along the river above and below it, and turns that into a risk score per mine. The dashboard is working, including its map without internet and the live analysis. I have also built a live analysis feature that runs on any of the five mines in about a second, without internet.

Bhavna handled the research, including finding the official Tadoba Tiger Reserve boundary and the pollution board's notice to Durgapur mine.

## Results so far

- We checked the system on 400 random points, in two rounds of 200. When it flags something, it is right about 97% of the time for water and 100% for healthy trees. For coal it was right 73% of the time in the first round. After we ignored very small patches, which are mostly dark soil or shadow, it was right about 8 times in 10 on a fresh set of points.
- We built a PDF inspection report: a cover page with the ranking and one page per mine with a map, the numbers and three places for an officer to visit, each with GPS coordinates and a close-up picture.
- We wrote three explanation posters (the land module, the water module and how the score is calculated) and added a page per mine to the PDF report that shows the zones measured and every step of that mine's score. Checking the score formulas, we found that tree stress and the green belt partly count the same damage twice. It affects two mines by 1 to 2 points and does not change the ranking, so we have written it down as a proposed fix.
- All five mines currently rank Low (out of 100: Ghugus 17.6, Padmapur 14.2, Bhatadi 12.4, Durgapur 6.7, Lalpeth 2.5). The uncertainty ranges overlap, so the order is not firm. The score ranks mines for inspection; it is not a measurement of harm.
- 92% of the water Prithvi detects is also detected by our method.
- At Ghugus, 29% of the trees that were green in 2024 are no longer green, against 6% away from the mines. Mining there has stopped, so we want to look into the cause.
- At Durgapur we found a muddy, unusually coloured pool that should be sampled. This is the same mine that got a show-cause notice from MPCB in January 2025 for discharging acidic water.

## Still to do before presenting

Rochan:
- Done: README, a record of which inputs and code produced the results, and two dashboard buttons (refresh the scores, make the PDF report)
- We will also try to include the agent workflow: one agent drafts an inspection brief for a mine, a verifier agent checks it against our data, and a reasoning agent checks whether something else could explain the finding

Adhishree:
- Done: live analysis in the dashboard, the dashboard map without internet, and the score corrections (water score uses iron colour only, risk cut-offs 50/80, coal threshold, Ghugus status)
- Add the two new buttons to the dashboard

Together, we will test the full prototype end to end before presenting it.

## Planned next (not required)
- Screening beyond the 500 m ring: whether tree stress, dust and river colour fade with distance, and how far the signal reaches toward the Tadoba reserve. Labelled screening, not a forecast, because we have two dates and no field data.
- Fixes to the mine outlines and a clearer explanation that the red water colour can come from iron, red soil or algae.
- Extra tests, each adopted only if it improves accuracy: an assistant that answers questions from the results, and satellite foundation models.

## Current limitations

- It is a screening tool. It can point to a site worth inspecting, but it cannot measure pH or prove a violation.
- It still misses some tree cover.
- The boundaries of two mines, Padmapur and Lalpeth, are not confirmed yet.
