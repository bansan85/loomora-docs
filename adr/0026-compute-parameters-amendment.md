# ADR 0026: Amendment of ADR 0025, the compute parameters of x-loomora/jobs.json

- **Status**: accepted (amends ADR 0025; owner decision, 2026-11-24)
- **Date**: 2026-11-24
- **Spike / requirement**: spec `specs/004-winui3-functional-ui` (in the main repository), tasks T083, T086, T087; FR-022, FR-034

> **Storage superseded by ADR 0029 (2026-11-25).** The entry is the official `compute.json`, not `x-loomora/jobs.json`; the member rules of this record remain in force.

## Context

ADR 0025 froze the schema of `x-loomora/jobs.json` and left a known gap in its decision 7: the Compute path parameters that have no member in the frozen schema must be added by an amendment before tasks T086 and T087 (the Compute nails and Compute path pages) are implemented. Spec 006 (path computation) needs four of them, and reading the `jobs` module (`core/src/jobs/jobs.cpp`) against the text of ADR 0025 showed a few places where the text and the code differ. This record adds the missing members, fixes the text where it was wrong, and states what the validation really does. Everything not mentioned here stays as ADR 0025 decided it (storage in an extension entry, no format change, closed token lists, decisions 1 to 6).

## Decision

### 1. Members of `compute_path`

`compute_path` keeps `fill_pattern`, `line_count`, `transparency`, `string_diameter_mm`, `contrast`, `resolution`, `engine` and `strategy`, with the values and ranges of ADR 0025 (the range of `line_count` is replaced by point 3). Its `mode` is `photo` or `vector`, the drawing mode of spec 006 (owner decision, 2026-11-24, see the decision below; ADR 0025 used `mode` for the algorithm). It adds the members of the table below, all required like the others (`algorithm` is the algorithm list that ADR 0025 gave to `mode`):

| Member | Type and content |
| --- | --- |
| `algorithm` | token, closed list `greedy`, `least_squares`, `metaheuristic` (only `greedy` is computed by spec 006) |
| `max_length_m` | number, greater than 0, at most 100000 |
| `error_threshold_pct` | number, 0 to 100 |
| `start_nail` | a nail id (integer, 0 to 4294967295) or `null` (`null` is the first nail of the layout chosen on the page) |

`start_nail` is never pruned on save: it names a nail of the layout chosen on the page, not an item of the project, so it is checked against that layout when a computation starts (spec 006, field `start_nail`), not when the file is saved.

`compute_path.nail_count` is no longer stored: the number of nails is the chosen layout's, read from the project and shown on the page. A reader ignores a `nail_count` member in an old file (it is an unknown member: it is kept and copied on rewrite, never read). The row `compute_path.nail_count` of the range table of ADR 0025 and the word `nail_count` in its list of required members no longer apply.

Decision (owner, 2026-11-24): option A. `compute_path.mode` is `photo` or `vector` (the drawing mode of spec 006); `compute_path.algorithm` is `greedy`, `least_squares` or `metaheuristic`. The code and the tests follow this decision.

> **Amended by ADR 0037 (2026-12-01).** `compute_path.mode` is no longer chosen on the Compute path page: it is `vector` when the picture of the composition is solid shapes and the vector mode is delivered, `photo` otherwise. The decision above is kept as it was recorded on 2026-11-24.

### 2. Pruning of dangling ids happens at validation, not at save

> **Amended by ADR 0035 (2026-11-27).** Compositions are an exception to this pruning. A composition whose support, layout or image does not exist is kept, with the warning `jobs.composition_incomplete` naming the missing item; its incomplete state is derived, never stored (ADR 0035, decision 3). A `compute_nails` or `compute_path` that names an incomplete composition is kept as it is: its ids are not pruned and the object is not dropped. A `composition` member that names no composition of the project is removed, with a warning `jobs.pruned`, and the object stays. The text below is kept as it was.

ADR 0025 says a dangling id is pruned "on save". What the code does is: `loomora_jobs_validate` (`jobs::validate`) checks the whole document first (a refusal wins over a pruning), then prunes, and returns the normalised JSON; `loomora_editor_set_extension` only checks the entry name and stores the bytes it is given, it prunes nothing. The pruning is therefore done when the caller validates, before it stores the result. Each pruning is a warning (code `jobs.pruned`, with the item kind and id), never an error:

- an entry of `layouts` or `images` whose key names no layout or image of the project is removed, the others are kept in their order;
- the whole `compute_nails` object is dropped when any one of `frame`, `layout` or `image` names no item of the project (the three ids are required, so the object cannot be used without one of them); one warning is given for each dangling id.

`compute_path` holds no item id that is pruned (`start_nail` is point 1).

### 3. Ranges: the practical maxima replace the older table values

The maxima of ADR 0025 decision 8 and its "Practical maxima" rule are the ones that apply; the larger values of its range table are replaced by them:

| Field | Range (replaces the table of ADR 0025) |
| --- | --- |
| `adjustments.gamma` | number, 0.1 to 3 (the table said 0.1 to 10) |
| `adjustments.blur` | number, 0 to 100 (the table said 0 to 100; this amendment had set 0 to 10, raised again on 2026-12-18) |
| `compute_path.line_count` | integer, 1 to 100000 (the table said 1 to 10000000) |

The blur maximum of 100 was set on 2026-12-18 by the owner, for the Nails picture page (spec 012, FR-015). The cost of a large blur is the business of the blur algorithm in the core, not of this bound.

The other ranges of ADR 0025 are unchanged.

### 4. Closed objects and the required placement

The objects `compute_nails.edge`, `.density` and `.mesh` are closed: every member listed in ADR 0025 is required and any other member is refused (code `jobs.unknown`, field name `compute_nails.edge.<member>`, and so on). `compute_nails.placement` is required, in the closed list `outline`, `edge`, `density`, `mesh`. As decision 6 of ADR 0025 says, the object named like the placement is required, and an object present for another placement is refused.

### 5. Keys of `layouts` and `images`: no leading zero

ADR 0025 gave the pattern `^[0-9]+$` for the keys of `layouts` and `images`. The key is a canonical decimal id: `^(0|[1-9][0-9]*)$`, at most 4294967295 (at most 10 characters). A key such as `007` is refused with code `jobs.key`, so that one item cannot be written under two keys.

### 6. Scope

This amendment closes the known gap of decision 7 for the parameters of the compute pages that depend on the list above. It unblocks T086 and T087 (the Compute nails and Compute path pages) and T083 (the removal of `SampleData`, which the pages replace). The other UI parameters that decision 7 lists (target nailing areas, hatching angle and step, polygon shape, algorithm parameters) are still not stored and need their own amendment when a page needs them.

> **Replaced by ADR 0028 (2026-11-24).** The owner decided that the parameters of the Compute pages that have no member are stored in the project; ADR 0028 gives them their members. The sentence above no longer applies. The nail count stays not stored (point 1).

## Rejected alternatives

- **Keep `nail_count` stored**: it duplicates the layout's count and can disagree with it.
- **Prune `start_nail` on save**: the layout it belongs to is chosen on the page, not stored in the entry, so the save cannot tell that it is dangling.
- **Validate inside `loomora_editor_set_extension`**: the entry would then be repaired silently at the moment it is stored, and the caller would not see the warnings. The caller validates first and stores the returned bytes.

## Consequences

- The `jobs` module (`core/src/jobs/jobs.cpp`, task T016) and its tests (`core/tests/jobs/test_jobs.cpp`, T013) are aligned with points 1 and 3: the four new members, no `nail_count`, the ranges above. Points 2, 4 and 5 describe the code as it is.
- The field matrix and the sample project of spec 004 use the new member names.
- ADR 0025 keeps its text; a note at its top points here.
- The decision on `compute_path.mode` and `compute_path.algorithm` (point 1) is implemented by the `jobs` module (`core/src/jobs/jobs.cpp`, T016) and by the Compute pages (T086, T087).
