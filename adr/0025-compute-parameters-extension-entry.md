# ADR 0025: The compute parameters are stored in an extension entry x-loomora/jobs.json

- **Status**: accepted (owner decision, 2026-11-22; schema frozen the same day)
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

## The jobs.json schema (frozen)

The provisional schema of the field-matrix generator (`JOBS_SCHEMA` in `tools/gen_field_matrix.py`) is frozen as written, because spec 002 has no jobs schema. UTF-8 JSON object; every member except `version` is optional (absent: defaults).

| Member | Type and content |
| --- | --- |
| `version` | required, the integer `1` |
| `network` | object, `mode` required, one of `local` |
| `layouts` | object keyed by layout id; each value requires `min_distance_mm` and `nail_diameter_mm` |
| `images` | object keyed by image id; each value requires `adjustments` (object, see below) |
| `compute_nails` | object; `frame`, `layout`, `image`, `placement` required; `edge`, `density`, `mesh` optional free objects |
| `compute_path` | object; all of `mode`, `fill_pattern`, `nail_count`, `line_count`, `transparency`, `string_diameter_mm`, `contrast`, `resolution`, `engine`, `strategy` required |

Keys of `layouts` and `images` are decimal digits only (`^[0-9]+$`). A token is a string matching `^[a-z0-9_-]+$`.

| Field | Allowed values |
| --- | --- |
| `layouts.*.min_distance_mm` | number, 0 to 1000 mm |
| `layouts.*.nail_diameter_mm` | number, greater than 0, at most 100 mm |
| `adjustments.brightness`, `.contrast` | number, -100 to 100 |
| `adjustments.gamma` | number, 0.1 to 10 |
| `adjustments.blur` | number, 0 to 100 |
| `adjustments.threshold` | integer, 0 to 255 |
| `adjustments.grayscale`, `.invert` | boolean |
| `adjustments.invert_mode` | `auto` or `manual` |
| `adjustments.type`, `.mode` | token |
| `compute_nails.frame`, `.layout`, `.image` | integer id, 0 to 4294967295 |
| `compute_nails.placement` | token |
| `compute_path.mode`, `.fill_pattern`, `.resolution` | token |
| `compute_path.nail_count` | integer, 3 to 100000 |
| `compute_path.line_count` | integer, 1 to 10000000 |
| `compute_path.transparency` | number, greater than 0, at most 1 |
| `compute_path.string_diameter_mm` | number, greater than 0, at most 100 mm |
| `compute_path.contrast` | number, -100 to 100 |
| `compute_path.engine` | `auto`, `cpu` or `gpu` |
| `compute_path.strategy` | `sequential` or `interleaved` |

Rules:

- Ids (the keys of `layouts` and `images`, and `compute_nails.frame`, `.layout`, `.image`) must name an existing item; a dangling id is pruned on save, with a warning, never an error.
- Unknown members are kept and copied on rewrite.
- `loomora_editor_set_extension` refuses a name that does not start with `x-`.
- A numeric value out of its range is refused with `LOOMORA_ERR_INVALID_ITEM`, and the error names the field.
- Setting the entry removes no result.
- Practical maxima: the numbers below have no maximum in a spec; they are the generator's maxima, frozen as written: `min_distance_mm` 1000, `nail_diameter_mm` 100, `string_diameter_mm` 100, `blur` 100, `gamma` 10, `nail_count` 100000, `line_count` 10000000.

## Rejected alternatives

- **(B) Format 1.1 with a first-class `jobs.json`**: a cleaner long-term shape, but a contract change: new schema, new checker rules, owner approval and an ADR on spec 002.
- **(C) Parameters in application data keyed by project id**: lost when the project file is moved, and it violates FR-007 ("everything the person created is in the file").

## Consequences

- The `x-loomora/jobs.json` entry is a new persisted shape. Spec 004 writes its tests before its code, as constitution principle IV requires: the validation and normalisation of the entry in the `jobs` module (for example `core/tests/jobs/test_jobs.cpp`) and the field matrix tests.
- ADR 0024 (no automated tests) applies to spec 003 only. It does not cover spec 004.
- A `light` export does not carry the compute parameters; a full export does.
