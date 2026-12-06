# ADR 0042: Vector mode, Motif placement, stop reason 6 and the format members of spec 010

- **Status**: proposed (pending owner validation)
- **Date**: 2026-12-07
- **Amends**: ADR 0037 point 3, spec 006 FR-018 and point 2 of ADR 0028 (triangulation takes an object, see Amendments)
- **Spike / requirement**: spec `specs/010-vector-path-cpu` (in the main repository), FR-002, FR-003, FR-009, FR-010, FR-012, FR-016, FR-019 to FR-021, and the owner decisions of 2026-12-06

## Context

Spec 006 FR-018 and ADR 0037 point 3 say that the vector picture type is not delivered and that the engine refuses `vector`. Spec 010 delivers it. A vector run draws a solid-shape picture as one continuous sequence of steps with one fill pattern: hatching, triangulation, polygonal patterns or the Eulerian path. The run reuses the stop conditions, the result and the storage of the photographic run of spec 006.

The nails of a pattern come from a **Motif placement** in Compute nails. The placement stores the pattern and its parameters in the layout, which makes it a motif layout. A layout placed along the contour of the shape is a contour layout. A run on a contour layout adds the nails that its pattern needs (FR-019).

The format needs three additions: the motif of a layout, the counts of a vector result and stop reason 6. On 2026-12-06 the owner decided that these are additive members, that the format version stays 1.0 and that files written before this change may stop opening. The residual error of a vector run is the transmittance error of ADR 0039 point 4, which is still proposed.

## Decision

1. **Placement method `motif`.** Compute nails adds the method `motif`. It places the nails of one fill pattern with its parameters: the hatching ends, a uniform Delaunay placement for triangulation, and square, diamond and honeycomb lattices for the polygonal patterns (research R-03 to R-07). A refused motif is not stored.

2. **Layout member `motif`.** The layout record gets the optional member `motif`. It is a closed object that holds the pattern and every parameter of that pattern, written out. It holds no coordinates: the nails stay in `nails.json`. A layout without `motif` is a contour layout or a layout placed by an existing method.

3. **Result members.** A vector result gets the optional members `added_nails`, `added_strings`, `duplicated_strings` and `left_out_strings`. `added_nails` lists the nails that a run added to a contour layout, with integer µm coordinates (ADR 0034). The three counts are integers, and each is 0 when nothing is counted. A photographic result has none of these members.

4. **Stop reason 6 `pattern_complete`.** The closed list of stop reasons gets the value 6. A vector run ends with it when no pattern string and no joining string is left. A vector run returns 1, 2, 3, 5 or 6 and never 4 `no_improvement` (research C-7). The check order after each string is set by research R-12.

5. **Format version.** The format stays at 1.0. The new members are optional, so a file without them stays valid. The owner rejected a bump to 1.1 (research C-4, O-2).

6. **Joining strings and added nails.** A joining string is a new string that connects two parts or components which no pattern string links. It must be admissible under spec 006 FR-002 and lie inside the shape or on its outline. Its count goes to `added_strings`, and `duplicated_strings` does not include it (O-6, option A). On a contour layout, every pattern except the Eulerian path adds the nails it needs. The run keeps the layout's nails and returns the added ones in `added_nails`. No run writes the layout (FR-019 b, O-5, option A).

## Amendments

- **ADR 0037 point 3.** The engine computes vector runs on the CPU for the engine choices `auto` and `cpu`. The choice `gpu` is refused with the reason "vector runs on the CPU only" (FR-014). The Compute path page keeps `VectorDelivered` false, so a solid-shapes composition is still computed as a photograph on that page.
- **Spec 006 FR-018.** The vector picture type is delivered by spec 010. The Compute path page keeps it switched off until a later change sets `VectorDelivered`.
- **ADR 0028 point 2.** Triangulation takes the object `triangulation` with the member `spacing_mm` (default 10). Spec 010 gives triangulation this parameter (spec 010, Fill Pattern Parameters). The rule that triangulation takes no object no longer holds.

## Consequences

- Files written before this change may stop opening. Older builds reject a layout with `motif`, because the object is closed (ADR 0028). This is accepted during development (owner decision, 2026-12-06).
- `layout.schema.json` gains the definition `motif`. `result.schema.json` gains the four members and `stop_reason`. `compute.schema.json` gains `compute_path.pairing` and the object `triangulation`. All changes are additive, and they are made in the docs submodule.
- `pairing` is optional with the default `greedy_local`. A value for any other fill pattern is refused with `foreign_member`. The object `triangulation` and its `spacing_mm` are optional, with the default 10 (data-model section 2, research C-9). A file that the unchanged Compute path page writes stays valid.
- The vector request uses the members that `compute_path` already has (`mode`, `engine`, `fill_pattern`, `hatching`, `polygonal_patterns`, `line_count`, `max_length_m`, `error_threshold_pct`, `resolution`, `start_nail`, `spools`), plus `pairing` and `triangulation`. The member `transparency` of vector-run.md section 1 is not added, as ADR 0040 decided.
- `line_count` of a vector result is the member `steps` of `result.json`.

## Alternatives

- **O-5, option B**: contour layouts for the Eulerian path only, and motif layouts for the other patterns. Rejected: it differs from the pattern rows of spec 010 for triangulation and squares.
- **O-5, option C**: the run adds no nail and refuses a layout with too few nails (`no_string_fits`). Rejected: it drops the owner's rule that a run adds the nails its pattern needs.
- **O-6, option B**: only pattern strings, each drawn again as FR-009 is written. Rejected: hatching cannot zigzag, and holes or several parts are refused.
- **O-6, option C**: joining strings counted in `duplicated_strings`. Rejected: two meanings of "drawn a second time" would mix, and the counts could not be read apart.
- **Sidecar motif file** (research R-15): rejected, because the layout owns its nails and its pattern, and a second file would split one fact in two.

## LEMON licence and commit

- **Commit**: LEMON `master` at `38f64dd324c7a6c4d08fca0f75e54700e5e56329` (29 July 2020). It is the Git conversion of Mercurial revision a278d16bd2d0 (owner decision O-7, research D4).
- **Licence**: the file `LICENSE` at that commit is the Boost Software License, Version 1.0. Its copyright line names the Egervary Combinatorial Optimization Research Group (EGRES), for code that has no notice of its own (2003 to 2012). The headers of the library refer to this file.
- **Terms**: the licence allows use, modification and distribution, including in object code. The copyright notices and the licence text stay in every copy of the source. The software has no warranty and no copyleft condition.
- **Other texts in the tree**: `lemon/random.h` carries a BSD-style text for the Mersenne Twister generator of Matsumoto and Nishimura (1997 to 2002). It is not in the include closure of `lemon/matching.h` on this commit, so a build of the matching code does not compile it.
- **Compatibility**: the terms are compatible with the project. The project has no licence yet (main repository `README.md`, section "License and status"). ADR 0031 already accepts the Boost Software License 1.0 for the Clipper2 port. The notice stays with the vendored source, in the submodule `LICENSE`.

## Open points

1. **Step kind.** `sequence.bin` (spec 002, `project-format.md` section 5.1) has no field for the kind of a step: `pattern`, `duplicated` or `joining` (data-model E-6, research R-17). This record does not change `sequence.bin`. The counts are stored in `result.json`, but the kind of each step is not. The owner decides how the kind is stored.
2. **Stop reason names.** A photographic result keeps its reason as a name in `settings.json` (spec 006, research D14). A vector result stores the integer of E-10 in `result.json`. The two conventions must be aligned or kept apart.
3. **Motif choice of Compute nails.** `compute.json` has no member for the Motif choice before "Generate nails" (the pattern and its parameters). `compute_nails.placement` lists the four existing placements only. Spec 004 FR-022 requires the parameters of Compute to be saved (ADR 0028).
4. **Result members not added.** The contract lists `string_length_m` and `residual_error_pct` as result members. This record adds neither. Both stay in `settings.json` (full profile only), as the photographic result keeps its length and its error there.
5. **Unit of coordinates.** `added_nails` holds integer µm (data-model E-8). `layout.schema.json` types the coordinates of `nails.json` as plain numbers and does not state their unit (research C-10). The unit must be checked against ADR 0034.

## Not verified by this record

No validator, build or test was run for the schema changes. The schemas were written from data-model.md and contracts/*.md.

## Sources

- `specs/010-vector-path-cpu/` in the main repository: spec.md, plan.md (ADR 0042 Outline), research.md (R-03 to R-17, C-4, C-7, C-9, C-10, O-2, O-5, O-6, O-7), data-model.md (sections 1 to 3), contracts/motif-layout.md and contracts/vector-run.md.
- `specs/006-path-computation/` in the main repository: spec.md FR-018, research.md D14.
- ADR 0028, 0031, 0034, 0037, 0039 and 0040.
- `specs/002-loomora-file-format/contracts/project-format.md` sections 4.5 and 5.1, and the schemas of `contracts/schemas/`.
- `LICENSE`, `lemon/random.h` and `lemon/matching.h` of LEMON at commit `38f64dd324c7a6c4d08fca0f75e54700e5e56329`, read on 2026-12-07.
