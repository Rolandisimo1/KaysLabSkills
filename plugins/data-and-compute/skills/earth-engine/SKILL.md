---
name: earth-engine
description: "Choose, check and extract Google Earth Engine rasters (or any raster covariate) for ecological models: which land-cover, forest, wetland, cropland, climate, terrain or human-footprint product to use, whether it measures what the model needs at the camera or GPS sites, point sampling, buffer statistics, land-cover composition, distance to the nearest feature, and building covariate grids. Covers comparing a coarse layer (MODIS, 500 m) with a 30 m one, service-account authentication, asset checks, and buffer radii. Use when a model needs environmental covariates at camera, GPS, or survey locations; when choosing or building a forest, wetland, land-cover or canopy layer; when a covariate map looks wrong or disagrees with field habitat records; or when an Earth Engine script fails to authenticate or returns empty values."
---

# Google Earth Engine point extraction

Reduce any Earth Engine raster (`ee.Image`) to per-point covariates: point
values, buffer statistics (mean/median/stdDev), categorical composition
(histograms -> %), and distance-to-feature. General-purpose - works for land
cover, NDVI/EVI, climate, terrain, human-footprint, or any EE asset.

Ships helpers in `kernel.py` (auto-loaded): `gee_init`, `check_asset`,
`point_spacing`, `extract`, `histogram_to_pct`, `distance_to_mask`,
`cap_sentinel`, `compare_layers`. Bundled reference constants for the MapBiomas Brazil worked
example: `MAPBIOMAS_ASSETS`, `MAPBIOMAS_LEGEND`, `MAPBIOMAS_ECO_GROUPS`,
`MAPBIOMAS_NATIVE_CODES`.

Run in a Python env with `earthengine-api`, `pandas`, `pyproj` (the `geo` env
has these). Helpers defer `import ee` so the skill loads before EE is installed.

## Do not use MODIS land cover

**Lab rule (Roland Kays, 31 December 2026): never use MODIS land cover
(MCD12Q1, any class scheme) as a covariate, in any region or grid size.** Finer
products exist for every use; pick one from the table below. If existing code or
a covariate file uses it, say so and propose the replacement before fitting
anything. The rule covers the land-cover product only. Other MODIS products
(NDVI, snow, temperature) are judged by the five steps below.

### What to use instead

| Need | Source | Watch for |
|---|---|---|
| Lower 48 land cover, one year or a yearly series | Annual NLCD, 30 m | Wetland is woody (90) + herbaceous (95); farmland is crops (82) + pasture/hay (81) |
| Lower 48 tree cover | USFS / NLCD Tree Canopy Cover, 30 m, percent | Values over 100 are codes (254 non-processing area, 255 no data). Mask them before averaging or coasts and borders fill with false canopy |
| Brazil land cover | MapBiomas, 30 m or 10 m | Constants in `kernel.py` |
| Global land cover, one map | ESA WorldCover, 10 m | 2020 and 2021 only, made with different versions, so do not difference them |
| Global land cover, repeated | Dynamic World, 10 m, from mid 2015 | One classification per satellite image; build a seasonal or yearly composite first |
| Global canopy height | GLAD (Potapov et al. 2021), 30 m | Height, not cover |

Confirm any Earth Engine asset ID with `check_asset`; versions change. NLCD and
canopy cover can also be downloaded whole from mrlc.gov and data.fs.usda.gov,
which avoids Earth Engine quotas for continental grids.

## Before extracting: does the layer measure what you mean?

A layer can load cleanly, pass every range check, and still not hold what its
name says. Do these five steps for every categorical layer, and whenever a
fraction is computed from one.

**The failure this prevents.** A continental camera-trap model used cover
fractions from MODIS MCD12Q1 (500 m) for forest, cropland and wetland. The
raster had been validated, but against a second extraction of the same MODIS
product, which tests the code and says nothing about the layer. The gap came to
light only when a histogram showed little forest at sites whose field crews had
recorded forest. At 33,097 cameras, compared with 30 m maps:

| Layer (5 km cells) | Correlation with 30 m map | Sites with 10% or more of the class where MODIS shows under 2% |
|---|---|---|
| Wetland | 0.27 | 84% |
| Agriculture | 0.77 | 46% |
| Mixed forest | 0.40 | 40% |
| Evergreen forest | 0.62 | 37% |
| Deciduous forest | 0.86 | 23% |

1. **Read the class definition and write it beside the covariate name.** MODIS
   IGBP gives each 500 m pixel one class and calls it forest only above 60%
   canopy, so open woodland, dry conifer forest and woodlots become savanna,
   grassland or cropland. Averaging such pixels to a coarser cell gives "share
   of pixels that are dense forest", which is a different quantity from canopy
   cover. Name it for what it is (`dense_forest_modis`, not `forest`).
2. **Match the pixel to the patch.** Small or linear habitats (wetland, riparian
   strips, woodlots, pasture) vanish when a pixel holds one class and is larger
   than the patch. Default to a 30 m or finer source for them, even if the model
   cell is 5 km. The fraction is computed from the fine pixels.
3. **Compare with an independent product at your own sites**, using
   `compare_layers` below. A second extraction of the same product does not
   count. Look hard at any class with r under 0.8 or a miss rate over 20%, and
   say what the disagreement is. These cutoffs are working values.
4. **Compare with field records where they exist** (habitat recorded at the
   camera, plot data). Field crews describe the immediate surroundings and a
   cell describes kilometres, so expect some mismatch and look for a pattern.
5. **Look at it**: a histogram of the values at the sites and one map, read by
   someone who knows the places. That is how this one was caught.

```python
compare_layers({"wetland": (modis_wetland, nlcd_wetland), "ag": (modis_ag, nlcd_ag)})
# one row per layer: n, r, mean_test, mean_ref, pct_ref_present, pct_missed, pct_false
```

### When a layer is replaced

- Recheck **every** layer from the same product. In the case above the question
  was about forest, and wetland turned out worse.
- Find the tables that stored the old values (per-site covariate CSVs, model
  bundles, simulation inputs). Pointing the code at a new raster does not change
  them.
- Recompute scaling constants and collinearity, and give the new file a new name.
- Refit a few species first and report which effects change sign. In the case
  above trends barely moved while several habitat effects reversed.
- Test the form of sparse layers (percent, square root, yes/no at several
  cutoffs) and do not pick one cutoff without the others beside it. There,
  square-root wetland beat yes/no at all of 5, 10, 20, 30 and 50% overall.

## 1. Authentication (service account, headless)

A sandbox/headless kernel can't do browser OAuth - use a **service-account
JSON key**. One-time setup in Google Cloud Console for an EE-registered project:

1. IAM & Admin -> Service Accounts -> create one, create a JSON key, save locally.
2. Grant the SA two roles on the project (IAM -> **Grant access**, add BOTH in one grant so the second doesn't replace the first):
   - **Earth Engine Resource Writer** - read-only *Viewer* is NOT enough; `reduceRegions`/`sampleRegions` are server-side computations needing `earthengine.computations.create`, which Writer provides.
   - **Service Usage Consumer** - else `Caller does not have required permission to use project`.
3. If the project isn't EE-enabled, register the SA at code.earthengine.google.com/register.

Gotchas:
- Role changes take 2-5 min to propagate - wait and retry.
- If an **org policy** (`constraints/iam.allowedPolicyMemberDomains`, "Domain Restricted Sharing") blocks adding the `@...gserviceaccount.com` principal, a GCP **org admin** must grant an exception. Fallback: run the job in the EE Code Editor as your own org identity, `Export.table.toDrive`, read the CSV back.
- In a sandbox, allow `oauth2.googleapis.com` + `earthengine.googleapis.com`. Path-style `storage.googleapis.com` is not needed for `getInfo()`-based sampling.

```python
info = gee_init("keys/<project>-xxxx.json")   # reads client_email + project from the key
print(info)   # {'service_account': ..., 'project': ..., 'check': 2}
```

## 2. Verify the asset and band exist

This confirms the ID only. Whether the layer suits the question is the section
above. Collection/version names drift; confirm the asset and the band you want exist:

```python
check_asset("projects/mapbiomas-public/assets/brazil/lulc/collection10/mapbiomas_brazil_collection10_coverage_v2",
            kind="image", band="classification_2024")
# -> {'bands': [...], 'has_band': True}
```
For a time series, use `kind="image_collection"`. Never hard-code an asset ID
from memory into a pipeline without a `check_asset` first.

## 3. Choose buffer radii from point spacing

A buffer whose diameter exceeds typical nearest-neighbor spacing overlaps
neighbors, so those covariates are spatially autocorrelated pseudoreplicates.
Measure first:

```python
per, overall = point_spacing(df, group_col="subproject_name")   # group_col optional
print(overall)   # {'median_nn_m':487, 'pct_within_200m':15, 'pct_within_2000m':84}
```
Interpretation: if most points have a neighbor within 2*radius, that radius
overlaps. Prefer a small radius for local composition + one larger radius for
landscape context; pick the large-radius measure that is *least* redundant with
its small-radius twin (regress one on the other, keep low-R^2 ones). A
biome-agnostic aggregate (e.g. % native vegetation) often travels best across
regions.

## 4. Extract

`extract(image, df, scale, reducer=..., radius=...)`:
- **Point value** (categorical or continuous): `reducer="first"`, `radius=None`, `scale`=native res.
- **Buffer statistic** (continuous layer, e.g. NDVI/elevation): `reducer="mean"` (or `median`/`stdDev`), `radius=<m>`.
- **Buffer composition** (categorical layer, e.g. land cover): `reducer="histogram"`, `radius=<m>` -> `{sid: {code: count}}`, then `histogram_to_pct`.

```python
lulc30 = ee.Image(MAPBIOMAS_ASSETS["lulc_30m"]).select("classification_2024")
pt    = extract(lulc30, df, scale=10,  reducer="first")                 # point class
h100  = extract(lulc30, df, scale=30,  reducer="histogram", radius=100) # composition
```
~300 points take ~1 min. Batches of ~40 features stay under `getInfo()` limits.

## 5. Composition percentages, with optional grouping

```python
g100 = histogram_to_pct(h100, groups=MAPBIOMAS_ECO_GROUPS)  # forest/savanna/... %
# groups=None -> one column per raw code (then lump yourself)
```
When a categorical layer has a long tail of rare classes, group into ecological/
functional classes before modeling - one covariate per raw class yields many
mostly-zero columns that break PCA and inflate the model.

## 6. Distance to a feature (fragmentation, edges, water)

```python
nat = lulc30.remap(MAPBIOMAS_NATIVE_CODES, [1]*len(MAPBIOMAS_NATIVE_CODES), 0)
dist_img = distance_to_mask(nat.eq(0))          # distance to nearest NON-native pixel
d = extract(dist_img, df, scale=30, reducer="first")
edge = pd.Series({k: v["dist_m"] for k, v in d.items()})
edge_capped, edge_flag = cap_sentinel(edge)     # cap deep-interior 'no-edge' sentinels
```
`fastDistanceTransform` returns a large sentinel where no target pixel is within
the search neighborhood; `cap_sentinel` caps at the deepest measured value and
flags those points. Enlarging the neighborhood past ~256 can make the transform
return null under EE compute limits - cap instead.

## 7. Reduce covariates before modeling

Same-layer buffer % at two radii are often near-duplicates (r>0.8) - keep one
radius per class. Run a correlation matrix + PCA; drop within-class redundancy,
not across-class structure. For a small effective N keep few terms and check VIF
(<~3). Compositional covariates that trade off (e.g. forest vs savanna % in the
same buffer) are collinear by construction; use one, use the point class, or
report as a block.

## Notes
- Point habitat class can serve as a **detection** covariate in occupancy models (visibility/animal behavior differs by cover type), often improving fit independent of its occupancy role.
- Match the raster year to the survey; `check_asset` for the `classification_<year>` band.
- MapBiomas constants are Brazil-specific; other MapBiomas territories (Amazonia, Chaco, Indonesia) and other providers are separate asset paths - verify with `check_asset`.
