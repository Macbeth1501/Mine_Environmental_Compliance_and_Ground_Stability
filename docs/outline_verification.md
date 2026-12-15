# Mine Location Check (15 December 2026)

Do the placeholder outlines in `chandrapur_zones.gpkg` sit on the real mines? **For most of them, no.** Picture: `docs/progress/04_outline_verification.png` (red = mapped polygon, yellow dashed = current placeholder).

OpenStreetMap polygons are volunteer-mapped excavation areas, not legal lease boundaries. They were checked by eye against the Sentinel-2 image of 28 November 2026, where each traces a visible pit.

## Result per mine

| Mine | Current placeholder | Best evidence found | Confidence |
| :--- | :--- | :--- | :--- |
| **Durgapur** | Circle centred on town and a dark industrial yard; holds 34.5% of the mapped pit; centres 2.2 km apart | OSM way `62114555` "Western Coal Durgapur Coal Mine", 1,156.5 ha, centre 20.0197 N, 79.3164 E (the same way the SPDD cites); a search of OSM names also finds a Durgapur coal quarry at 20.0163 N, 79.3208 E. The config point (20.0081, 79.2989) comes from Global Energy Monitor, which labels it approximate | High |
| **Bhatadi** | Box lies north of the pit; holds 16.4% of the mapped pit | OSM way `981685476` "Western Coal Bhatadi Coal Mine", 292.2 ha, centre 20.0568 N, 79.2738 E; Global Energy Monitor point (20.0574, 79.2674) agrees. The box comes from clearance-document bounds (20°03'50"-20°05'36" N) and covers cleared land beside the pit, so it is probably the expansion block, which is part of the lease | High for the pit; lease shape unknown |
| **Ghugus** | Box on the town, 2.2 km east of the mine; holds 0% of it | OSM way `195858877`, coal quarry, 349.9 ha, centre 19.9382 N, 79.1002 E. Global Energy Monitor's "Ghughus" point (19.93825, 79.10006) lies inside it. The config longitude (79.12) is the town's, not the mine's | High |
| **Padmapur** | Circle on the large active pit, which belongs to Durgapur's polygon | Candidate: OSM way `985848588`, unnamed coal quarry, 100.6 ha, 20.0431 N, 79.3039 E, a water-filled quarry 0.7 km from Padmapur village. A WCL compliance report says Durgapur's acidic discharge is diluted in the quarry water of "Padmapur OCP", which fits an adjacent water-filled quarry. Global Energy Monitor's Padmapur point (20.0304, 79.3142) lies **inside Durgapur's polygon** | Low to medium |
| **Hindustan Lalpeth** | Box on farmland 2.2 km south of the nearest pit; holds 0% of it | Candidate: OSM way `101962668`, unnamed coal quarry, 118.5 ha, 19.9163 N, 79.3067 E, 1.1 km from Lalpeth dispensary. The box comes from clearance-document bounds and covers forest (67% vegetation), which fits the forest-land expansion in Reserved Forest Compartment 485. The mine could be either | Low to medium |

## Consequences
- **Durgapur and Padmapur are close neighbours, and the active pit seen under the Padmapur circle belongs to Durgapur.** If the water-filled quarry is Padmapur's, it is a mothballed site next to an active one, which affects its use as a comparison site.
- Several other mapped coal mines lie in the study area but outside the project's five: Sasti, Gouri Deep, Ballarpur, Penganga, Mugoli Nirguda, Makhali and D. Rayatwari. They explain the pits that carry no outline.
- Item 2 of ADHISHREE_SETUP.md (tracing from scratch) can start from these polygons instead.

## Not confirmed
- Lalpeth and Padmapur identification. Both official documents I tried (a forest-clearance file and the Padmapur public-hearing summary) did not open or had no readable text. Obtaining them would settle it.
- Actual lease boundaries. They are not public.

## Working server for OpenStreetMap data
The Overpass servers listed in `build_vectors.py` fail. `https://overpass.openstreetmap.fr/api/interpreter` and `https://maps.mail.ru/osm/tools/overpass/api/interpreter` worked. Query used:

```
[out:json][timeout:90];(way["landuse"="quarry"](19.5,79.0,20.2,79.5);relation["landuse"="quarry"](19.5,79.0,20.2,79.5););out geom tags;
```

OSM data is © OpenStreetMap contributors (ODbL); keep the credit wherever it is used.

## Sources
- OpenStreetMap, via Overpass and Nominatim
- [Global Energy Monitor: Durgapur](https://www.gem.wiki/Durgapur_Coal_Mine), [Padmapur](https://www.gem.wiki/Padmapur_Coal_Mine), [Bhatadi](https://www.gem.wiki/Bhatadi_Coal_Mine), [Ghughus](https://gem.wiki/Ghughus_Mine)
- [WCL Durgapur compliance report, 2023](https://docs.prod.westerncoal.in/Durgapur_OCM-2023.pdf)
- [Bhatadi Expansion executive summary, MPCB](https://www.mpcb.gov.in/sites/default/files/public_hearing/exe_summary/2024-04/Executive_Summary_of_Bhatadi_Expansion_OCP.pdf)
