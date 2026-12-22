# Power BI guide

1. Get data, Text/CSV: `data/official_miles_by_year.csv`, `data/lines.csv`, `data/states_today.csv`, `data/coverage_by_year.csv`.
2. **The curve.** Line chart: `year` across, `route_miles` up. The highest point is 254,037 in 1916.
3. **States.** Stacked bar chart of `states_today`: `state`, with `in_use` and `closed`. Sort by `closed`. Texas leads with 6,434 closed.
4. **Miles in use in a year.** Make a table `Years = GENERATESERIES(1830, 2026)` and the measure

```
Miles in use =
VAR y = SELECTEDVALUE(Years[Value])
RETURN CALCULATE(SUM(lines[miles]),
    FILTER(lines, lines[opened] <= y
        && (ISBLANK(lines[last_year]) || lines[last_year] >= y)
        && (ISBLANK(lines[last_recorded]) || lines[last_recorded] >= y)))
```

   It counts a line only while a record has it in use, so it drops after 1911, the last map of the whole network. Show it beside the official miles.
5. **The map.** Power BI's Azure Maps visual takes `data/us-railroads-lines.geojson` as a reference layer (Format, Reference layer).
