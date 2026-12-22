# US railroads, opened and closed, year by year

Railroad lines of the contiguous United States from 1826 to today, each with the years it opened and was last in use, or the two records they fall between, played through the years on one dark map: a line lights up as it opens and stays as an ember once closed. **Live version, with the video:** [getplotlay.com/showcase/us-railroads-by-year](https://www.getplotlay.com/showcase/us-railroads-by-year/)

![US railroads today: lines in use in gold, closed lines in red](visuals/map-hero.jpg)

[![Open in Plotlay](https://img.shields.io/badge/Open_in-Plotlay-1d4f91)](https://app.plotlay.io/?example=us-railroads-by-year&as=client)

## The numbers

| | Miles |
|---|---:|
| Route miles at the peak, 31 December 1916 (official) | 254,037 |
| Added from 1880 to 1890, the largest of any decade (official) | 70,335 |
| In use on this map today | 140,257 |
| Closed on this map | 113,941 |
| On this map in 1911 | 236,097 |
| Official in 1911 | 243,979 |

The map's miles are counted before step 5 below. The published lines, after it, come to 138,350 miles in use and 114,475 closed.

![Official route miles, 1830 to 1995](visuals/chart-miles.jpg)

## The lines

`data/us-railroads-lines.geojson` has 20,352 lines (WGS 84); `data/lines.csv` is the same table without the shapes.

| Column | Meaning |
|---|---|
| `opened` | Year it opened. With `not_there_in`, the first record of it |
| `not_there_in` | The last record without it, when the opening is known only between two records (two maps) |
| `last_year` | Last year in use. Blank: in use today. 2025 with `last_recorded`: gone by the 2026 network, no year recorded |
| `last_recorded` | The last record of it in use, when no closing year is recorded |
| `miles` | Length before simplifying |
| `state`, `source` | State at its middle; where the line comes from |

## How it was made

1. **Openings to 1911.** Jeremy Atack's railroads of 1826 to 1911 give each line and the year of the first map it is on. Where OpenHistoricalMap has a dated line on the same route whose year falls between that map and the one before, its year is used.
2. **Later openings, and lines those maps leave out.** OpenHistoricalMap's dated lines, one of any parallel tracks.
3. **Today.** The FRA's North American Rail Network. A line within 500 m of it, running the same way, is in use.
4. **Closings.** OpenHistoricalMap, Iowa DOT and Kentucky's Transportation Cabinet. OpenHistoricalMap dates marked arbitrary or approximate are not used, nor are round years (1900, 1901, 1940, 1960, 1980 and the like) with no source given. The Florida Keys line and the Milwaukee Road's western lines take their years from the histories named below.
5. **Lines.** Pieces with the same dates are joined, pieces under 2 miles take the dates of the longer line they join (3,987 miles), pieces under 0.45 miles are dropped (1,387 miles), and shapes are simplified to 260 m.
6. **The check.** `data/coverage_by_year.csv` and `data/coverage_by_state.csv` set the map beside the official figures.

![The map beside the official totals](visuals/chart-coverage.jpg)

To run it again, put Atack's shapefile in `src/atack/`, OpenHistoricalMap's railway ways for the United States (Overpass JSON with geometry) in `src/ohm-us.json` and state outlines in `src/states.json`, then run the numbered scripts in order from this folder.

## Files

| File | What |
|---|---|
| `data/us-railroads-lines.geojson`, `data/lines.csv` | The lines with their dates |
| `data/official_miles_by_year.csv` | Route miles 1830 to 1995 with their series, and today's rounded |
| `data/official_miles_by_state.csv` | Miles by state, 1860 to 1910 (Statistical Abstract 1911, table 168) |
| `data/coverage_by_year.csv`, `data/coverage_by_state.csv` | The map against the official figures |
| `data/states_today.csv` | Miles in use and closed by state |
| `notebook.ipynb` | The curve, the check and the states, from these tables |
| `powerbi/README.md` | A Power BI guide |
| `scripts/` | The steps above |
| `visuals/` | The map pictures and charts, drawn in Plotlay |

## Read it carefully

- About 71,000 miles have an opening dated to a year. About 170,000 are known to have opened between two maps.
- About 28,000 miles have a recorded last year. About 86,000 do not: they were on the maps of 1911 or later and are not in today's network.
- By state in 1911 the map runs from 87% to 114% of the official 1910 miles, except Oregon (135%) and North Dakota (120%).
- City transit, streetcars and yard tracks are left out. Alaska and Hawaii are not covered.
- Where two companies ran side by side and one line survives, the closed one can be counted as still in use.
- A line counts as in use while any train ran on it, freight or passenger.

## Sources and licences

- Jeremy Atack, "Historical Geographic Information Systems (GIS) database of U.S. Railroads for 1826 to 1911" (August 2015, revised October 2023), Vanderbilt University and NBER: "may be freely used by anyone provided that their source is properly noted and acknowledged as above".
- OpenHistoricalMap contributors, CC0. Elements tagged with a share-alike or non-commercial licence were left out.
- Iowa Department of Transportation, Iowa Rail Lines, CC0. Kentucky Transportation Cabinet, Abandoned Railroads in Kentucky, CC0.
- Federal Railroad Administration, North American Rail Network, October 2026, public domain.
- U.S. Census Bureau: Historical Statistics of the United States, Colonial Times to 1970, series Q 321 and Q 287; Statistical Abstract of the United States 1911, 1990 and 1999. Public domain.
- Florida Keys line: Library of Congress, Today in History, January 22. Milwaukee Road: HistoryLink essay 10999.
- Base map in the pictures: OpenStreetMap contributors, ODbL 1.0, tiles Protomaps.

Code: MIT (`LICENSE`). Data and pictures: `LICENSE-DATA`. Made with [Plotlay](https://www.getplotlay.com). Independent work using open data, not endorsed by any of these sources.
