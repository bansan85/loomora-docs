# ADR 0038: Nail layout offset, the position of a layout's nails in its stage

- **Status**: proposed (pending owner validation)
- **Date**: 2026-12-03
- **Spike / requirement**: spec `specs/007-job-composition` (in the main repository), FR-011 (a refused move); amends ADR 0029 and ADR 0033 (the members of the `layouts` entries of `compute.json`)

## Context

A nail layout is an entry of `layouts` in `compute.json` (ADR 0029). Its members are `min_distance_mm` and `nail_diameter_mm` (ADR 0033, point 5 for the minimum distance). The official schema has no member that gives the position of the layout's nails relative to the origin of its stage, the layout's reference point. The Layouts page lets the person drag a layout, and the position reached has nowhere to be kept.

ADR 0035 stores the offset of a composition, which places a layout on its support. Its point 4 and its context also say that the nails of a layout keep their coordinates relative to the support centre. The owner now decides that the position of the nails belongs to the layout itself, relative to its own reference point. This record gives the rule and leaves the open points of Consequences to the owner.

## Decision

1. **Member `offset_mm`.** Each entry of `layouts` (keyed by layout id) may have one optional member `offset_mm`: an array of two numbers `[x, y]`, in millimetres. It is the position of the layout's nails and contour relative to the layout's reference point, the origin of its stage. When the member is absent, the offset is `[0, 0]`. The member is never `null`.
2. **Range.** The two numbers are not bounded, as the composition offset of ADR 0035 (`x` and `y`) is not bounded in the schema.
3. **Use.** The core applies the offset wherever the shape or the nails of the layout are used: nail placement, nail generation and the fit check `loomora_composition_fit_check` (ADR 0035, point 7).
4. **Writing from the Layouts page.** The Layouts page writes `offset_mm` when the person releases a drag. It follows the rule of the composition offset (ADR 0035): only a changed offset is committed, and a refused move keeps the last valid offset.
5. **No version bump, no migration.** As in ADR 0029, the format stays `major 1, minor 0`. A file without the member stays valid and reads as `[0, 0]`.
6. **Amendments.** This record amends ADR 0029 (the members of the `layouts` entries of the official entry `compute.json`) and ADR 0033 (point 5 lists the members of a `layouts` entry; `offset_mm` is added to them). The other members and rules of ADR 0025, 0026, 0028 and 0033 stay in force.
7. **Last known docs commit.** This record is written on the docs repository at commit 4294708 (`merge: docs/compute-path-mode`), the last known commit. The submodule pointer of the main repository is fixed later, after the owner validates this record.

## Rejected alternatives

- **Move the stored nails at each drag**: each move would rewrite the nails of the layout, and the nails would no longer be the ones placed on the picture. The offset keeps them where they were placed, as ADR 0035 point 4 does for the composition.
- **Keep the position in the composition only**: a layout used by several compositions would then have one position per composition, not one per layout relative to its own reference point.
- **Raise the format to 1.1**: not needed, as for ADR 0029. The member is optional, and a file without it is valid.

## Consequences

- The official schema `specs/002-loomora-file-format/contracts/schemas/compute.schema.json` gets `offset_mm` in the `layouts` entries: an array of exactly two numbers, not required. Its description cites this record. The schema edit is in the same commit as this record.
- **Two origins, to be decided by the owner.** ADR 0035 point 4 places the nails of a layout relative to the support centre, and this record places them relative to the layout's reference point. The record does not say whether the two offsets add up (the layout offset, then the composition offset) or whether one of them is used alone. The core must not be changed before this is decided.
- **Two shapes of offset in the same file.** The composition `offset` of the schema is an object `{x, y}`, while `offset_mm` and `composition_offset_mm` (ADR 0035, point 7) are arrays `[x, y]`. This record keeps the array the owner chose; the owner may want the shapes aligned.
- **Refused move, to be decided.** The owner's rule says that a refused move keeps the last valid offset, but it does not name the check that refuses it. A candidate is the fit check of ADR 0035, point 7, run for each composition that uses the layout. This record does not choose it.
- A move does not regenerate the nails of the layout, as ADR 0035 point 4 says for the composition: the person regenerates them.
- The implementation (the core, the Layouts page and the tests) is not in this record. Its tests are written first, as the project rule requires, and this record declares no fallback.
