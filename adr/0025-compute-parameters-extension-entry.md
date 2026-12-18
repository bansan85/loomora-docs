# ADR 0025: The compute parameters are stored in an extension entry x-loomora/jobs.json

- **Status**: superseded for the storage by ADR 0029 (accepted, owner decision, 2026-11-22; schema frozen the same day). The member rules, token lists and ranges stay in force as amended by ADR 0026 and ADR 0028.
- **Date**: 2026-11-22
- **Spike / requirement**: spec `specs/004-winui3-functional-ui` (in the main repository), FR-022, FR-034, FR-007

> **Amended by ADR 0026 (2026-11-24).** The members `algorithm`, `max_length_m`, `error_threshold_pct` and `start_nail` are added to `compute_path` and `nail_count` is no longer stored; pruning of dangling ids is done by the validation, not by the save; the ranges of `gamma`, `blur` and `line_count` are the practical maxima; the keys of `layouts` and `images` have no leading zero. The text below is kept as it was.

> **Amended by ADR 0037 (2026-12-01).** `compute_path.mode` follows the picture of the composition: `vector` for solid shapes once the vector mode is delivered, `photo` until then. The Compute path page has no picture type control; the picture type stays on the Images page.

> Amended (2026-12-18): the fit and centring members of a composition are removed. The composition keeps its picture crop and its adjustments.

## Context

Spec 004 makes the WinUI 3 interface functional. Its Compute nails and Compute path pages, and the per-image adjustments, must keep their parameters even when no result exists (FR-022, FR-034). The format keeps `settings.json` only per result, and only in the full profile, so it cannot hold those parameters.

## Decision

- The parameters live in one extension entry of the project, `x-loomora/jobs.json`. It is written through a new C API function, `loomora_editor_set_extension`, and read through the existing `loomora_project_read_entry`.
- The format version does not change. Spec 002 already reserves `x-<namespace>/` entries: they are kept and copied on rewrite, and ignored by readers that do not know them.
- The entry is dropped from `light` exports. It is kept in a full export only, as extension entries are.
- Changing the entry removes no result.
- A backend module `jobs` validates and normalises the entry. On save, unknown ids are pruned, with a warning.
- **Rationale**: no change to the byte-level contract or to the independent checker; every reader that ignores `x-` entries keeps working; a round trip by another tool keeps the entry.

## The jobs.json schema (frozen)

The provisional schema of the field-matrix generator (`JOBS_SCHEMA` in `tools/gen_field_matrix.py`) is frozen as written, because spec 002 has no jobs schema. UTF-8 JSON object; every member except `version` is optional (absent: defaults).

| Member | Type and content |
| --- | --- |
| `version` | required, the integer `1` |
| `network` | object, `mode` required, one of `local` |
| `layouts` | object keyed by layout id; each value requires `min_distance_mm` and `nail_diameter_mm` |
| `images` | object keyed by image id; each value requires `adjustments` (object, see below) |
| `compute_nails` | object; `frame`, `layout`, `image`, `placement` required; `edge`, `density`, `mesh` optional free objects |
| `compute_path` | object; all of `mode`, `fill_pattern`, `nail_count`, `line_count`, `transparency`, `string_diameter_mm`, `contrast`, `resolution`, `engine`, `strategy` required |

Keys of `layouts` and `images` are decimal digits only (`^[0-9]+$`). A token is a string matching `^[a-z0-9_-]+$`.

| Field | Allowed values |
| --- | --- |
| `layouts.*.min_distance_mm` | number, 0 to 1000 mm |
| `layouts.*.nail_diameter_mm` | number, greater than 0, at most 100 mm |
| `adjustments.brightness`, `.contrast` | number, -100 to 100 |
| `adjustments.gamma` | number, 0.1 to 10 |
| `adjustments.blur` | number, 0 to 100 |
| `adjustments.threshold` | integer, 0 to 255 |
| `adjustments.grayscale`, `.invert` | boolean |
| `adjustments.invert_mode` | `auto` or `manual` |
| `adjustments.type`, `.mode` | token |
| `compute_nails.frame`, `.layout`, `.image` | integer id, 0 to 4294967295 |
| `compute_nails.placement` | token |
| `compute_path.mode`, `.fill_pattern`, `.resolution` | token |
| `compute_path.nail_count` | integer, 3 to 100000 |
| `compute_path.line_count` | integer, 1 to 10000000 |
| `compute_path.transparency` | number, greater than 0, at most 1 |
| `compute_path.string_diameter_mm` | number, greater than 0, at most 100 mm |
| `compute_path.contrast` | number, -100 to 100 |
| `compute_path.engine` | `auto`, `cpu` or `gpu` |
| `compute_path.strategy` | `sequential` or `interleaved` |

Rules:

- Ids (the keys of `layouts` and `images`, and `compute_nails.frame`, `.layout`, `.image`) must name an existing item; a dangling id is pruned on save, with a warning, never an error.
- Unknown members are kept and copied on rewrite.
- `loomora_editor_set_extension` refuses a name that does not start with `x-`.
- A numeric value out of its range is refused with `LOOMORA_ERR_INVALID_ITEM`, and the error names the field.
- Setting the entry removes no result.
- Practical maxima: the numbers below have no maximum in a spec; they are the generator's maxima, frozen as written: `min_distance_mm` 1000, `nail_diameter_mm` 100, `string_diameter_mm` 100, `blur` 10, `gamma` 3, `nail_count` 100000, `line_count` 100000.

## Closed token lists and content rules

Every token below is a closed list: a value outside its list is refused with `LOOMORA_ERR_INVALID_ITEM`, and the error names the field (for example `compute_path.resolution`). There is no free token. The matrix values `a` and `zzzz...` of the generator are placeholders and are replaced by the values below.

Sources (all paths are in the main repository unless stated):

- `REQ` = `docs/requirements-specification.md`.
- `DM` = `specs/004-winui3-functional-ui/data-model.md`.
- `NAILS` = `ui/modern/windows-winui3/Prototype/Pages/ComputeNailsPage.xaml`.
- `PATH` = `ui/modern/windows-winui3/Prototype/Pages/ComputePage.xaml`.
- `GEN` = `tools/gen_field_matrix.py` on branch `feat/winui3-functional-ui-matrix` (provisional values only).

The token is written in lower case, the words joined by `_` (it matches `^[a-z0-9_-]+$`). The "UI label" column is the text of the control; the token spelling follows the owner's decision (see "Decisions of the owner" below).

### `adjustments.type` (picture type)

| Token | UI label | Source |
| --- | --- | --- |
| `solid_shapes` | Solid shapes | `PATH` 226-233 (Picture type); `REQ` 332 (flat 100% opaque black and white areas), 349 (§5.1) |
| `photograph` | Photograph | `PATH` 239-251; `REQ` 332 (photo with shades), 356 (§5.2) |

### `compute_nails.placement`

| Token | UI label | Source |
| --- | --- | --- |
| `outline` | Evenly along the outline | `NAILS` 30-38; `REQ` 205 (uniform distribution on a circle, regular spacing along the sides) |
| `edge` | Along the strong edges of the image | `NAILS` 41-56; `REQ` 199 (edge detection); `DM` 28 (member `edge`); `GEN` 1033 |
| `density` | Denser where the image is darker | `NAILS` 59-74; `REQ` 200 (ink density); `DM` 29 (member `density`) |
| `mesh` | In a structured inner mesh | `NAILS` 77-85; `REQ` 201 (adaptive grid / Delaunay); `DM` 29 (member `mesh`) |

### `compute_path.fill_pattern`

| Token | UI label | Source |
| --- | --- | --- |
| `none` | (no fill pattern; the value for a `photograph` picture) | Decision 3 below |
| `hatching` | Hatching | `PATH` 273; `REQ` 351 |
| `triangulation` | Triangulation | `PATH` 282; `REQ` 352 |
| `polygonal_patterns` | Polygonal patterns | `PATH` 291; `REQ` 353 |
| `eulerian_path` | Eulerian path | `PATH` 294-300; `REQ` 354 |

### `compute_path.resolution`

| Token | UI label | Source |
| --- | --- | --- |
| `standard` | 1 px per string | `PATH` 488; `REQ` 378 (standard recommendation); `GEN` 1038 |
| `high_quality` | 2 px, high quality | `PATH` 489; `REQ` 381 |
| `low_memory` | 0.5 px, low memory | `PATH` 490; `REQ` 382 |

### `adjustments.mode` (colour mode)

| Token | Meaning | Source |
| --- | --- | --- |
| `gray` | Gray levels | `GEN` 1030; decision 1 below |
| `color` | Colour | `GEN` 1030; decision 1 below |

It is the colour mode, not the computation mode.

### `compute_path.mode` (algorithm)

| Token | UI label | Source |
| --- | --- | --- |
| `greedy` | Greedy | `GEN` 1036; `PATH` 330-377; `REQ` 5.2 |
| `least_squares` | Least squares (LSQR / NNLS) | `PATH` 330-377; `REQ` 5.2 |
| `metaheuristic` | Metaheuristic | `PATH` 330-377; `REQ` 5.2 |

### Fields that were already closed (for the record)

| Field | Allowed values | Source |
| --- | --- | --- |
| `network.mode` | `local` | `DM` 22; spec FR-032 |
| `adjustments.invert_mode` | `auto`, `manual` | `DM` 26; `REQ` 340 (automatic inversion) |
| `compute_path.engine` | `auto` (Automatic), `cpu` (CPU), `gpu` (GPU) | `DM` 32; `PATH` 495-497 |
| `compute_path.strategy` | `sequential` (Sequential), `interleaved` (Interleaved) | `DM` 32; `PATH` 429, 451 |

### `compute_nails.edge`, `.density`, `.mesh` (closed objects)

Each is an object with exactly the members below; an unknown member, a missing member, a wrong type or a value out of range is refused (`LOOMORA_ERR_INVALID_ITEM`, field name `compute_nails.edge.<member>`, and so on). The member names are the proposed snake_case form of the UI header; the types, tokens and ranges are those of the controls.

| Object | Member | Type and range | Allowed tokens | Source |
| --- | --- | --- | --- | --- |
| `edge` | `detector` | token | `canny`, `sobel` | `NAILS` 98-103; `REQ` 199 |
| `edge` | `low_threshold` | integer, 0 to 255 | | `NAILS` 110-113 |
| `edge` | `high_threshold` | integer, 0 to 255 | | `NAILS` 114-117 |
| `density` | `method` | token | `blue_noise`, `voronoi_halftoning`, `poisson_disk_sampling` | `NAILS` 122-128; `REQ` 200 |
| `density` | `percent` | number, 0 to 100 | | `NAILS` 130-133 |
| `mesh` | `method` | token | `adaptive_grid`, `delaunay_triangulation` | `NAILS` 137-142; `REQ` 201 |
| `mesh` | `grid_spacing_mm` | number, 1 to 100 mm | | `NAILS` 144-147 |

### Decisions of the owner (2026-11-22)

> **Amended by ADR 0035 (2026-11-27).** Decision 7 below no longer applies to the fit (rectangular or circular) and the centring (subject, frame or manual) of a composition: both are stored as members of `compositions.<id>` in `compute.json` (ADR 0035, decision 2, no longer applies). The other UI parameters of decision 7 are still not stored. The text below is kept as it was.

Rule applied: security and stability first, so the smaller closed set and the lower bound.

1. `adjustments.mode` is the colour mode, closed list `gray`, `color`; it is not the computation mode. Reason: the only value set any document uses for it, and a closed set of two is the safest.
2. `compute_path.mode` is the algorithm, closed list `greedy`, `least_squares`, `metaheuristic`. Reason: it matches the UI "Algorithm" list and `REQ` 5.2; vector and photographic modes are already carried by `adjustments.type`.
3. `compute_path.fill_pattern` is a closed list of five values: `none`, `hatching`, `triangulation`, `polygonal_patterns`, `eulerian_path`. `none` is the value for a photograph. No cross-field rule is added. Reason: the field stays required and uniform, and no rule between two fields has to be validated.
4. Every token is lower snake_case, and the photograph type is spelled `photograph` (not `photo`). Reason: one spelling rule, the same as the UI label.
5. The member names of `edge`, `density` and `mesh` are the names written in the section `compute_nails.edge, .density, .mesh`; the `GEN` placeholders (`edge.count`, `density.levels`, `mesh.subdivisions`) are dropped. Reason: those names come from the UI controls.
6. The members of `edge`, `density` and `mesh` are required by `placement`: `edge` for `placement` `edge`, `density` for `density`, `mesh` for `mesh`; `outline` takes none of the three. `high_threshold` must be at least `low_threshold`. An object present for another placement, or a value out of range, is refused with `LOOMORA_ERR_INVALID_ITEM` naming the field. Reason: no ignored data, so what is stored is what is used.
7. The UI parameters that have no member in the frozen schema (nail count, target nailing areas, computed layout name, hatching angle and step, polygon shape, algorithm parameters, maximum string length, error threshold) are NOT added in this freeze. Known gap: they must be added by an amendment of this ADR before tasks T086 and T087 (compute pages) are implemented. Reason: the schema stays frozen; extending it needs its own decision.
8. Lower bounds: `gamma` 3, `blur` 10, `line_count` 100000 (the stricter prototype values). Reason: the smaller accepted range limits the cost and the risk of a hostile or corrupt file.

## Rejected alternatives

- **(B) Format 1.1 with a first-class `jobs.json`**: a cleaner long-term shape, but a contract change: new schema, new checker rules, owner approval and an ADR on spec 002.
- **(C) Parameters in application data keyed by project id**: lost when the project file is moved, and it violates FR-007 ("everything the person created is in the file").

## Consequences

- The `x-loomora/jobs.json` entry is a new persisted shape. Spec 004 writes its tests before its code, as constitution principle IV requires: the validation and normalisation of the entry in the `jobs` module (for example `core/tests/jobs/test_jobs.cpp`) and the field matrix tests.
- ADR 0024 (no automated tests) applies to spec 003 only. It does not cover spec 004.
- A `light` export does not carry the compute parameters; a full export does.
