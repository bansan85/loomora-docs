# ADR 0028: The compute interface parameters without a member are stored in the project

- **Status**: accepted (owner decision, 2026-11-25; replaces point 6 of ADR 0026 and the rule of point 2 that `compute_path` holds no pruned id)
- **Date**: 2026-11-25
- **Spike / requirement**: spec `specs/004-winui3-functional-ui` (in the main repository), FR-022, FR-034; spec `specs/005-nail-generation` FR-017

> **Storage superseded by ADR 0029 (2026-11-25).** The entry is the official `compute.json`, not `x-loomora/jobs.json`; the member rules of this record remain in force.

> **Point 1 superseded by ADR 0036 (2026-11-28).** The `targets` member is removed from `compute_nails`: the nailing areas of a placement are fixed by its type. The other members of point 1 remain in force.

## Context

ADR 0025 (decision 7) left the UI parameters that have no member in the frozen schema of `x-loomora/jobs.json` out of the freeze, and ADR 0026 (point 6) said they "are still not stored and need their own amendment when a page needs them". The two Compute pages (`ui/modern/windows-winui3/Prototype/Pages/ComputeNailsPage.xaml` and `ComputePage.xaml`, with their `.cs`) now show those parameters, and FR-022 requires every parameter of Compute to be editable, validated and saved in the project, also while "Generate nails" and "Start computation" are disabled. Today the pages tell the person that these values are "not saved in this version" (`ComputeNailsPage.xaml` line 214, `ComputePage.xaml` line 455). This record gives them their members.

Everything not mentioned here stays as ADR 0025 and ADR 0026 decided it: the extension entry, the closed token lists, the pruning at validation, the practical maxima, the keys without leading zero. The members and ranges below are read from the controls (file and line), so that the backend refuses exactly what a control cannot hold.

## Decision

Decisions (owner, 2026-11-24 and 2026-11-25), in force from 2026-11-25. First decision (2026-11-24): "The parameters of the Compute pages that are shown in the interface but have no member in x-loomora/jobs.json are stored in the project. They are saved, validated and kept across a restart, as requirement FR-022 of spec 004 says. ADR 0026 point 6 is replaced by this decision. The nail count stays not stored: it is the chosen layout's count (ADR 0026 point 1)."

Second decision (2026-11-25), on the item references, the extra members and the targets: the Compute path selections `frame`, `layout`, `image`, `spools` and `result_name` are stored; they are validated and pruned at validation (`loomora_jobs_validate`, with a warning), exactly as `compute_nails` already is, which replaces the rule of ADR 0026 point 2 that `compute_path` holds no pruned id. `compare_strategies` is stored only if the Compute path page has a control for it, and `seed` only if the page has a visible control for it; both controls exist (point 2 below). The three check boxes of the Compute nails page (outer, exclusions, interior) are stored as three required booleans in the object `targets`; the count is derived and not stored; `targets.interior` may be `true` only when the placement is `density` or `mesh`.

Notation: `NAILS` = `ui/modern/windows-winui3/Prototype/Pages/ComputeNailsPage.xaml`, `PATH` = `ui/modern/windows-winui3/Prototype/Pages/ComputePage.xaml` (line numbers of the control). A member marked "required" is required whenever its parent object is present, like the other members of ADR 0025 and ADR 0026. All tokens are lower snake_case and closed (a value outside the list is refused with `LOOMORA_ERR_INVALID_ITEM`, naming the field, as in ADR 0025). Numbers are finite JSON numbers; an integer member refuses a fraction.

### 1. New members of `compute_nails`

| Member | Type, closed list or range | Required | Control (default) |
| --- | --- | --- | --- |
| `targets` | closed object with exactly `outer`, `exclusions`, `interior`, each a required boolean | yes | the "Target nailing area" check boxes |
| `targets.outer` | boolean | yes | `NAILS` 169, "Outer edge" (checked) |
| `targets.exclusions` | boolean | yes | `NAILS` 172, "Inner edges (exclusion zones)" (unchecked) |
| `targets.interior` | boolean; `true` is refused unless `placement` is `density` or `mesh` | yes | `NAILS` 177, "Interior" (unchecked; the control is enabled for `density` and `mesh` only) |
| `computed_name` | string, 1 to 256 bytes of UTF-8 (the name limit of spec 002) | yes | `NAILS` 202, "Computed nails" text box (default `Computed nails`) |

Notes:

- The names `outer`, `exclusions`, `interior` and `computed_name` are those of spec 005 (`specs/005-nail-generation/data-model.md`, section 1). The other spec 005 names (`edge.low`, `density.method` values, `mesh.structure`, `count`, `seed`) differ from ADR 0025; ADR 0025 and this record win, and spec 005 is aligned to them.
- The text box of `computed_name` has no length limit today: the page must refuse an empty text and a text over 256 bytes (it is "not saved", like the other refused values).
- The page keeps `targets.interior` `false` while the control is disabled (placement `outline` or `edge`), so that what is stored is what is used.
- Not checked when the file is saved, because they depend on the choice of the computation, not on the file: the rules of spec 005 (at least one nailing area for `outline`, `edge` and `density`; `mesh` needs `interior` and no contour) and the uniqueness of `computed_name` among the layouts of the frame. They are checked when "Generate nails" runs (spec 005, FR-002).
- The nail count (`NAILS` 188 and 193, 5 to 100000) is not stored: it is the chosen layout's count (ADR 0026 point 1). The members `edge`, `density`, `mesh` are unchanged.

### 2. New members of `compute_path`

`compute_path` keeps the members of ADR 0025 and ADR 0026, including `max_length_m` (`PATH` 473) and `error_threshold_pct` (`PATH` 479), which were already stored: they are not new. The new members are:

| Member | Type, closed list or range | Required | Control (default) |
| --- | --- | --- | --- |
| `hatching` | closed object `angle_deg`, `step_mm`, both required; present exactly when `fill_pattern` is `hatching` | by `fill_pattern` | see below |
| `hatching.angle_deg` | number, 0 to 180 | yes | `PATH` 332, "Hatching angle (degrees)" (45) |
| `hatching.step_mm` | number, 1 to 100 | yes | `PATH` 336, "Hatching step (mm)" (5) |
| `polygonal_patterns` | closed object `shape`, `cell_size_mm`, both required; present exactly when `fill_pattern` is `polygonal_patterns` | by `fill_pattern` | see below |
| `polygonal_patterns.shape` | token, closed list `squares`, `diamonds`, `honeycomb` | yes | `PATH` 341, "Polygon shape" (Squares) |
| `polygonal_patterns.cell_size_mm` | number, 1 to 100 | yes | `PATH` 348, "Cell size (mm)" (10) |
| `least_squares` | closed object `regularisation_lambda`, `non_negative`, both required; present exactly when `algorithm` is `least_squares` | by `algorithm` | see below |
| `least_squares.regularisation_lambda` | number, 0 to 1000 | yes | `PATH` 422, "Regularisation λ" (0.1) |
| `least_squares.non_negative` | boolean | yes | `PATH` 427, "Non-negative (NNLS)" (unchecked) |
| `metaheuristic` | closed object `variant`, `iterations`, both required; present exactly when `algorithm` is `metaheuristic` | by `algorithm` | see below |
| `metaheuristic.variant` | token, closed list `genetic_algorithm`, `simulated_annealing` | yes | `PATH` 432, "Variant" (Genetic algorithm) |
| `metaheuristic.iterations` | integer, 1 to 1000000 | yes | `PATH` 439, "Iterations" (10000) |
| `seed` | integer, 0 to 2147483647 | yes (kept: the control exists and is visible for a photograph) | `PATH` 443, "Seed" (42) |
| `compare_strategies` | boolean | yes (kept: the control exists) | `PATH` 546, "Compare sequential and interleaved" (unchecked) |
| `frame`, `layout`, `image` | each an item id, integer 0 to 4294967295; validated and pruned (point 3) | no (absent: nothing chosen, the page takes the first item) | `PATH` 105 "Support", 113 "Nail layout", 94 "Image" |
| `spools` | array of distinct spool ids (integers 0 to 4294967295; a repeat is refused); validated and pruned (point 3) | no (absent: the page chooses every spool; present and empty: none) | `PATH` 123 "Spools" list |
| `result_name` | string, 1 to 256 bytes of UTF-8 (an empty text is not stored: the member is then absent) | no (absent: empty) | `PATH` 88 "Name" text box |

Rules, in the way ADR 0026 point 4 and ADR 0025 decision 6 already state for `compute_nails`:

- The object named like the `fill_pattern` token (`hatching`, `polygonal_patterns`) is required for that pattern and refused for any other; `triangulation`, `eulerian_path` and `none` take none (their controls only show a hint). The object named like the `algorithm` token (`least_squares`, `metaheuristic`) is required for that algorithm and refused for any other; `greedy` takes none (`PATH` 418: "Greedy has no extra parameter"). A value out of its range, a missing member or an unknown member of these closed objects is refused with code `jobs.unknown` or `LOOMORA_ERR_INVALID_ITEM` and the field name (`compute_path.hatching.step_mm`, and so on).
- Check of the controls (`PATH`, branch `feat/winui3-functional-ui`): `compare_strategies` has the check box `CompareCheck` (`PATH` 546, automation id `compute.compare-check`), so it is kept. `seed` has the number box `SeedBox` (`PATH` 443, automation id `compute.seed-number`) in the "Algorithm parameters" expander, visible for a photograph and collapsed for a solid picture (`PATH` 416, `ComputePage.xaml.cs` line 376), so it is kept; the page writes the box value (default 42) also when the expander is hidden.
- `compare_strategies` is only enabled with at least two chosen spools (`ComputePage.xaml.cs` line 330); the page saves `false` otherwise. No cross-field rule is added to the file check.
- `seed` applies to every algorithm (the box sits under the three parameter groups). It is not the 16-hex-digit seed of spec 005 (`compute_nails`), which has no control on the page and is not added here.
- The page decides which of the two pattern or two algorithm objects it writes from the chosen radio button or list item, and removes the other, as `JobsEntry.SetComputeNailsAsync` does for `edge`, `density` and `mesh`. The values typed for a pattern or algorithm that is not chosen are not kept.

### 3. Pruning of the item ids of `compute_path`

Owner decision, 2026-11-25. ADR 0026 point 2 said `compute_path` holds no item id that is pruned; that rule is replaced. `compute_path` now holds `frame`, `layout`, `image` and `spools`. As in point 2 of ADR 0026, the validation checks the whole document first (a refusal wins), then prunes with a warning (code `jobs.pruned`, item kind and id): a `frame`, `layout` or `image` that names no item of the project is removed from `compute_path`, and a dangling entry of `spools` is removed from the array (the others keep their order). Nothing else of `compute_path` is touched. That the layout belongs to the frame is checked when a computation starts, not when the file is saved. `start_nail` is unchanged (ADR 0026 point 1). `compute_nails` and `compute_path` are therefore pruned alike.

### 4. Backward reading

A `compute_path` or `compute_nails` object saved before this record lacks the new required members. A reader supplies the defaults of the page column above for an absent member (the page already does this for the members of ADR 0026), and the page completes the object when it saves, so that the check, which requires the members, accepts what is stored. The pages' text "not saved in this version" is removed.

### 5. Scope

This record replaces point 6 of ADR 0026 and decision 7 of ADR 0025 for the Compute pages. The other parameters of the project (images and their adjustments, layouts, spools, network) keep their own members. Not stored, because they are not parameters of a computation: the nail count (`NAILS` 188, 193), the layer slider of the preview (`PATH` 176) and every text that only describes the state of the page.

## Rejected alternatives

- **Store the nail count**: it duplicates the chosen layout's count and can disagree with it (ADR 0026, rejected there too).
- **Keep the parameters of every pattern, algorithm and placement at once**: a value typed for an unused pattern would be stored and never used, against the rule that what is stored is what is used (ADR 0025 decision 6).
- **One free `params` object**: no closed list and no range, so the backend could refuse nothing.
- **Make the new members optional everywhere**: a file would then carry half a block; the members stay required inside their object, and the page and the reader supply the defaults (point 4).

## Consequences

- The `jobs` module (`core/src/jobs/jobs.cpp`, `core/tests/jobs/test_jobs.cpp`) is extended with the members, ranges and closed objects above, tests first. Its known-item sets (frames, layouts, images today) also gain the spool ids, for the pruning of `spools`.
- `Session/JobsEntry.cs`, the two Compute pages and the field matrix are aligned: `ComputeNailsParams` and `ComputePathParams` gain the members, the pages read them back, and the "not saved" texts go. Per-control validation in the pages uses the ranges above.
- Spec 005 (`data-model.md`, section 1) and spec 006 are aligned to these member names; the spec 005 seed stays a later decision.
- ADR 0026 keeps its text; a note at its point 6 points here, and its point 2 is replaced for `compute_path` by point 3 above.

## Amendment (2026-12-17): defaults of the Compute path page

When the Compute path page opens, it fills each field below that the project does not hold. A field the project holds keeps its value.

1. **Composition**: the only composition of the project, when the project has exactly one.
2. **Spool**: the first spool of the project.
3. **Maximum string length** (`max_length_m`): the length of that spool, in metres.
4. **Number of lines** (`line_count`): the length of that spool divided by the smaller of the width and the height of the extent of the nails of the layout, rounded to the nearest integer, with a minimum of 1. The field is empty when the layout has no nail, when its nails have no extent, or when there is no spool length.

Known limit: when the composition is chosen before the spool, the static defaults still apply, a line count of 3000 and a maximum string length of 300 (spec 006, `data-model.md`). The limit comes from `SetComputePathCompositionAsync`.
