# ADR 0025: The compute parameters are stored in an extension entry x-loomora/jobs.json

- **Status**: accepted (owner decision, 2026-11-22; schema frozen the same day)
- **Date**: 2026-11-22
- **Spike / requirement**: spec `specs/004-winui3-functional-ui` (in the main repository), FR-022, FR-034, FR-007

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
- Practical maxima: the numbers below have no maximum in a spec; they are the generator's maxima, frozen as written: `min_distance_mm` 1000, `nail_diameter_mm` 100, `string_diameter_mm` 100, `blur` 100, `gamma` 10, `nail_count` 100000, `line_count` 10000000.

## Closed token lists and content rules

Every token below is a closed list: a value outside its list is refused with `LOOMORA_ERR_INVALID_ITEM`, and the error names the field (for example `compute_path.resolution`). There is no free token. The matrix values `a` and `zzzz...` of the generator are placeholders and are replaced by the values below.

Sources (all paths are in the main repository unless stated):

- `REQ` = `docs/requirements-specification.md`.
- `DM` = `specs/004-winui3-functional-ui/data-model.md`.
- `NAILS` = `ui/modern/windows-winui3/Prototype/Pages/ComputeNailsPage.xaml`.
- `PATH` = `ui/modern/windows-winui3/Prototype/Pages/ComputePage.xaml`.
- `GEN` = `tools/gen_field_matrix.py` on branch `feat/winui3-functional-ui-matrix` (provisional values only).

The token is written in lower case, the words joined by `_` (it matches `^[a-z0-9_-]+$`). The "UI label" column is the text of the control; the token spelling is the owner's to confirm (see below).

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

### To confirm by the owner

Nothing below is invented; each item has no source in the documents, or the sources disagree.

1. `adjustments.mode`: no document defines it. `REQ` 332 says the type detection suggests "the suitable computation mode (§5)", and `tasks.md` T060 saves "type and mode"; `GEN` 1030 uses `gray` and `color` (a colour mode). Candidates: the colour mode (`gray`, `color`), or the computation mode of §5 (vector, photographic). List not closed.
2. `compute_path.mode`: `GEN` 1036 uses `greedy`; the UI "Algorithm" list (`PATH` 330-377) and `REQ` 5.2 name Greedy, Least squares (LSQR / NNLS) and Metaheuristic (genetic algorithm, simulated annealing); `REQ` 349-356 also names vector mode and photographic mode. Which of the two sets is `mode`, and its tokens, are not decided. List not closed.
3. `compute_path.fill_pattern` for a `photograph` picture: the field is required but no fill pattern applies; `GEN` uses `none`. Whether `none` is a member of the list, or the field is optional for a photograph, is not decided.
4. Token spelling: the words-joined-by-`_` rule, and the individual tokens derived from a UI label (`outline`, `solid_shapes`, `photograph` against the matrix `photo`, `high_quality`, `low_memory`, `eulerian_path`), are not written in any document.
5. Member names of `edge`, `density`, `mesh` (`detector`, `low_threshold`, `high_threshold`, `method`, `percent`, `grid_spacing_mm`): `GEN` uses other placeholders (`edge.count`, `density.levels`, `mesh.subdivisions`) that no document sources and that are replaced.
6. Which members of `edge`, `density`, `mesh` are required, and whether an object is required when its `placement` selects it (and refused or ignored otherwise): not stated. Whether `high_threshold` must be at least `low_threshold`: not stated.
7. `compute_nails` has no member for the nail count (UI: 5 to 100000, `NAILS` 168-176), the target zones (outer edge, inner edges, interior, `NAILS` 151-158) or the computed layout name (`NAILS` 180), and `compute_path` has none for the hatching angle and step, the polygon shape and cell size, the algorithm parameters (lambda, NNLS, variant, iterations, seed), the maximum string length or the error threshold (`PATH` 305-318, 379-402, 413-425), although the pages show them. The schema is frozen: they are not persisted, or the schema is extended by a new decision.
8. Ranges of the prototype controls differ from the frozen ranges (`gamma` up to 3 in `ImageEditorWindow.xaml` against 10, `blur` up to 10 against 100, `line_count` up to 100000 in `PATH` 413 against 10000000). The frozen ranges stay; whether the UI is aligned to them or they are narrowed is not decided.

## Rejected alternatives

- **(B) Format 1.1 with a first-class `jobs.json`**: a cleaner long-term shape, but a contract change: new schema, new checker rules, owner approval and an ADR on spec 002.
- **(C) Parameters in application data keyed by project id**: lost when the project file is moved, and it violates FR-007 ("everything the person created is in the file").

## Consequences

- The `x-loomora/jobs.json` entry is a new persisted shape. Spec 004 writes its tests before its code, as constitution principle IV requires: the validation and normalisation of the entry in the `jobs` module (for example `core/tests/jobs/test_jobs.cpp`) and the field matrix tests.
- ADR 0024 (no automated tests) applies to spec 003 only. It does not cover spec 004.
- A `light` export does not carry the compute parameters; a full export does.
