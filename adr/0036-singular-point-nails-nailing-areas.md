# ADR 0036: Singular-point nails: fixed target nailing areas and the black-and-white threshold

- **Status**: accepted (owner decision, 2026-11-28; supersedes point 1 of ADR 0028)
- **Date**: 2026-11-28
- **Spike / requirement**: spec `specs/008-singular-point-nails` (in the main repository) / FR-010, FR-011, FR-012, FR-013

## Context

The Nails page of ADR 0028 has three check boxes, "Outer edge", "Inner edges (exclusion zones)" and "Interior". Their values are stored as the object `targets` of `compute_nails` (ADR 0028, point 1, with the rule that `targets.interior` is `true` only for the placements `density` and `mesh`).

Spec 008 adds the placement "Along the singular points of the image" (token `edge`, automation id `nails.placement-edges-radio`). It puts each nail on a singular point of the image (a sharp corner or a curvature extremum of the shape), on the outer contour, on an exclusion contour or inside the layout, with the edge distance of point 1 applied to each nail. The nailing areas a placement uses follow from its type. They are not a choice of the person: FR-012 fixes them for every placement. A check box that the page would show and the core would not use breaks the rule that what is stored is what is used (ADR 0025, decision 6; ADR 0028).

The singular-point placement also needs a threshold. For a Photograph, the image is converted to black and white to find the shape outline, which fills the nails when there are fewer singular points than requested (FR-007a). This threshold is a separate integer, not the Canny thresholds of the edge detector (spec 008, research R10). Its default is the automatic threshold of the image, the Otsu value of the 8-bit luminance histogram, computed by the core so that every UI gives the same default. Solid shapes have exact outlines and do not use it (FR-011).

## Decision

Owner decisions of 2026-11-28, in force from the same day.

1. **The `targets` member is removed.** `compute_nails` has no `targets` member. The nailing areas of a placement are those of FR-012:

| Placement | Outer contour | Exclusion contours | Interior |
| --- | --- | --- | --- |
| Evenly along the outline (`outline`) | yes | yes | no |
| Along the singular points of the image (`edge`) | yes | yes | yes |
| Denser where the image is darker (`density`) | yes | yes | yes |
| In a structured mesh (`mesh`) | yes | yes | yes |

   The Nails page offers none of the three check boxes, for any placement. The stored computation holds no target nailing areas. A project file that still holds a `targets` member opens: the member is ignored and is not written at the next save (FR-013). It is not a refusal. This replaces point 1 of ADR 0028 as a whole, including the rule on `targets.interior`. The other members of its point 1 (`computed_name` and the rest of `compute_nails`) stay as they are.

   **Amended 2026-12-25:** Every placement, the mesh included, keeps each nail at least the minimum distance from the edge of the support, and so do the anchored and motif nails of the images. That edge is the support outline before its clip to the nailing area, so a nailing area that shares an edge with the support places no nail on that edge. No nail on the outer contour gets an exemption, and a nail closer than that is not kept, with the reason `min_distance`. Nails on the exclusion contours are not on the support edge and keep the rule of this record.

2. **`edge.black_white_threshold` is added.** The object `edge` (required for the placement `edge`, refused for the others, as in ADR 0025) gets one optional member, `black_white_threshold`, an integer from 0 to 255, the range of the other thresholds of the file.
   - It is written by the singular-point placement.
   - It is used only for a Photograph, to convert the adjusted image to black and white for the shape outline (FR-007a, FR-011). The class that covers the image border is the background.
   - For a Solid shape it is accepted and kept, but not used.
   - When it is absent (a file saved before this record), the automatic threshold of the image is used: the Otsu default of the Context section, computed by the core.
   - The member is not required, so no migration is needed and the format version stays 1, as ADR 0029 and ADR 0033 kept it.

   **Amended 2026-12-24:** The image border is not part of the shape. A shape outline cut by the image border is an open arc with both ends on the border. The arc is not closed along the border. Its nails lie on the arc only, with a margin of half a nail spacing at each end, so no nail lies on the image border. The contour mode uses the open arc the same way it uses a closed loop, with the arc's ends not joined. Spec 008, FR-002b, states the same rule.

3. **Nothing else changes.** The detector and its thresholds (`low_threshold`, `high_threshold`) keep their meaning. The placement tokens and the other members of `compute_nails` are unchanged.

## Rejected alternatives

- **Keep the three check boxes, or keep the `targets` member and ignore it**: the person would choose nailing areas that the core does not use, and a dead field would stay in the format.
- **Store the nailing areas of each placement in the file**: the placement already decides them, and a stored copy could disagree with it.
- **Reuse the Canny thresholds for the shape outline**: the owner set a separate integer threshold for it (spec 008, research R10).
- **Compute the Otsu default in each UI**: one implementation per UI would break the parity of the interfaces; the core computes it.
- **Make `black_white_threshold` required**: an older file would need a migration, against ADR 0029, which kept the format without migration.

## Consequences

- The official schema `specs/002-loomora-file-format/contracts/schemas/compute.schema.json` (of the documentation repository; `docs/implementation/specs/002-loomora-file-format/contracts/schemas/compute.schema.json` in the main repository) loses `targets` in `compute_nails` and the rule on `targets.interior`, and gains `edge.black_white_threshold` (integer, 0 to 255). Its description now cites this record. The schema change is made in the same documentation branch as this record.
- The reader of `compute.json` takes `edge.black_white_threshold` (integer from 0 to 255; absent means the automatic threshold of the image) and neither reads nor writes `targets`. A file that holds `targets` is read without error and saved without it.
- Spec 005 is superseded for the nailing areas: its FR-011 (mesh inside the support only), FR-012 ("Interior"), FR-017 (saved target nailing areas) and the "at least one nailing area" rule of its edge cases are replaced by spec 008. Requirements document §3.4, item 1, follows when spec 008 is implemented.
- ADR 0028 keeps its text; a note at the top points here for its point 1.
- This record declares no fallback: the behaviour is the same on every platform and UI.
- To verify when spec 008 is implemented: the `jobs` tests (a `targets` member is ignored and not written; `black_white_threshold` refuses a value outside 0 to 255 and a fraction; an absent member gives the automatic threshold), the schema check of the file, and the field matrix of the Compute nails page (no nailing area option, the placement nailing areas of FR-012).
