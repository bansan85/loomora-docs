# ADR 0033: Amendment of ADR 0028, the compute nails members of compute.json

- **Status**: accepted (owner validation of spec 005, 2026-11-27); point 6 added 2026-12-01 (owner decision)
- **Date**: 2026-11-27
- **Spike / requirement**: spec 005 (`specs/005-nail-generation`, plan open points 5 to 7; tasks T007 (b), T010) / FR-002, FR-013

## Context

Spec 005 (nail generation) fills the `compute_nails` member of `compute.json` (ADR 0029) and needs two members in it that ADR 0028 does not give: the number of nails requested (`count`) and the seed of the placement (`seed`). The spec also settles three points that ADR 0028 left open: the picture a placement requires, the thresholds of the edge detector and the minimum distance of a layout. This record amends ADR 0028 on these points only. The other member rules of ADR 0025, 0026 and 0028 stay in force.

## Decision

1. **`count`** is required: an integer from 5 to 100000, the number of nails requested. The number actually placed is not stored.
2. **`seed`** is required: 16 lowercase hexadecimal digits. It is set once with the parameters and has no page control (FR-013).
3. **`image`** is required only for `edge`, `density` and `mesh`. For `outline` it is optional: when no picture is given, the member is absent from the file, never `null`.
4. **Thresholds**: `edge.low_threshold` and `edge.high_threshold` are both required with `edge`, whatever the detector, and `high_threshold` is not below `low_threshold` for either detector.
5. **`min_distance_mm`** of a layout (`layouts` entry) is greater than 0 and at most 1000, so a zero minimum distance is refused, as FR-002 requires. The placement check and the stored entry both refuse it.
6. **`contours`** is an optional member of the `mesh` object: a boolean. The object exists only with the placement `mesh` (decision 6 of ADR 0025). When the member is absent, its value is `true`. Its meaning:
   - `true`: the mesh takes the outlines of the solid shape of the picture, their contours and their interior, intersected with the form of the layout (inside the outer contour, outside the exclusion zones). Solid shapes only.
   - `false`: the mesh takes only the initial form of the layout (the outer contour and the exclusion zones), as before this point.
   For a photographic picture, an absent member is taken as `false` without a refusal, so a file saved before this point is not refused. An explicit `true` is refused by the placement check (`mesh.contours`: solid shape picture required). A solid shape with no part of its outline inside the layout (a uniform picture, background only, or outside the layout) is refused by the placement check and by the run, with the message `mesh.contours`: no solid shape of the picture lies in the layout; this applies to an absent member too, since its value is then `true`. A side of the shape outline that touches another side, or comes within 1 µm of it, is left out of the triangulation; the number of such sides is written in the placement report as `dropped_constraint_sides` (only for the mesh with `contours`, 0 for the adaptive grid), and the run text shows it. The member is optional, so the format version stays 1, as `edge.black_white_threshold` does in ADR 0036.

## Consequences

- The schema `specs/002-loomora-file-format/contracts/schemas/compute.schema.json` makes `image` conditional on `placement` through commit 755c979 (point 3). Points 1, 2 and 5 are not in the schema yet: `count` and `seed` are not in its `required` list, and `layouts.min_distance_mm` still has `minimum` 0 where it needs `exclusiveMinimum` 0. This is the matching schema edit of T007 (c), still to be made.
- The backend rules (T028) and the tests (T017) follow this record.
- The schema has no `mesh.contours` member yet: it is added with the schema edits above.
- A project saved before point 6 has no `mesh.contours`, so its mesh placement reads `true` and, for a solid shape, computes other nails than before. The owner accepted this by choosing `true` as the default. A mesh project with a uniform or out-of-layout solid picture is refused by the new check (point 6), where it used to compute.
- The placement report contract of spec 005 gains `dropped_constraint_sides` (point 6). The schema `compute.schema.json` gains `contours` (optional boolean, in the closed `mesh` object); until it does, files written by the page fail `tools/check_loomora.py`.
- This record declares no fallback.
