# Financial dashboard release review

## Visual comparison

| Earlier financial charts | Updated financial charts |
|---|---|
| ![Earlier charts](screenshots/before.png) | ![Updated charts](screenshots/after.png) |

The chart heading now wraps outside the plot. Cost uses amber. The margin
chart carries the selected target. Restore charts recreates the plots while
keeping global filters. Reset filters also restores the chart state.

![Factory network](screenshots/factory.png)

The factory page previously failed to load external geographic shapes in the
test browser. It now plots five factory locations on local outlines. Source
credit goes to the U.S. Census Bureau, Geography Division, 2009 TIGER/Line
state data via bokeh_sampledata 2026.3. Outlines were simplified at 0.12
degrees and small islands omitted. Coordinates are illustrative for the
contiguous US. Do not use for legal boundaries or route distances.

The cost scatter groups identical observations across product, division,
sales, cost, profit, units and margin. Each hover gives the line count.
The SVG chart avoids reliance on WebGL. Waterfalls use categorical axes.
Values appear on hover and separately below the chart to avoid clipped labels.

## Financial checks

| Scope | Gross margin | Below 65% | Total individual gap |
|---|---:|---:|---:|
| All divisions | 65.91% | 9 of 15 | 1,990.74 |
| Chocolate | 67.45% | 1 of 5 | 20.67 |

Revenue 141,783.63 less cost 48,340.83 equals gross profit 93,442.80.
The selection includes 38,654 units. The leading five products account for
95.06% of positive profit. Lickable Wallpaper ranks first for investigation
and Kazookles second. Milk Chocolate is inside the 0.25 pp monitoring range.
The opportunity waterfall includes each gap once, even those monitored.
Closing a gap is hypothetical. The simulator holds product mix constant and
models proportional variable cost. Price increases and cost reductions are
alternative paths. For Lickable Wallpaper, a 1% price increase at fixed cost
and volume increases gross profit by 78.60 before demand effects.

## Performance observations

One local Chromium session per build, 1440 px, Streamlit already listening,
fresh Python process and page. Timings use the same Playwright milestones.
They include browser work and vary with machine load.

| Milestone in seconds | Previous | Updated |
|---|---:|---:|
| Insights heading visible | 3.96 | 4.29 |
| Overview CSV control and first Plotly SVG visible | 6.96 | 6.38 |
| Product page leaderboard visible after click | 3.96 | 3.37 |
| Kazookles search to updated record count | 0.66 | 1.52 |

The full overview milestone and product navigation improved in this run.
The insights heading and initial search took longer. First search includes
the newly filtered product detail. Repeated chart selections use bounded
caches. These are single-run observations, not hosting cold-start estimates.
The final CSV click-handling adjustment followed this timing run.

## Reproduction and limits

Use the README commands. The installer checks source versions and backs up
changed files. Python tests cover numerical identities, scoring, simulator
limits, filters, navigation, reset and the independent product evidence.
Browser review included all eight pages at desktop width and the overview
at 390, 768, 1024 and 1440 px. No horizontal overview overflow was measured.
Checked hover, chart restore, Chocolate, product search, price/cost/volume,
scenario target, CSV downloads and both pages of the overview PDF. A CSV
download error during rerender led to disabling unnecessary export reruns.
Retesting the snapshot, simulator, strategy and evidence downloads succeeded.

The test environment used the processed data. Original raw-file provenance,
new cloud deployment, every device and every possible filter combination
remain outside these checks. Check app logs and the deployed revision after
publishing. No revenue projections or margin scenarios are promises.
