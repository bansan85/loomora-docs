# ADR 0039: Compute path model, transparency layers over the support colour

- **Status**: proposed (pending owner validation)
- Amended by ADR 0040: the transparency of a job is the spool's opacity.
- **Date**: 2026-12-03
- **Spike / requirement**: spec `specs/006-path-computation` (in the main repository); amends ADR 0026, point 1 (the members of `compute_path`)

## Context

ADR 0026 point 1 keeps `string_diameter_mm` and `contrast` as members of `compute_path`, with the ranges of ADR 0025. The Compute path page does not offer `contrast`, and the computation does not use it. The string diameter does not belong to the job either: each step runs on a spool, and the string of that step has the diameter of its spool.

The owner has also decided the model of the path computation. The strings are transparent layers laid over the support. Each pixel of the picture must reach a target transmittance, which comes from its adjusted luma, and the number of layers a pixel receives follows from that target. The preview shows the strings over the support colour, and the picture is not drawn on the Compute path.

This record gives that model and the changes of `compute_path` that follow from it. The old and the new files both stay valid.

## Decision

1. **Transparency.** A string layer of transparency `a` multiplies the transmittance of each pixel it crosses by `1 - a`. After `k` layers the transmittance of the pixel is `(1 - a)^k`. The transparency `a` is from 0.001 to 1 (inclusive): a value outside this range is refused by the request and by the job check, with the message "must be from 0.001 to 1".
2. **Target transmittance.** The target transmittance `T` of a pixel comes from its adjusted luma `L`, from 0 to 255, the adjustments of the composition being applied first:
   - photographs: `T = L / 255` (linear);
   - solid shapes: `T = 1` when `L >= 250`, else `T = L / 255`.

   `T` is clamped to the range `[1/255, 1]`.
3. **Layer count.** The number of layers of a pixel is `k = ln(T) / ln(1 - a)`. In this calculation the transparency `a` is clamped to at most 0.999.
4. **Residual and error.** The residual of the path algorithm is the layer count: each string consumes one layer on each pixel it crosses. The error reported is the transmittance error, in percent: `error (%) = 100 x (mean over the masked pixels of |T_reached - T_target|)`, with `T = (1 - a)^layers`. The error is between 0 and 100 %, and it is 100 % when every pixel is fully wrong.
5. **Arithmetic.** The logarithms are computed with integer fixed-point arithmetic and tables. No floating-point transcendental function is used, so that the results are identical on all platforms, as the exact vectors require.
6. **Support colour.** The support colour is the paper: the canvas starts in the support colour, and the result is the paper seen through the layers.
7. **String diameter.** The string diameter of each step is the diameter of its spool. `compute_path.string_diameter_mm` is no longer required. A file that still has it is accepted and ignored.
8. **Contrast.** The member `compute_path.contrast` is removed from the Compute path: the page does not offer it and the computation does not use it. A file that still has it is accepted and ignored. The contrast of the composition is unchanged.
9. **Preview.** The Compute path preview shows the support colour with the strings over it, and the picture is not drawn there. A click on the drawing of a finished job opens it at the computation size (the canvas of the job at its resolution level, 0.5, 1 or 2 px per string, one pixel per canvas pixel) in a viewer over the window, 90 % of its size, centred. The pointer's position across the viewer gives the part of the drawing at its centre: at a fraction `f` of the viewer's width, the point at `f` of the drawing's width is at the centre, clamped so that the drawing's edges stay in the viewer.
10. **Last known docs commit.** This record is written on the docs repository branch `docs/adr-0039-compute-path-model`, stacked on `docs/adr-0038-layout-offset` at commit `0373f1a`, the last known docs commit. The submodule pointer of the main repository is fixed later, after the owner validates this record.

## Consequences

- **No version bump, no migration.** As in ADR 0029, the format stays `major 1, minor 0`. A file with `string_diameter_mm` or `contrast` in `compute_path` stays valid and the two members are ignored; a file without them is valid too, as they are no longer required.
- **Transparency range.** The transparency of a string layer is from 0.001 to 1 (inclusive), as decision 1 sets. It replaces the range of ADR 0025 (greater than 0, at most 1) for `compute_path.transparency`: a value below 0.001 is refused by the request and by the job check, with the message "must be from 0.001 to 1".
- The official schema `specs/002-loomora-file-format/contracts/schemas/compute.schema.json` no longer lists `string_diameter_mm` and `contrast` as required members of `compute_path`, and each of them carries a description saying it is accepted and ignored since this record. The schema edit is its own commit on the branch.
- Point to note for the stage: the transparency of the strings on the stage is drawn element by element, each string being one drawn element with its own transparency. Its opacity is reduced with the view: a stage pixel crossed by `ratio` canvas pixels stacks about `ratio` times more strings, so each string's opacity `a` becomes `1 - (1 - a)^(1 / ratio)`, unchanged when `ratio` is 1 or less. The thumbnails of the core are the mean of the canvas drawing (no stacking), so they need no such reduction.
- **Error and threshold.** The error is `error (%) = 100 x (mean over the masked pixels of |T_reached - T_target|)`, with `T = (1 - a)^layers`; it is between 0 and 100 %, and 100 % when every pixel is fully wrong. The threshold values of the path job (`compute_path.error_threshold_pct`) keep their meaning on this scale; their defaults are reviewed later.
- **Arithmetic.** The layer counts and the error use fixed-point integer arithmetic, with no floating-point transcendental function, so the results are identical on every platform.
- The implementation (the core, the Compute path page and the tests) is not in this record. Its tests are written first, as the project rule requires.

## Open point

None beyond the owner's validation of this record.
