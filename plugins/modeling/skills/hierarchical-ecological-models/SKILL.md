---
name: hierarchical-ecological-models
description: "Build, fit, and validate hierarchical ecological models in R: occupancy, N-mixture, abundance, and species distribution models, including integrated SDMs that combine camera traps, iNaturalist, eBird, telemetry, and spatial covariates. Covers NIMBLE and nimbleEcology model code, unmarked and custom optim likelihoods, simulation from known truth to validate an estimator, and laying out a reproducible-analysis repo for a manuscript. Use when writing or debugging an occupancy or N-mixture model, building camera-trap detection histories, correcting iNaturalist sampling bias, writing NIMBLE code, designing a simulation study, or preparing reproducible code for a paper. Also use before launching any multi-species or cluster fit of a joint model: it carries the mandatory shared-parameter scale audit (covariates and year standardised identically across likelihoods) and the pre-launch code review."
metadata:
  authored_via: "claude-science"
  published_by: "agent"
  published_at: "2026-11-25T19:59:05.844Z"
  authored_by: "agent"
  authored_at: "2026-11-01T21:51:32.993Z"
  authoring_session: "5bebf155-e1a6-492f-b546-4f2796286732"
  last_modified_by: "agent"
  last_modified_at: "2026-11-25T19:58:28.603Z"
---

# Hierarchical Ecology Modeling

Patterns follow the public analysis repositories of Ben Goldstein (GitHub:
dochvam). Extracted from Mammal_SVCs_ISDM_reproducible, Red_Snapper_ESA,
autocorr_occ_camtraps_reproducible, and iNat_novelty_specialization_reproducible.
The through-line: hierarchical statistical models fit to messy, semi-structured
biodiversity data, integrated across sources, and always validated against
simulation from known truth — packaged so a reviewer can reproduce every figure.

## Tooling defaults

- R throughout, organized as an `.Rproj`.
- NIMBLE for custom hierarchical models, with nimbleEcology (e.g. dHMM,
  occupancy/N-mixture distributions) and nimbleSMC where needed. unmarked +
  AICcmodavg for standard likelihood occupancy models and GOF.
- dplyr (`%>%`, `count`, `mutate`, `bind_rows`) for the data/summary layer.
- For custom likelihoods, plain optim MLE: `control = list(fnscale = -1)` to
  maximize, a BFGS re-optimization pass with `hessian = TRUE`, and SEs from
  `sqrt(diag(solve(-hessian)))` wrapped in `tryCatch`.
- Work on the logit/expit scale for probabilities; keep a named parameter vector
  and a matching parnames vector.

## Reproducible-analysis repo layout

Structure every manuscript repo so it runs top to bottom:

- Numbered entry-point scripts run in order — either at root (`00_*.R`, `01_*.R`, …)
  or in a `code_main/` dir numbered 1–5. Prefix encodes run order.
- Helper dirs of functions that are never run directly: `helper_code/`,
  `code_helper/`, or `setup_code/`. Sourced at the top of entry scripts
  (`source('code_helper/gof.R')`).
- Split by workflow: `code_casestudy/` (real data), `code_simulations/` /
  `validation_sim/` (the simulation study), `code_main*/` for parallel model
  variants (e.g. `main_code_lineage/` vs `main_code_nolineage/`).
- Data & output dirs: `input_data/` (raw, e.g. from the iNaturalist export tool),
  `intermediate/` (empty in the repo, catches generated files), `plots/`,
  `results_tables/` (committed outputs so others don't have to re-run week-long fits).
- A `necessary_packages.R` that just loads everything, so users can check their environment.
- Big data lives on Zenodo with a DOI, not in Git; the README says exactly which
  Zenodo subdir unzips into which local dir, and the archive carries its own
  README.txt describing each file.
- Per-subdirectory README.md files, plus a top README that (a) lists each numbered
  script and what it does and (b) explains data retrieval. Credit any adapted code
  with a link (e.g. Augustine's UnmarkedSCR).

## Code style inside files

- File starts with a banner header block: filename + one-paragraph purpose.
- Every function carries a roxygen-style block: `#' @name`, `#' @param` for each
  argument, `#' @description`. This holds even for internal helpers in a script.
- Naming is descriptive snake_case: `sim_occu_clustered`, `fit_cluster_occ_mod`,
  `sim_and_evaluate_one_mod`, with a thin `_par` wrapper whose only job is to make
  parallelization clean.
- expit/logit helpers used everywhere; HMM/state-space formulations built from
  explicit observation and transition matrices.

## Simulation-based validation is a first-class deliverable

Never ship an estimator without a simulation study. The pattern:

- Define a `design_df` — one row per simulation scenario (sample size, detection
  prob, autocorrelation strength, window/gap, etc.), crossed with iterations.
- For each row: simulate data from known true parameters, fit every candidate model,
  and also simulate an out-of-sample replicate.
- Evaluate with a fixed set of metrics returned as tidy data frames:
  - absolute error (estimate − truth),
  - CI coverage (does the 95% interval, est ± 1.96·SE, contain the true value?),
  - RMSE in-sample and out-of-sample,
  - goodness-of-fit p-values (e.g. a join-count test for spatial/serial dependence).
- Parallelize across `design_df` rows; wrap each run in `tryCatch` so one failure
  returns an "Errored" summary row instead of killing the batch. State the core count
  explicitly and expect runs to take days.
- Validation sims should reuse the real dataset to generate realistic
  abundance/covariate patterns rather than idealized ones.

## Shared-parameter scale audit: run before ANY fit of a joint model

**Rule: any parameter that appears in more than one likelihood must multiply
the same quantity, in the same units, in every likelihood.** That covers shared
covariate coefficients, trend terms and intercepts. If one stream's covariate
is z-scored and the other's is raw, or the two are standardised over different
distributions, the shared parameter is a unit-conversion error. The sink term
then absorbs the conversion instead of the stream-specific signal it exists to
absorb.

This shipped in our camera + iNaturalist model for months and was found by an
outside code review (K., November 2026), not by us:

- **Year:** the camera year was z-scored over deployment rows and the iNat year
  over calendar years, while `year_beta` entered both. One calendar year was
  1.01-1.29 times as many units on the camera scale as on the iNat scale for
  five-year fits, and 1.3-3.5 times for the full record.
- **Soil:** soil was z-scored for cameras but left raw in `make_inat_xdat`,
  under one shared `occ_beta`.
- **Why simulation missed it:** the simulation reused the same constants and
  code path, so the data it generated were recovered without error.

**Why it was missed.** The year-SD difference was noticed and documented, but
only as a *reporting* problem: convert each stream's coefficient with its own
step. **Whenever two streams need different conversions to report "the same"
parameter, stop and check whether the model adds or shares that parameter
across them.** If it does, it is a model bug, not a reporting detail.

### The audit (put it in the prep script so a bad bundle cannot be written)

For every shared parameter, compare the covariate it multiplies across the
design matrices: mean, SD, range, and the value of one natural unit (one
calendar year, 1% clay). Fail loudly on any mismatch:

```r
#' @name assert_shared_scales
#' @description Stop if a covariate shared across likelihoods is on different
#'   scales in the camera and iNat design matrices, or if the year step differs.
assert_shared_scales <- function(cl, shared, tol = 0.02) {
  for (v in shared) {
    a <- cl$occ_covars[, v]; b <- as.vector(cl$xdat_inat[, v, ])
    if (abs(mean(a) - mean(b)) > 1 || abs(log(sd(a) / sd(b))) > log(3))
      stop(sprintf("%s: camera mean/sd %.2f/%.2f vs iNat %.2f/%.2f -- same scaling?",
                   v, mean(a), sd(a), mean(b), sd(b)))
  }
  step_cam  <- diff(sort(unique(round(cl$year_occ, 7))))[1]
  step_inat <- diff(sort(unique(round(cl$year_vals, 7))))[1]
  if (abs(step_cam / step_inat - 1) > tol)
    stop(sprintf("year step camera %.4f vs iNat %.4f: year_beta is in two units", step_cam, step_inat))
  invisible(TRUE)
}
```

Means and SDs only flag gross mismatches (z-score against raw) because the
two streams sample different places. The decisive check is that the code
path applies the *same* `scaling_factors` object to both: grep for every
`scale(` call and every exclusion list in the prep code (`covars_toscale[!...]`).

### Standardise once, from one source

Compute one set of scaling factors (mean, SD) per covariate and apply it to
every stream. For year, use the calendar-year mean and SD of the analysis
window for both submodels:
`year_occ = (year - mean(years_in)) / sd(years_in)`.

### Simulation does not catch errors shared by generator and fitter

A recovery simulation that builds its constants with the production prep code
will reproduce any scaling bug in both the simulated data and the fit, and
report perfect recovery. Before trusting recovery, either generate the data
from an independently written simulator in natural units, or assert the
scales as above on the simulation bundle too.

### Independent code review before every large launch

Before a fleet run or a multi-day cluster sweep, have someone who did not
write the code compare it line by line against the specification:
covariate scaling per stream, which parameters are shared, prior
parameterisations (`sd =` vs precision, gamma shape/rate), CAR graph extent,
and any duplicated flags. Treat the specification's claims (for example,
"all covariates standardised") as hypotheses to check against the code, not
as facts.

## Data integration (ISDM) philosophy

The signature move is fusing heterogeneous, imperfect datasets into one joint model
rather than analyzing each alone:

- Combine e.g. iNaturalist counts + camera-trap detection histories + spatial
  covariates (Mammal SVCs), or baited-camera + ROV surveys + acoustic-telemetry
  movement (Red Snapper ESA), each with its own observation submodel feeding a shared
  latent ecological process.
- Always ask whether integration actually helps (`join_or_not_join`): quantify how an
  estimate (e.g. effective sampling area, a niche parameter) shifts when you drop each
  auxiliary dataset. Make that ablation a figure.
- Treat detection/reporting as an explicit, modeled process. Much of the work is
  characterizing bias in citizen-science data — novelty/favoritism bias,
  over/under-reporting, autocorrelated detections — and building the observation model
  to absorb it.

## Camera-trap specifics

- Detection histories as site × occasion matrices; be deliberate about the detection
  window and gap used to aggregate raw triggers, and test the estimator's sensitivity
  to that choice (autocorrelated triggers bias naive occupancy).
- SnapshotUSA is a common real-data source for case studies.
- For abundance from unmarked cameras, spatial capture-recapture (USCR) formulations
  in NIMBLE.

## Checklist when starting an analysis in this style

- `.Rproj` + numbered entry scripts + helper dir of documented functions.
- `input_data/` / `intermediate/` / `plots/` / `results_tables/`; big data to Zenodo
  with a DOI.
- Roxygen block on every function; banner header on every file.
- A simulation study with a `design_df`, abs-error / coverage / RMSE, parallel + tryCatch.
- If integrating datasets: an explicit observation submodel per source and a drop-one ablation.
- If integrating datasets: `assert_shared_scales()` in the prep script, and an
  independent code review against the specification before any fleet launch.
- Model the detection/reporting bias, don't ignore it.
