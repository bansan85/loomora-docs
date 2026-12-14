# ADR 0045: Path strings as tangents, nails in the drawings

- **Status**: proposed (pending owner validation)
- **Date**: 2026-12-14
- **Spike / requirement**: spec `specs/006-path-computation`, research D4 and D5

## Context

The Compute path stage drew each string as a line between the centres of two consecutive nails. A string therefore started at the centre of its nail. A real string leaves the nail at its edge. Research D4 and D5 of spec 006 already set the tangent geometry, so the stage did not follow the research.

The real-size drawing (the PNG of the viewer) and the thumbnails had no nails. The drawings did not show the nails the strings wind around.

## Decision

1. **Strings on the stage.** The Compute path stage draws each string as the tangent between the effective circles (radius R + e/2) of two consecutive steps. The core computes the tangent. The stage looks up no nail position for the strings.
2. **Core API.** The core exports the strings through the struct `loomora_path_segment` and the function `loomora_path_job_segments`, with one segment per pair of consecutive steps. The signature and the rules are in `contracts/c-api-path.md`.
3. **Nails in the drawings.** The preview, the thumbnails and the real-size drawing draw the nails as opaque discs of the nail radius, under the strings. The nail colour and the layer rule are in the drawings rule of `contracts/c-api-path.md`.
4. **Layers over the nails.** A string layer lets (1 - alpha) of what lies below through. "Below" is the nail colour on a nail pixel and the support colour elsewhere. An averaged pixel mixes these colours as the contract gives. With no nail, the output does not change.

## Rejected alternatives

- **Tangents computed in each UI.** The stage would keep its own nail lookup and its own geometry. Rejected: the UIs hold no application logic (constitution II, see `contracts/ui-compute-path.md`), and each UI would repeat the same geometry.
- **Nails on the stage only.** Rejected: the thumbnails and the real-size drawing would keep strings with no nails, so the drawings would not match the stage.

## Consequences

- The stage no longer looks up nail positions for the strings. `contracts/ui-compute-path.md` describes the string layer.
- The drawings change: the preview, the thumbnails and the real-size drawing show the nails under the strings.
- Stored thumbnails are not regenerated. A result saved before this change keeps its thumbnail as it is. The file format does not change.
- To verify: the number of segments (steps - 1) and the ends of the tangents against the reference vectors, and the drawings with no nail against the current output.

## Related

- ADR 0039 (compute path model): the transmittance and the layer model that the drawings use.
- ADR 0040: the opacity of the strings is the opacity of the spool.
- Spec 006 research D4 (coverage of a segment) and D5 (tangents and length): the geometry of the strings.

## Open points

### Vector step with no admitted winding

When the core finds no admitted winding for a vector step, the segment falls back to the line between the two nail centres (`core/src/path/job.cpp`, around line 1560). That line starts at a nail centre, so decision 1 does not hold for that string. The fallback keeps one segment per pair of consecutive steps, which the count of `loomora_path_job_segments` needs. The owner has to choose how such a step is drawn, because the stage and the drawings show that string from the centre.

1. **(Recommended)** Keep the centre-to-centre fallback and name it in `contracts/c-api-path.md` as the one exception to the tangent rule. The core and the segment count stay as they are. Only the strings of such steps start at a nail centre.
2. Draw the tangent of the nearest winding, even when the core does not admit it. The stage then shows no centre line. The drawn string is one the core does not admit, so its length and its admissibility check would not match the picture.
3. Stop the vector run at such a step, with a new stop reason. Every drawn string is then a tangent. The run ends early, and the closed list of stop reasons needs a new value (ADR 0042, point 4).
