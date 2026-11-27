# ADR 0033: Amendment of ADR 0028, the compute nails members of compute.json

- **Status**: accepted (owner validation of spec 005, 2026-11-27)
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

## Consequences

- The schema `specs/002-loomora-file-format/contracts/schemas/compute.schema.json` makes `image` conditional on `placement` through commit 755c979 (point 3). Points 1, 2 and 5 are not in the schema yet: `count` and `seed` are not in its `required` list, and `layouts.min_distance_mm` still has `minimum` 0 where it needs `exclusiveMinimum` 0. This is the matching schema edit of T007 (c), still to be made.
- The backend rules (T028) and the tests (T017) follow this record.
- This record declares no fallback.
