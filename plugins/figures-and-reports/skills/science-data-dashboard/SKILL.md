---
name: "science-data-dashboard"
description: "Build a self-contained, offline HTML dashboard that reports a scientific analysis with every number traceable to its source table. Use when results from several analyses (models, tests, simulations, QC) must be shown together for a scientist to explore and share; when a dashboard, results explorer or interactive report is requested; or when an existing report must prove that its numbers match the code that produced them. Covers the data contract between analysis code and the page, number provenance (every printed value inserted from a named table row and re-verified by a check script), embedding tables and Plotly for offline use, section layout (take-home, figure, method, caution), validation and provenance panels, and a headless test that runs every plot and menu option. Not for marketing or business KPI dashboards."
---


# Science data dashboard

A scientific dashboard is a report a reader can explore. Its value rests on one property: every number
on the page is the number the analysis produced. Marketing dashboards optimise for glanceable metrics;
this one optimises for traceability, stated methods and stated limits. Write it to
`kays-analysis-report-standards` and `kays-writing-style` when the reader is Roland Kays.

Reference build (Kays yard/woods camera traps, Nov 2026): 12 sections, 17 interactive plots, about 5,800
tracked numbers, 17 MB single HTML file, built by `templates/build_dashboard.py`.

## 1. The data contract: analyses write tables, the page only reads them

Every analysis (yours or a sub-agent's) delivers:

1. **A long-schema results CSV**, one row per subject x test x contrast, with exactly these columns:
   `track, species (or subject), test, contrast, estimate, ci_low, ci_high, units, p_value, n_events,
   n_camera_days (or n_units), method, interpretation, script`. Rows for tests that could not be fitted
   stay in the table with a blank estimate and the reason in `interpretation`; the page then says
   "not assessed" instead of silently omitting the test.
2. **Tidy curve tables** for anything drawn as a line or band (long format, a key column per selector).
3. **The scripts** that regenerate both, and a methods file.

`estimate` must be on a readable scale (percent per year, rate ratio, hours, proportion) and `units`
must say which. Formatting on the page is chosen from `units`.

**Counts quoted in prose ("7 of 8 species differed") are results too.** Compute them in a small
`derive` script that writes `derived_summary.csv (metric, value, note)`; never count in the page code
or by eye. The same goes for QC summaries (`qc_summary.csv`).

## 2. Number provenance

`build_dashboard.py` provides `P.num(source, where, column, fmt)` and `P.txt(source, where, column)`.
Each call looks up exactly one row (`where` is a dict of key columns; zero or two matches is a build
error), formats the value, wraps it in `<span class="num" id="pN" title="source: column">`, and appends
a provenance record. Every number in prose, take-home boxes and tables goes through `P.num`;
every text cell copied from a table (methods, contrasts, notes, scenario names) goes through `P.txt`,
because text cells contain numbers too.

`check_dashboard.py` then, from the HTML alone:
- re-reads every source CSV, re-selects each recorded row, re-formats it and compares with the printed text;
- confirms each span in the page carries exactly the recorded text;
- confirms every embedded plot table hashes to its current source file and has the same shape;
- lists every number-like token in the visible prose that is NOT inside a tracked span.

The last check is what catches hand-typed numbers. Keep a `method_constants` dict in the config
(30-minute interval, 95% interval, 199 replicates, thresholds) with a reason for each; anything else it
reports is a bug. In the reference build it caught a hand-typed camera spacing (14.8 m; computed 14.7 m),
"about 450 events" paraphrased from a simulation note, and numbers inside method strings.

Plots read only from tables embedded verbatim (`<script id="data" type="application/json">`, pandas
`to_json(orient='split')`) with their SHA-256 in `<script id="hashes">`. A plot cannot show a value its
source does not contain. If a table is too big to embed, derive a rounded copy with a script and make
the copy the source; do not round inside the page.

## 3. Page structure

One file: inline CSS, inline Plotly (`plotly/package_data/plotly.min.js` from the Python package,
about 4.9 MB, tag it `<script id="plotlyjs">`), inline app JS, embedded data. Sections, in this order:

1. **Key findings**: 5-8 numbered sentences, each a finding with its number and where to look.
   Then one caution box with the design limit that governs everything (here: two cameras, n = 2).
2. **Data and QC**: the sampling timeline, effort, and each cleaning rule as a method box with the
   counts it removed. State rules as they are now, not as a history of fixes.
3. **Explorer**: one subject selector driving every per-subject plot, plus a card listing all tests for
   that subject (rendered once per subject, shown or hidden by the selector).
4. **One section per question**, each built as: take-home box (tracked numbers), then figure, then caption
   (what is plotted, how computed, how to read it), then method box (question, model, assumptions,
   how the interval was made), then caution box (where it fails), then the full results table.
5. **Validation**: simulation-recovery tables (true value, mean estimate, bias, coverage), and a plain
   description of the provenance check and the headless test.
6. **Glossary**, then **Provenance** (every source table with rows and hash, every script).

Write each figure title as a statement of what the plot shows; put the qualifier that matters in the
title, not only in the caption. Mark low-support points (open grey markers, "fewer than 10 camera-days")
and never plot missing effort as zero. Empty panels must say why in their title ("fewer than 100
events, no seasonal model").

## 4. Build, test, iterate

```
python dash_prep.py <qc_dir> dash/          # small derived tables for the page
python dash_derive.py dash/                  # counts and extremes quoted in prose
python build_dashboard.py dash/config.json dash/report.html
python check_dashboard.py dash/config.json dash/report.html   # exit 1 on any mismatch
node test_dashboard.js dash/report.html      # exit 1 on any JS error or undrawn plot
```

`config.json` lists `sources` (name to CSV path), `embed` (names embedded for plots), `section_modules`
(Python files exec'd in order, each calling `section(id, title, html)`), `section_order`, and
`method_constants`.

**Headless test without a browser.** Headless Chrome aborted inside the sandbox (exit 134, with and
without `--no-sandbox`). `test_dashboard.js` uses jsdom with a stub `Plotly.newPlot` that records each
call, fires `load`, sets every `<select>` to every option, and reports script errors, plot divs never
drawn, and plots whose traces are all empty. Install with `npm install jsdom --cache ./.npmcache` (the
user's `~/.npm` was root-owned). It caught a real bug on its first run: see 5.1.

The JS test does not check appearance. Tell the user which views to look at.

## 5. Pitfalls met in the reference build

1. **Element id collisions are silent.** A section with `id="data"` shadowed the embedded
   `<script id="data">`; `getElementById` returned the section, `JSON.parse` failed, and every plot
   was blank. The builder now refuses section ids in a reserved set (`data, hashes, provenance,
   plotlyjs`); the guard then caught a second collision (`provenance`).
2. **Interpretation sentences written by an analysis can overstate.** A sub-agent wrote "a clear increase"
   for a trend whose 95% interval was 0.0 to 17.6%. Scan the `interpretation` column with a rule
   (bound within 1 percentage point of 0, or within 3% of 1 on ratio scales, is "borderline") and send
   corrections back to the producing analysis; do not patch its output in the page.
3. **A sub-agent's prose summary is not a source.** Quote numbers from its CSVs through `P.num`, never
   from its chat summary; summaries round, merge and occasionally misstate.
4. **Deviations travel with the numbers.** Each analysis's declared deviations (models swapped,
   replicates reduced, cameras dropped) belong in that section's caution box.
5. **Circular quantities** (peak day of year, peak hour) have intervals that wrap; say so where shown
   ("a lower bound larger than the upper bound wraps through the new year").
6. **Time zones.** Weather and other hourly covariates downloaded "in local time" may use a fixed offset
   (Open-Meteo returned 24 rows every day labelled GMT-5). Download in UTC and convert with zoneinfo.
7. **File size.** Plotly plus about 70,000 curve rows gave 17 MB, which opens fine offline. Round curve
   tables in a derive script (and make the rounded file the source) before embedding more.

## 6. Files

- `templates/build_dashboard.py`: builder (Prov.num/txt, table_html, section registry, assembly)
- `templates/check_dashboard.py`: provenance and untracked-number check
- `templates/test_dashboard.js`: headless jsdom test with Plotly stub
- `templates/sec_common.py`: `rtable()` for long-schema results tables, unit-based formatting
- `templates/style.css`: layout, take-home, method and caution boxes, tables
- `templates/app_core.js`: table loader `T()`, layout defaults, `reg()`, `fillSelect()`, `forest()` plot

Copy the templates into the project's `scripts/`, write one `sec_*.py` per question, and keep the
section modules free of literals other than declared method constants.
