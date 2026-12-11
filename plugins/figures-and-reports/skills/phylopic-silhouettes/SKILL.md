---
name: phylopic-silhouettes
description: Fetch organism silhouettes from PhyloPic and place them on figures (phylogenies, heat trees, maps, bar charts, ordinations). Use whenever a task mentions PhyloPic, animal or plant silhouettes, adding organism icons to a plot, putting pictures on tree tips, or illustrating taxa in a figure, and also when a user asks to "add animals" or "add pictures of the species" to any existing scientific figure. Covers the v2 REST API (the lowercase filter_name and page=0 quirks that silently return nothing otherwise), taxonomic fallback when a species has no silhouette, recolouring silhouettes by group, scaling them by a measured quantity, collision-aware placement onto an existing raster figure, and the artist/licence attribution table that PhyloPic requires.
metadata:
  authored_via: "claude-science"
  published_by: "agent"
  published_at: "2026-11-25T14:49:41.211Z"
  authored_by: "agent"
  authored_at: "2026-11-25T14:45:33.958Z"
  authoring_session: "cd773207-1ce9-419d-a60b-a27d596e87a0"
  last_modified_by: "agent"
  last_modified_at: "2026-11-25T14:49:41.204Z"
---

# PhyloPic silhouettes on figures

PhyloPic (https://www.phylopic.org) hosts free organism silhouettes. The v2 REST
API at `api.phylopic.org` serves metadata; the image files come from
`images.phylopic.org`. Both hosts need to be reachable; `www.phylopic.org`
itself is not needed and is often blocked.

## The four API quirks that waste the most time

These cost several failed attempts if you discover them at runtime:

1. **`filter_name` must be lowercase.** `filter_name=Procyon lotor` returns
   `totalItems: 0`; `procyon lotor` returns the node. Always `.lower()` the name.
2. **List endpoints need `page=0`.** Without it the response carries
   `totalItems` but no `_links.items`, so a correct query looks empty.
3. **Unknown names return HTTP 404**, not an empty list. Wrap every lookup in
   try/except or a `raise_for_status()` will abort a batch loop partway.
4. **`build` is a required integer query parameter** on nearly every endpoint.
   Read it once from `GET /` and pass it everywhere. A stale or shadowed value
   gives `"Expected a positive integer"`.

Artist and licence live on separate `_links` entries from the image file, so
collect them in the same pass rather than re-fetching later.

## Workflow

### 1. Resolve each taxon to an image, with a fallback chain

Most species have no silhouette of their own, so define a chain from the exact
name up through genus, family and order. Record which rank actually supplied the
image: a family-level silhouette standing in for a species is something the
figure legend or caption should disclose.

```python
import requests
S = requests.Session()
S.headers.update({"Accept": "application/vnd.phylopic.v2+json"})
BASE = "https://api.phylopic.org"
BUILD = S.get(BASE + "/", timeout=20).json()["build"]

def api(path, **params):
    r = S.get(path if path.startswith("http") else BASE + path,
              params={**params, "build": BUILD}, timeout=30)
    r.raise_for_status()
    return r.json()

def node_uuid(name):
    try:
        j = api("/nodes", filter_name=name.lower(), page=0)   # lowercase + page=0
    except Exception:
        return None                                           # unknown names 404
    items = j.get("_links", {}).get("items", [])
    return items[0]["href"].split("/")[-1].split("?")[0] if items else None

def first_image(name):
    u = node_uuid(name)
    if not u:
        return None
    try:
        j = api("/images", filter_clade=u, page=0)
    except Exception:
        return None
    items = j.get("_links", {}).get("items", [])
    return api(items[0]["href"]) if items else None

def resolve(chain):
    """chain = ['Sus scrofa domestica', 'Sus scrofa', 'Sus', 'Suidae']"""
    for nm in chain:
        img = first_image(nm)
        if img:
            raster = sorted(img["_links"].get("rasterFiles", []),
                            key=lambda f: -int(f["sizes"].split("x")[0]))
            return {"resolved_name": nm, "uuid": img["uuid"],
                    "artist": img.get("attribution"),
                    "license": img["_links"].get("license", {}).get("href"),
                    "url": raster[0]["href"] if raster else None}
    return None
```

`filter_clade` returns images attached to that node **or below it**, which is
why a genus query finds a species silhouette. To go the other way, up the
hierarchy, you need the explicit chain.

### 2. Let the user choose when the first hit is wrong

`items[0]` is arbitrary, not "best". A taxon often has 8-13 silhouettes and the
first can be a poor likeness or the wrong form entirely (a wild boar where the
study means a domestic pig; a hunched raccoon that reads as a cat). When the
organism matters to the reader, fetch every option, build a contact sheet, and
let the user pick:

```python
j = api("/images", filter_clade=node_uuid("sus scrofa"), page=0)
for it in j["_links"]["items"]:
    img = api(it["href"])
    # img["_links"]["specificNode"]["title"] distinguishes
    # 'Sus scrofa' (wild boar) from 'Sus scrofa domestica' (pig)
```

Check `specificNode` — for domesticated animals the subspecies node is usually
what the user wants, and it is rarely the first hit.

### 3. Recolour and scale

Silhouettes arrive as black-on-transparent PNG in `LA` mode. Keep the alpha
channel and replace the colour to encode a grouping:

```python
import numpy as np
from PIL import Image

def tinted(path, rgb, target_area):
    im = Image.open(path).convert("LA")
    a = np.array(im)[:, :, 1]
    ys, xs = np.nonzero(a > 8)                     # trim transparent padding first
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    w, h = im.size
    s = (target_area / (w * h)) ** 0.5             # scale to a target bounding area
    im = im.resize((max(20, int(w * s)), max(20, int(h * s))), Image.LANCZOS)
    a = np.array(im)[:, :, 1]
    out = np.zeros((*a.shape, 4), "uint8")
    out[:, :, 0], out[:, :, 1], out[:, :, 2] = rgb
    out[:, :, 3] = a
    return Image.fromarray(out, "RGBA")
```

Two things matter for honest size encoding. Normalise to a target **area**, not
a height, or a long thin fish reads as far larger than a compact rodent with the
same value. And when the data span a wide range (a 20-fold spread between a 35%
and a 1.8% detection rate is normal for diet or occurrence data), strict
proportionality renders the small ones illegible. Compressing with
`area = A0 * (value / value_max) ** 0.5` keeps every icon visible and stays
monotonic; say in the legend that the scale is compressed and what the exponent
does, so nobody reads areas off the figure as raw proportions.

Choose colours that separate at silhouette scale. Blue birds against teal fish
is a common failure, since both read as "dark cool shape" once small; red or
orange against teal survives. Check any purple against the other hues too.

### 4. Place onto an existing figure without collisions

When the base figure is a raster whose labels you cannot move, work out each
label's pixel box, then walk outward from it until the icon lands on empty
canvas. Build an occupancy mask from the figure's own ink and add each icon to
it as you go, largest first, so icons never land on each other.

```python
ink = np.array(base.convert("L")) < 245     # existing figure content
occ = ink.copy()
# ... for each icon, largest value first:
#   search radius outward from the label, trying a spread of angles
#   (0, +/-12, +/-25, +/-40, +/-55, +/-70 degrees) off the outward radial,
#   accept the first offset where occ[...] has no True under the icon's box,
#   then occ[y:y+h, x:x+w] |= (alpha > 8)
```

Searching a fan of angles rather than one straight ray keeps icons near their
labels; a pure radial march pushes anything whose outward path crosses other
content far across the figure. Where an icon still ends up more than roughly
50 px from its label, draw a thin leader line so the pairing is unambiguous.
Expand the canvas with margin before placing, so peripheral icons have somewhere
to go, and reserve the areas holding any existing legend or colour bar.

Set the leader-line threshold high. A line is only worth drawing when the icon
is genuinely far from its label: at a canvas around 3800 px wide, a threshold
near 200 px drew 8 lines where a 55 px threshold drew 32, and the short ones
read as clutter rather than help.

Three useful escape hatches, each of which came from a reviewer asking for it:
an override list of taxa to place adjacent to their label regardless of overlap
(for a tip near the figure's centre, where slight overlap on a branch beats a
long leader line); a fixed direction or an explicit anchor for one icon (for
example "directly above this other icon"), followed by a short local search so
it still settles clear of whatever is already there; and lifting an existing
legend or colour bar out of the base raster, erasing it, and re-pasting it
further out, which frees the crowded space it occupied.

A dark background suits silhouette figures well, and converting one is cheap:
recolour the near-neutral dark text to near-white, lift the pale grey branches
to a mid grey so they do not vanish, and map the white background to the dark
tone. Expect faint halos around glyphs if the base figure is a JPEG, since the
recolouring acts on compressed pixels.

**Verify by looking.** Render, then view the image and check that every icon sits
where its label is. Text localisation on a raster is the weak step; OCR drops
large bold labels, merges adjacent ones into a single run-on token, and confuses
similar words like Anseriformes and Passeriformes. Isolating near-neutral dark
pixels before running OCR removes the coloured branches that cut through
glyphs and markedly improves recall. Expect to fix a handful of boxes by hand
against a crop of the region.

### 5. Attribution is not optional

Every silhouette carries a licence. Emit a table with taxon, the node that
supplied the image, artist, licence URL and UUID, and keep it with the figure so
the caption can credit correctly.

Licences vary within a single figure. CC0 and Public Domain Mark need no credit;
CC BY and CC BY-SA need the artist named; **CC BY-NC and CC BY-NC-SA forbid
commercial use**, which can conflict with a journal's licence terms. Flag any
non-commercial silhouette to the user while they can still swap it for another
option of the same taxon, rather than after submission.
