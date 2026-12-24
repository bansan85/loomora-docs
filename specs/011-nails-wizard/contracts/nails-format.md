# Contract: Nails in the `.loomora` format

**Scope**: the rules of the file that ADR 0044 changes. The shape of every entry stays as spec 002 defines it, except the members named here.

**Format version**: 1.0, unchanged. Files that break a rule below fail validation. No conversion is provided.

## 1. Where each fill stores its nails

| Fill (`placement`) | Reads the image | Nails stored in | `compute_nails` member `composition` | `compute_nails` member `nails` |
|---|---|---|---|---|
| `outline` | no | the nailing area (`layouts`) | optional | not allowed |
| `interior` (mesh without contours) | no | the nailing area; with `outline` true, the outline of the nailing area too | optional | not allowed |
| file import (CSV, TSV, JSON, SVG, DXF) | no | the nailing area | not applicable | not applicable |
| `edge` | yes (tones, black and white threshold for a photograph) | not stored | **required** | not allowed |
| `density` | yes (tones) | not stored | **required** | not allowed |
| `mesh` with `contours` true | yes (geometry of solid shapes) | not stored | **required** | not allowed |
| `motif` | yes (geometry of solid shapes) | not stored | **required** | not allowed |

`mesh` with `contours` false is nailing area only (ADR 0033 point 6 keeps its meaning).

## 2. Image type against fill

| Image (`adjustments.type`) | Allowed fills |
|---|---|
| `photograph` | `outline`, `interior`, `edge`, `density` |
| `solid_shapes` | `outline`, `interior`, `edge`, `mesh` with contours, `motif` |
| no image | `outline`, `interior` |

A composition that asks for a fill outside its row is refused with the code `jobs.fill_not_allowed` and the reason "needs solid shapes" (motif, mesh with contours on a photograph), "needs a photograph" (density on solid shapes) or "a fill needs an image" (no image), as the case requires. The refusal is produced by the core, read by the page (FR-007, FR-019).

## 3. Members changed

| Schema | Member | Change |
|---|---|---|
| `layout.schema.json` | `nails` (list of nails) | Documented as nailing-area-only nails. Dependent placements never write it. |
| `compute.schema.json`, object `compute_nails` | `composition` | Required when `placement` is one of `edge`, `density`, `motif`, or `mesh` with `contours` true. |
| `compute.schema.json`, object `compute_nails` | `nails` | Not allowed for those placements. |
| `compute.schema.json`, object `layouts` entry | `outline` | Optional boolean, `false` when absent. `true` is for the interior fill (`mesh` with `contours` false), with either `mesh.method`: it adds one nail every `mesh.grid_spacing_mm` along the outline of the nailing area (data-model.md, nailing area table). The Supports editor sets it with the Combine with outline check box of the Interior fill (spec 014, contracts/ui.md). |
| `compute.schema.json`, object `layouts` entry | `method` | Optional string, `delaunay` or `grid`, `grid` when absent. The placement of the interior of the nailing area, apart from `outline` (data-model.md, nailing area table). Absent adds no member on write. Another value is refused with the field `method`. |
| `compute.schema.json`, object `layouts` entry | `fill` | Optional string, `interior` or `outline`, `outline` when absent. Stored as given, so a reopened set keeps its fill (data-model.md, nailing area table). Another value is refused with the field `fill`. |
| `compute.schema.json`, object `layouts` entry | `grid_spacing_mm` | Optional number, greater than 0 and at most 100 (mm). Stored as given. Absent means that no grid spacing is stored. Another value is refused with the field `grid_spacing_mm`. |

Both schemas are in `docs/implementation/specs/002-loomora-file-format/contracts/schemas/` (submodule). Their change goes on a docs branch with this contract as the reference (constitution VIII).

## 4. Validation codes

| Code | When |
|---|---|
| `jobs.composition_required` | An image-dependent placement has no `composition`. |
| `jobs.nails_not_allowed` | A `nails` member is present on an image-dependent placement. |
| `jobs.fill_not_allowed` | The fill is not allowed for the image type of its composition (section 2). |
| `jobs.nailing_area_in_use` | A nailing area is deleted while a composition uses it (FR-016). |

The codes follow the existing `jobs.*` naming of `jobs.composition_incomplete` (ADR 0035 point 3). The codes are reported in the validation report, not in a new error enum.

## 5. What a reader must not assume

- A layout's `nails` for an image-dependent placement are not the nails of the composition. They can be stale from an old file (ADR 0044, point 6). A reader ignores them for those fills.
- The nails of an image-dependent composition are the output of the placement run with the composition's image, the nailing area offset, settings and seed (ADR 0034).
