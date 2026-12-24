# Data Model: Nails wizard (nailing areas, compositions and fills)

**Date**: 2026-12-10 | **Spec**: [spec.md](spec.md) | **Rules**: [ADR 0044](../../docs/implementation/adr/0044-nail-sets-nailing-area-and-composition.md)

The model reuses the entries of the `.loomora` format (spec 002). Only the rules change. No entry is added.

## Nailing area (entry of `layouts`)

Meaning: a shape on one support, the place of its nails, and its nails when the fill reads only the nailing area.

| Field | Type | Rule |
|---|---|---|
| `id`, `name`, `frame` | as today | `name` unique among the nailing areas of the same support (existing rule). |
| `shape` | object (rectangle, circle, or file shape) | Existing shape members. |
| `offset_mm` | `[x, y]` | Existing offset (ADR 0038). Applied to every composition that uses the nailing area. |
| `min_distance_mm` | number | Greater than 0 and at most 1000 (ADR 0033 point 5). |
| `max_nails` | integer 1 to 100000, optional | Existing member (count). |
| `outline` | boolean, optional; `false` when absent | Combines the outline of the nailing area with the interior fill (`mesh` with `contours` false), with either `mesh.method`. `true` adds one nail every `mesh.grid_spacing_mm` along the outline, and the grid nodes on the outline give way to them. With `delaunay_triangulation` and `false`, the outline still constrains the triangulation but takes no nail. Refused for any other fill. |
| `method` | string, optional, `delaunay` or `grid`, `grid` when absent | Placement of the interior of the nailing area, apart from `outline`: `delaunay` (Delaunay triangulation) or `grid` (adaptive grid). Absent adds no member on write. Another value is refused with the field `method`. |
| `fill` | string, optional, `interior` or `outline`, `outline` when absent | Fill of the nailing area set: `interior` (the Interior fill) or `outline` (the Outline fill). Stored as given, so a reopened set keeps its fill. Another value is refused with the field `fill`. |
| `grid_spacing_mm` | number, optional, greater than 0 and at most 100 | Grid spacing of the nailing area set, in mm. Stored as given, so a reopened set keeps it. Absent means that no grid spacing is stored. Another value is refused with the field `grid_spacing_mm`. |
| `nails` | list in `nails.json` | **Nailing-area-only nails only** (ADR 0044). Written when a nailing-area-only fill is generated, or imported from a file. Empty for a nailing area that has no nailing-area-only fill. |
| `nail_count` | integer | Equals the number of nails in `nails.json` (existing rule). |

**Validation**: a nailing area used by at least one composition cannot be deleted (FR-016). The refusal names the compositions.

## Composition (entry of `compositions` in `compute.json`)

Meaning: a nailing area, at most one image with its adjustments and the settings of one fill. The offset belongs to the nailing area (see the nailing area table).

| Field | Type | Rule |
|---|---|---|
| `id` | integer | Existing. |
| `layout` | id of a nailing area | Required. Must be a nailing area of the same frame (FR-015). |
| `image` | id of an image, optional | Required when the fill reads the image (FR-007). Absent for no image. |
| `adjustments` | object | Existing image adjustments (brightness, contrast, and others of spec 007). |

**Validation**: a composition whose image type does not allow its fill is refused (table in `contracts/nails-format.md`). A composition whose nailing area or image is missing is kept and reported as incomplete (ADR 0035 point 3, unchanged).

## Fill settings (object `compute_nails` in `compute.json`)

Meaning: the fill of one composition and its parameters. Stored with the composition.

| Field | Type | Rule |
|---|---|---|
| `composition` | id | Required for an image-dependent fill (ADR 0044). Optional for a nailing-area-only fill, which uses the nailing area nails. |
| `placement` | token | One of `outline`, `motif`, `edge`, `density`, `mesh`. The interior fill is `mesh` with `contours` false (nailing area only), and `mesh` with `contours` true is the grid following the contours (ADR 0033 point 6). |
| `count` | integer 5 to 100000 | Requested number of nails (ADR 0033 point 1). |
| `seed` | 16 hexadecimal digits | Set once, not shown (FR-012, ADR 0033 point 2). |
| `min_distance_mm`, `diameter_mm` | numbers | As today. |
| parameter objects (`edge`, `density`, `mesh`, `motif`) | as today | Only the object of the chosen placement (ADR 0025 point 6). |
| `nails` | **not allowed** for an image-dependent placement | The nails are computed when needed (ADR 0044). |

**Validation**: an image-dependent placement without `composition` is refused (`jobs.cpp`). A `nails` member on an image-dependent placement is refused, so a file cannot hold nails that are not reproducible.

## Image (entry of `images`, existing)

Meaning: the image of the Images page, with its type (`photograph` or `solid_shapes`, ADR 0025 `adjustments.type`).

Not changed by this spec. Its type limits the fills (table in `contracts/nails-format.md`).

## State transitions

The page holds the tab of the wizard and the draft values until Generate nails. Generate nails first saves the new nailing area and the composition with its fill settings (spec FR-005, FR-014), then computes the nails and reports them. Only a nailing-area-only fill writes nails (to its nailing area).
