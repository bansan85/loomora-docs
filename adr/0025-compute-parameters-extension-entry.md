# ADR 0025: The compute parameters are stored in an extension entry x-loomora/jobs.json

- **Status**: accepted (owner decision, 2026-11-22)
- **Date**: 2026-11-22
- **Spike / requirement**: spec `specs/004-winui3-functional-ui` (in the main repository), FR-022, FR-034, FR-007

## Context

Spec 004 makes the WinUI 3 interface functional. Its Compute nails and Compute path pages, and the per-image adjustments, must keep their parameters even when no result exists (FR-022, FR-034). The format keeps `settings.json` only per result, and only in the full profile, so it cannot hold those parameters.

## Decision

- The parameters live in one extension entry of the project, `x-loomora/jobs.json`. It is written through a new C API function, `loomora_editor_set_extension`, and read through the existing `loomora_project_read_entry`.
- The format version does not change. Spec 002 already reserves `x-<namespace>/` entries: they are kept and copied on rewrite, and ignored by readers that do not know them.
- The entry is dropped from `light` exports. It is kept in a full export only, as extension entries are.
- Changing the entry removes no result.
- A backend module `jobs` validates and normalises the entry. On save, unknown ids are pruned, with a warning.
- **Rationale**: no change to the byte-level contract or to the independent checker; every reader that ignores `x-` entries keeps working; a round trip by another tool keeps the entry.

## Rejected alternatives

- **(B) Format 1.1 with a first-class `jobs.json`**: a cleaner long-term shape, but a contract change: new schema, new checker rules, owner approval and an ADR on spec 002.
- **(C) Parameters in application data keyed by project id**: lost when the project file is moved, and it violates FR-007 ("everything the person created is in the file").

## Consequences

- The `x-loomora/jobs.json` entry is a new persisted shape. Spec 004 writes its tests before its code, as constitution principle IV requires: the validation and normalisation of the entry in the `jobs` module (for example `core/tests/jobs/test_jobs.cpp`) and the field matrix tests.
- ADR 0024 (no automated tests) applies to spec 003 only. It does not cover spec 004.
- A `light` export does not carry the compute parameters; a full export does.
