# ADR 0044: Nailing areas shared, image-dependent nails per composition

- **Status**: accepted by the owner (2026-12-10, given with the request to implement the nails prototype and to accept that files saved before this change may become unreadable)
- **Date**: 2026-12-10
- **Amends**: ADR 0033 points 1 to 3 and 6, ADR 0035 points 1 and 4, ADR 0038 (no change to the offset itself)
- **Spike / requirement**: spec `specs/011-nails-wizard` (in the main repository), its FR-001 to FR-022

> **Points 1, 3 and 5 amended by ADR 0046 (2026-12-22).** The Nails page is replaced by the String tab, and the Supports and Images pages gain their sub-tabs (point 1). Image-dependent nails are still not stored: the fill is an anchored rule of the image, `images.<id>.anchored`, and an anchored run stores its nails in its result (point 3). The format rule of point 5 is replaced by the exclusive nail sources of ADR 0046. The text below is kept as it was.

## Context

The Nails page holds that job. It replaces the three pages: Nail layouts, Composition and Compute nails. A layout stores its nailing area and its nails. Generate nails replaces the nails of the layout, so a layout shared by two compositions cannot hold nails that depend on their images.

The placements fall into two groups:

- **Nailing area only**: the nails depend on the nailing area (outline, grid without contours) and on nothing else. They do not change with the image.
- **Image dependent**: the nails read the image, either its tones (along the contour of the image, density) or the geometry of a solid shape (motif, grid following the contours).

Motif and grid following the contours are image dependent because the geometry of the solid shape changes their nails.

## Decision

1. **One Nails page** holds the wizard of five steps: support, nailing area and image, fill, options, generate. It replaces the three pages.
2. **Nailing-area-only nails** are stored in the layout, which is the nailing area. The layout keeps its nailing area, its number of nails, its minimum distance, its diameter and its offset. Every composition that uses the nailing area shares its nails, shifted by the nailing area offset of ADR 0038.
3. **Image-dependent nails** are not stored. A composition holds the settings of its fill (the placement and its parameters, as ADR 0028 defines them). The nails are recomputed from the image as edited, the nailing area offset, the settings and the seed. ADR 0034 guarantees that the same inputs give the same nails.
4. **Image types** limit the fills:
   - Photograph: outline, grid, along the contour of the image, density.
   - Solid shapes: all six fills.
   - No image: outline and grid.

   **Amended 2026-12-24:** solid shapes take every fill except density: outline, grid, edge, motif and mesh with contours. Density is for photographs only. The code refuses density on solid shapes (`core/src/placement/fill_rules.cpp`).
5. **Format**: the layout entries keep only nailing-area-only nails. The `compute_nails` object of an image-dependent fill references its composition (ADR 0035 point 1) and holds no nail list. The format version stays 1.0, as ADR 0035 and ADR 0038 kept it. Files that do not follow these rules fail validation.
6. **No conversion**: files saved before this change are neither converted nor guaranteed to open.

## Rejected alternatives

- **One nail entity per composition, for every fill**: simpler to explain, but a nailing area could no longer be shared by two compositions with nailing-area-only nails.
- **Stored image-dependent nails** (a file per composition, or a member of `compute.json`): the file must be rewritten at each change of the image, its adjustments or the offset. The deterministic placement makes the storage unnecessary. The cost is the time of each recomputation, measured before release.
- **Conversion of the old files**: the owner does not need the old files to stay readable.
- **Removing density and along the contour for photographs**: it removes two working features from photographs. The owner chose to keep every fill, and the image type limits only the fills that cannot apply.

## Consequences

- Compute path reads the nails of a composition. For an image-dependent fill, it computes them on each run.
- Generate nails writes nailing-area-only nails to the layout. For an image-dependent fill, it reports the result without storing nails.
- The motif fill uses the Motif placement of spec 010 (ADR 0042, still pending owner validation). Its engine and tokens are consumed, not redefined here.
- The `.loomora` schema and `tools/check_loomora.py` change in the same change (spec 002 contracts).
- Tests that cover the layout nails of image-dependent fills, and the UI scenarios of the three pages, are rewritten. This is listed in spec 011.
- The recomputation time for large nail counts is measured before the release.
