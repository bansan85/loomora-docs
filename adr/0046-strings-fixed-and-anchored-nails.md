# ADR 0046: Strings with their own compute parameters, fixed and anchored nails

- **Status**: proposed (pending owner validation)
- **Date**: 2026-12-22
- **Amends**: ADR 0029 (the single `compute_path`), ADR 0035 points 1, 3 and 6, ADR 0044 points 1, 3 and 5
- **Spike / requirement**: spec `specs/014-string-tab` (in the main repository), FR-016, FR-020, FR-024, FR-031, FR-033, FR-038, FR-043 and FR-044

## Context

A composition (ADR 0035) joins a support, a nail layout, an image and its geometry. The compute parameters of a path, the spools, the number of lines, the maximum length and the mode, sit in one project-wide `compute_path`. Every composition of the project shares them, so a second path cannot use other parameters.

Image-dependent nails are not stored (ADR 0044 point 3). A result therefore cannot reopen with the nails it was cut from. The default lines and length of a path, and the reset of a fill after an image type change, are computed in the UI.

On 2026-12-22 the owner decided the parameters of each String and the absence of compatibility code for the old members. The spec keeps the nails of an anchored run in the result (FR-033).

## Decision

1. **Strings.** A composition becomes a String, `strings.<id>` in `compute.json`, keyed by decimal id, with `next_string_id`. A String holds its name, its support (`frame`), its fixed nail set (`layout`, only when the support has layouts), its image, its placement (zoom, pan and crop), its spools and its own `compute` parameters.
2. **No project-wide compute path.** The top-level `compute_path`, `compositions`, `next_composition_id` and the `composition` member of a compute object are removed. No file is converted and no code reads these members.
3. **Image geometry and anchored rules.** Rotation and flips move to `images.<id>.geometry`. The anchored rules of an image move to `images.<id>.anchored`, with `max_nails` (5 to 100,000) in place of `count`. The image keeps its adjustments.
4. **Exclusive nail sources.** A String takes its nails from one source. A support with layouts gives fixed nails, and an image with anchored rules gives anchored nails. A String that has both is refused (`string.nail_source_conflict`). A layout cannot be added to a support that a String uses with an anchored image (`jobs.fixed_nails_blocked`). The core answers the query `loomora_jobs_nail_sources`, so the UI disables the impossible choices with their reasons.
5. **Anchored placement in the path job.** The path job places the nails of an anchored String in its prepare phase. The nails lie inside the support outline and outside its exclusion zones, and their number is at most `max_nails`. The job reports the count placed (`loomora_path_job_nail_count`). Fewer than 2 nails is refused on the field `string`.
6. **Rules in the core.** The default lines and length of a String (`loomora_jobs_string_defaults`) and the reset of an anchored fill that a new image type forbids (`loomora_jobs_set_image_type`, warning `jobs.fill_reset`) move from the UI to the core. The UI keeps its copy of the Edge values for the fill a person picks, and a self-test checks that the two copies agree.
7. **Results.** A result stores its String in `string`, a snapshot taken at compute time that is never changed later. An anchored run stores its nails in `results/<id>/nails.json`, referenced by `nails`. `layout` becomes optional, and a result has exactly one of `layout` and `nails`.
8. **Deletion.** Deleting a support, a layout or an image lists the Strings that use it and removes them with their results, after one confirmation. Deleting a String keeps its results. The refusal `jobs.nailing_area_in_use` is removed.
9. **Format version.** The format stays 1.0 (FR-038). The format has not shipped, so no migration is written.

## Rejected alternatives

- **Path computation in the UI, with the placed nails sent in the request** (research R1). Two calls and two progress sources would be needed, 100,000 nails would travel back and forth, and each UI would repeat the logic.
- **Keeping `compute_path` as the last values used, or reading the old members with a warning** (research R5). The owner decided against any compatibility code.
- **Nails of an anchored run stored inline in `result.json`** (research R8). One JSON line would hold up to 100,000 nails. The reader and the writer of a layout `nails.json` already exist.
- **Nails of an anchored run stored as a binary entry** (research R8). It would add a format for a list that the text form already covers.
- **Resetting the fill inside `loomora_jobs_validate`** (research R18). Validation would repair an invalid file without a word, which FR-037 forbids.

## Consequences

- `compute.json`, `result.json` and the path request change shape. The JSON contracts that break are listed in spec 014 (`contracts/c-api.md` section 6). The C API adds functions and members only, and `LOOMORA_ABI_VERSION` stays 1.
- The spec 002 contracts, `compute.schema.json`, `result.schema.json` and `tools/check_loomora.py` change with this record.
- The prepare phase of an anchored path job grows by the placement. SC-009 (the first string within 2 seconds on the reference bench) is measured by a host benchmark, and its verdict needs a run on the bench machine, which the owner orders. The host indication is in `validation/results/014-string-tab/bench-string-anchored.md`.
- The path job places the nails of an anchored fill on each run, as ADR 0044 already states for image-dependent fills. The placement now runs in the core, not in the UI.
