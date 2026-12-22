# ADR 0035: Compositions in compute.json, the layout offset and the composition check

- **Status**: accepted by the owner (2026-11-27, given in advance; FR-034 satisfied before the format change is merged)
- **Date**: 2026-11-27
- **Spike / requirement**: spec 007 (`specs/007-job-composition/spec.md` in the main repository) / FR-026 to FR-035, with FR-003, FR-011, FR-019 and FR-023 for the offset and the containment check

> Amended (2026-12-18): the fit and centring members of a composition are removed. The composition keeps its image crop and its adjustments.

> **Points 1, 3 and 6 amended by ADR 0046 (2026-12-22).** A composition is a String: `strings` and `next_string_id` replace `compositions` and `next_composition_id`, and the top-level `compute_path` and the `composition` member are removed (point 1). The exception to pruning covers Strings, with the warning `jobs.string_incomplete` (point 3). The result snapshot is the member `string` (point 6). The text below is kept as it was.

## Context

Spec 007 adds a Composition tab (WinUI 3 only, FR-036). The Composition tab was merged into the Nails page by spec 011 (ADR 0044), and the composition rules of this ADR still hold. A composition is a named project item that combines a support, a nail layout placed on that support, and an image with its geometry and adjustments. The Nails page and Compute path take a composition as their input, and a result records the composition it was computed with (FR-030), so that editing a composition never silently changes an existing result.

Four forces shape the storage:

- A nail layout is reused: one layout can serve several compositions. Its nails therefore stay stored relative to the support centre, as the convention of §9.1 requires, and the nailing area offset is applied when the nails are used.
- The compositions are parameters of the compute pages that exist without any result, as the parameters of ADR 0028 do. They belong in the official entry `compute.json` (ADR 0029), not in a second entry.
- Two accepted rules do not fit a composition. ADR 0025 keeps the fit of the preview (rectangular or circular) out of the file, but FR-003 and FR-019 require a composition to reopen with the same values (no longer applies to the fit). ADR 0026 prunes the dangling ids at validation, but a composition whose support, layout or image is missing holds the person's work, and pruning would delete it without a question (FR-035).
- The C API keeps its ABI (ADR 0023): new functions go in a new header, and new parameters go through the existing JSON requests, not through a changed struct.

## Decision

1. **Storage.** The compositions are stored in `compute.json` as a top-level object `compositions`, keyed by decimal id (the style of `layouts` and `images`), with `next_composition_id`, a 64-bit counter that never decreases, as `next_id` in ADR 0030. `compute_nails` and `compute_path` get an optional `composition` member (an id); their `frame`, `layout` and `image` members are set from it. No version bump and no manifest change: the addition is additive, as ADR 0029 and ADR 0033 were.
2. **Fit and centring stored.** The fit (`rectangular` or `circular`) and the centring (`subject`, `frame` or `manual`) of a composition are stored, which no longer applies. This amends ADR 0025, owner decision 7 (the list of UI parameters that are not stored), which kept the fit in the preview only.
3. **Exception to the pruning of ADR 0026.** A composition whose support, layout or image does not exist is kept, not pruned. Validation gives a warning with the code `jobs.composition_incomplete`, naming the missing item. The incomplete state and its reason are derived when the file is validated; they are never stored. An incomplete composition cannot be computed.
4. **Layout offset.** The nails of a layout keep their current coordinates, relative to the support centre. A composition has no offset of its own: the nailing area offset (x and y, in millimetres, ADR 0038) is applied rigidly when the nails are shown, when a path is computed and when containment is checked. The Nails page samples the image and the outline shifted by minus the nailing area offset, so that the generated nails match the image at their final position. Moving a layout does not regenerate its nails: the person regenerates them to follow the image.
5. **Fractions.** The image position (pan) and the crop are stored as fractions of the image, not as stage pixels. The conversion from stage pixels is presentation only. The layout offset is in millimetres (point 4).
6. **Result snapshot.** The result records a snapshot `composition` in `result.json`, an additive member holding the id, the geometry and the adjustments as they were when the result was computed (FR-030). A later edit of the composition never changes it.
7. **C API and parameters.** A new function `loomora_composition_fit_check`, in the new header `core/include/loomora_composition.h`, decides whether every nail of a layout, shifted by an offset, lies inside its support outline. The placement parameters in `params_json` get an optional `composition_offset_mm` (`[x, y]`, default `[0, 0]`), which the core does not use any more: only the nailing area offset is applied. The path requests (`loomora_path_job_create` and `loomora_path_validate`) get an optional `composition` member. `LOOMORA_ABI_VERSION` stays 1 (ADR 0023): no existing struct or function changes.

## Rejected alternatives

- **D1, storing the nails at their final position**: one layout could not serve two offsets. **D1, a new origin for each layout**: it changes the convention of the whole file.
- **D2, a second official entry `compositions.json`**: a second entry for the same parameters, plus a manifest change. **D2, one archive folder per composition**: no size or sharing reason.
- **D4, pruning with a warning**: the person's work is deleted without a question.
- **D5, a second builder for the Nails page**: two targets could differ. **D5, the adjustments only in the UI**: the path job would not see them.
- **D6, a point-in-polygon test in C#**: a second rule outside the backend. **D6, checking only on release**: the refusal would come too late during a move.
- **D7, a new field in `loomora_placement_input`**: an ABI risk. **D7, the UI translating the outline**: a rule in the UI.

## Consequences

- The official schema `docs/implementation/specs/002-loomora-file-format/contracts/schemas/compute.schema.json` must be updated with these members before the format change is merged (FR-034). `next_composition_id` is required when `compositions` is present.
- The amendment notes are added to ADR 0025 (decision 7, rule 7 in spec 007) and to ADR 0026 (point 2, pruning) when the owner accepts this record. Until then both records keep their text.
- The containment check is never stored. It runs when a composition is saved on the Nails page, when a run starts and when a path is checked (data-model, validation rule 6).
- The new function is exported like the other `loomora_*` functions: the export lists (`loomora.exp`, `loomora.map`, the JNI and Emscripten lists) are extended, as ADR 0023 requires.
- This record declares no fallback.
- To verify, with the tests named in `specs/007-job-composition/contracts/c-api.md`: `core/tests/composition/` (the new function), the placement regression (the same parameters without an offset give the same nails), the path tests (the `composition` request and the disagreeing ids), `core/tests/jobs/`, the format compatibility test (a file with compositions opens in the previous reader and keeps them), and `run_vectors` (a file without compositions is byte-identical after a round trip).
