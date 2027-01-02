# Bait, project identity, outlier projects and taxonomy in multi-project builds

Lessons from rebuilding the national camera-trap + iNaturalist mammal trend
inputs (v5, December 2026 to January 2027). Read this when building
occupancy or trend inputs from Wildlife Insights or Snapshot USA exports that
pool many projects. Embargo screening is not covered here.

## 1. Bait: the deployment bait field is not enough

Baited deployments are excluded (Roland Kays, standing rule). The deployment
bait field alone does not find them. It is blank (unrecorded) for most
deployments: 125,612 of 155,791 US deployments in the reference export. Blank
means unknown, never "no bait". It was blank for 108 deployments in one project named "Baited" and
"scent", 13 cameras at backyard bird feeders, one camera on a carcass and one
cat-food bait trial.

**Name screen, every build.** Flag deployments and projects whose names
contain any of: bait, baited, lure, scent, carcass, feeder, feeding, cat food.
The build stops until every flag has a decision (remove, or false alarm), and
the decisions are kept in a table so the same flag is not asked about again.
The screen has false alarms: a deer study with "Feeding Patterns" in its title
is a study of feeding, not a feeding station. It also finds what a manual list
misses: after a hand-built removal list, the screen found four more baited
deployments in 2025 (three in a project named "Baited Camera Array", one named
"3BAIT" in a baited-versus-unbaited comparison).

**Run the screen before fitting.** Removing four deployments after the fact
meant cancelling 77 running chains. Each input should match the cleaned data
exactly, or the published code will not reproduce the published fits.

**When a station is recorded as baited in one year, test its other years
with bait-responsive species.** Black bear (and raccoon where common) respond
to bait; use detection rate per 100 camera-days and visit duration, year by
year, against the same project's unbaited cameras and other projects in the
same cells. Do not use the target species. In the Klamath Carnivore Community
Project, bait ("Meat") was recorded only in 2025, at the long-term stations
surveyed since 2019. Bear ran 12.5 events per 100 camera-days in 2025 against
3.2 to 9.9 in 2019-2024 (the project's unbaited fuels cameras: 7.7), was
detected at 84% of deployments against 49 to 64%, and stayed longer (90th
percentile visit 163 s against 59 to 112 s). The earlier years look unbaited
and were kept. Fisher, the target, was detected at 22 to 36% of deployments
in every year with no jump in 2025: its high rate reflects where the stations
were placed, and it says nothing about bait.

**A neighbor-rate check finds projects to inspect; it cannot tell bait from
placement.** The Klamath stations ran about 10 times the fisher rate of other
projects' cameras in the same 100 km cells, in baited and unbaited years alike.

**Project-level answers can disagree with deployment-level answers.** In the
reference data, 48 projects (3,277 deployments) said bait was used in some or
all deployments while every one of their deployments said "None". Do not drop
them on that answer alone, and do not ignore it: list them with deployment
counts and check whether they stand out in the project diagnostic (section 3),
then decide.

## 2. Project identity across years

- **Snapshot USA gives each year's survey a new project ID.** Match arrays
  across years by location and team so a repeat array counts as one survey
  unit. State agencies and other long programs can also split one study into
  yearly or seasonal project IDs; look for the same organisation with
  overlapping locations. How these are coded changes results: coding Snapshot
  USA per year or as one program changed the sign of one species' ten-year
  trend.
- **Report project turnover**: the share of projects that ran in only one year
  (about half in the reference data). When projects differ in detection level,
  turnover in which projects are running can look like a trend.

## 3. Outlier projects: diagnose, then clean

The aim is to control for the factors known to affect detection (camera height,
placement, season, canopy, roads, project design) so projects can be compared,
and to remove projects whose data are suspect (Roland Kays, 2027-01-02). A
blanket project random effect in the final model is not the approach.

- **Use a project term as a diagnostic only.** Fit it, list each project's
  deviation after the detection covariates, and flag projects beyond 2.5 SD,
  especially those extreme in the same direction for three or more species
  (a protocol or metadata problem, not habitat). Real between-project SD in the
  reference data was 0.65 to 1.65 on the cloglog scale, so the flag is relative
  to each species' spread.
- **For each flagged project check**: missing or implausible camera height,
  feature type (trail, road, random), effort and timestamp anomalies, the
  species-ID screens in SKILL.md, detection rate against other cameras in the
  same 100 km cell and year, and signs of unrecorded bait (high carnivore
  rates). The analysis owner decides removals.
- **Test which recorded set-up fields reduce project spread.** Camera make was
  recorded for 41% of deployments and model for 35%, too incomplete to use.
  Project design (random, systematic, targeted, convenience) was recorded for
  82% and is worth testing as a detection covariate.

### Cameras aimed at something other than mammal habitat: remove

Remove projects whose cameras target a feature unrelated to sampling mammals:
solar arrays, fish-farm ponds and bird deterrents, tortoise burrows, turkey
nests, bird feeders, hives (Roland Kays, 2027-01-02). Cameras placed where
animals are drawn or funnelled are excluded the same way as bait: novel
objects, compost piles and chicken coops (attractants), highway crossing
structures, and water targets (ponds, water sources, otter latrines, duck
streams, waterfowl wetlands). In dry country a water source works like bait.
Cameras named "test" go too.

**Projects built around water are removed; single cameras placed at water are
kept.** A deployment whose feature type is "Water source" inside an ordinary
survey is a placement choice, like a trail or road camera, and goes into the
detection model as a covariate (a placed-at-water level or indicator) under
the rule of controlling for known detection factors (Roland Kays,
2027-01-02). In the reference build these were about 2,600 deployments, many
in the arid West, where dropping them would remove much of the region's
coverage. Remove only true crossing structures (underpasses, overpasses), not
cameras that merely have "crossing" in their name. What a camera is aimed at is
not a detection covariate, so the model cannot adjust for it, and these
projects were unusually low for several species at once in the project
diagnostic (fish-farm deterrents low for four species, solar arrays for
three). Find them by project purpose and names (solar, aquaculture, fish farm,
pond, water, wetland, otter, duck, crossing, overpass, novel object, compost,
coop, deterrent, burrow, nest, feeder, hive, test), review each, and log the
decision. In the reference build this removed about 1,000 deployments. Ordinary surveys in poor habitat stay.

### Projects that identified only some taxa: remove

A project that labels only its target species turns every other species'
detection into a false absence. Flag projects whose species list is far
shorter than same-cell neighbors' or where a common species is missing
against the neighbor expectation (one project identified only cats and
weasels, with no deer where 9 deployments were expected; another had 412
records left as "Rodent" and no gray squirrels). Review, then remove.

### Baited-year test uses a species other than the one being modelled

Bear flags bait for every species except bear, whose own input is checked
with raccoon, so the test never decides a species' data from that species.

## 4. Taxonomy decisions that changed inputs

Name resolution itself is in mdd-taxonomy. These are the decisions and checks
that came up in a trend build:

- **Cryptic splits are assigned by range** from a published boundary
  (iNaturalist taxon-change pages give usable lines), with a buffer (25 km)
  dropped around the line. Report how many records the buffer removes.
- **Check the iNaturalist side of a split too.** iNaturalist may already use
  the new names, so records of the split species can silently drop out of a
  species' input while still counting in all-mammal effort.
- **Follow MDD unless the analysis owner decides otherwise.** Great Lakes
  wolves stayed Canis lupus (still disputed, and listed under the ESA as lupus).
- **Cervus elaphus in the lower 48 is usually elk**, but check for real exotic
  red deer (Texas ranches) before relabelling.
- **Report genus-only records by year** (for example "Sciurus species"). If
  they rise over time they bias a species' trend downward.

## 5. Inclusion rules for new species

- Base inclusion on sampling relative to range: at least 100 detecting
  deployments and cameras in at least 20% of the species' range 100 km cells
  (reference build). A fixed detection count carried over from an older,
  smaller dataset excluded small-range species that the models fit well.
- A per-year rule must test sampling (deployments inside the range that year),
  not detections. A year with cameras and zero detections is information; a
  detection rule would have removed 17 existing species-windows, including
  clear increases.
- New rules decide additions only. They never remove existing results whose
  fits converge; flag those instead. State in the methods that thresholds were
  set after seeing the data.

## 6. Input safety

- Make shared input tables read-only and have scripts write new files. An
  accidental overwrite of a cleaned detections file happened once.
- If a file the analysis owner names is not where they said, stop and ask
  before searching other folders or cloud drives.
