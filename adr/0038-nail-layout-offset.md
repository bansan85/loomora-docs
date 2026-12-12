# ADR 0038: Nail layout offset, the position of a layout in the support frame

- **Status**: proposed (pending owner validation)
- **Date**: 2026-12-03
- **Spike / requirement**: spec `specs/007-job-composition` (in the main repository), FR-011 (a refused move); amends ADR 0029 and ADR 0033 (the members of the `layouts` entries of `compute.json`)

## Context

A nail layout is an entry of `layouts` in `compute.json` (ADR 0029). Its members are `min_distance_mm` and `nail_diameter_mm` (ADR 0033, point 5 for the minimum distance). The official schema has no member that gives the position of a layout on its support. The Nails page does not move a stored zone: it is read only there. The offset of a new zone is set in the Nails wizard, before the zone is stored (specs/011-nails-wizard, FR-003 and FR-005).

ADR 0035 stores the offset of a composition, which places a layout on its support. Its point 4 and its context also say that the nails of a layout keep their coordinates relative to the support centre. The owner decides that the position of the layout belongs to the layout itself: the position of its centre in the support frame, where the support centre is always (0, 0). Both offsets are therefore measured in the support frame. This record gives the rule and leaves the open point of Consequences to the owner.

## Decision

1. **Member `offset_mm`.** Each entry of `layouts` (keyed by layout id) may have one optional member `offset_mm`: an object `{x, y}` of two numbers, in millimetres, the same form as the `offset` of a composition in the schema (ADR 0035). It is the position of the centre of the layout in the support frame, the support centre being (0, 0). When the member is absent, the offset is `{x: 0, y: 0}`. The member is never `null`.
2. **Range.** The two numbers are not bounded, as the `x` and `y` of the composition offset are not bounded in the schema.
3. **Use.** The core applies the offset wherever the shape or the nails of the layout are used: nail placement, nail generation and the fit check `loomora_composition_fit_check` (ADR 0035, point 7).
4. **Zone offset on the Nails page.** The Nails page does not change the offset of a stored zone: it is read only (specs/011-nails-wizard, FR-003). The offset of a new zone is set in the Nails wizard, by its boxes or a drag on the stage, before the zone is stored (specs/011-nails-wizard, FR-005).
5. **No version bump, no migration.** As in ADR 0029, the format stays `major 1, minor 0`. A file without the member stays valid and reads as `{x: 0, y: 0}`.
6. **Amendments.** This record amends ADR 0029 (the members of the `layouts` entries of the official entry `compute.json`) and ADR 0033 (point 5 lists the members of a `layouts` entry; `offset_mm` is added to them). The other members and rules of ADR 0025, 0026, 0028 and 0033 stay in force.
7. **Last known docs commit.** This record is written on the docs repository at commit 4294708 (`merge: docs/compute-path-mode`), the last known commit. The submodule pointer of the main repository is fixed later, after the owner validates this record.

Example of an entry, values in millimetres in the support frame:

```json
"layouts": {
  "3": {
    "min_distance_mm": 2,
    "nail_diameter_mm": 1,
    "offset_mm": { "x": 12.5, "y": -4 }
  }
}
```

## Rejected alternatives

- **Move the stored nails at each drag**: each move would rewrite the nails of the layout, and the nails would no longer be the ones placed on the picture. The offset keeps them where they were placed, as ADR 0035 point 4 does for the composition.
- **Keep the position in the composition only**: a layout used by several compositions would then have one position per composition, not one per layout.
- **Raise the format to 1.1**: not needed, as for ADR 0029. The member is optional, and a file without it is valid.

## Consequences

- The official schema `specs/002-loomora-file-format/contracts/schemas/compute.schema.json` gets `offset_mm` in the `layouts` entries: an object with the two required numbers `x` and `y`, the member itself not required. Its description says it is the centre of the layout in the support frame and cites this record. The schema edit is its own commit on the branch.
- **Open point, decided: do the layout offset and the composition offset add up?** ADR 0035 point 4 says the nails of a layout keep their coordinates relative to the support centre, and that the composition offset is applied when they are used. This record places the centre of the layout in the support frame. The decision is that the offset belongs to the zone only, and a composition has no offset of its own. The core applies the layout offset only (specs/011-nails-wizard/question.md, Q6, line 77: "Decision applied: A").
- The file shapes now match: `offset_mm` and the composition `offset` are both objects `{x, y}`. `composition_offset_mm` in `params_json` (ADR 0035, point 7) stays an array `[x, y]`; it is a parameter of the C API, not a member of the file, and this record does not change it.
- A move does not regenerate the nails of the layout, as ADR 0035 point 4 says for the composition: the person regenerates them.
- The implementation (the core, the Layouts page and the tests) is not in this record. Its tests are written first, as the project rule requires, and this record declares no fallback.
