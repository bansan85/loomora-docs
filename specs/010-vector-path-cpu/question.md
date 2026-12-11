# Questions on spec 010 (vector path, CPU)

Each line is a checkbox. The orchestrator did not wait for an answer: it took the recommendation (or the decision shown) and went on. When you answer, tick the line and write your choice under it.

## Before execution

- [ ] Q1. Merge authority. The command asks to merge the branch into master at the end of each iteration, and to delete the branch and the worktree, without waiting for validation. Project CLAUDE.md and the memory rule say a branch is merged only after the owner's explicit approval. Recommendation: follow the command, because your explicit order overrides the default rule. Decision taken: merge with `--no-ff` at the end of each iteration, after its tasks are ticked, then delete the branch, the worktree and their submodules. Your choice: ____

- [ ] Q2. Manual validation (tasks T069 to T082). These need a person to run the Windows WinUI 3 build and press the controls. No agent can do that here. Recommendation: tick each task with the result "not run" in the final report (T097), and let you run them later. Decision taken: "not run". Your choice: ____

- [ ] Q3. Per-target LEMON builds (T005a). The spec lists Windows 2000 (MinGW), Linux, Android NDK, WebAssembly (Emscripten), iOS and macOS. This machine has WSL and MinGW-w64 only. Recommendation: build the targets that exist here and list the others as not verified. Decision taken: same. Your choice: ____

- [ ] Q4. Uncommitted changes in the main checkout of `docs/implementation`: `validation/deliverables/windows-11-x64-modern.json` and `windows-arm64-modern.json` are modified and not committed. Recommendation: do not touch them, they are not part of spec 010. Decision taken: left as they are. Your choice: ____

## During execution

- [ ] Q5. UI scenario fixture (T026 and T050). `tests/ui/scenarios/compute-nails-motif.json` refers to a fixture `nails/motif-square.loomora` (50 mm solid black square) that no generator writes, so `gen_ui_scenarios.py --check` rejects the name. Seven automation ids are proposed but not in `tests/ui/automation-ids.md`. A saved motif needs a new check in `UiTestFiles.cs`. All three are outside the file list of T026 and T050. Recommendation: add them in iteration 5 together with the Compute nails page (T045), which owns the ids and the UI. Decision taken: deferred to iteration 5, and recorded as an open item for T097. Your choice: ____

- [ ] Q6. Sequence document format for the vector checker (T025, chosen by the sub-agent): JSON with integer micrometres, `min_distance_um`, `string_diameter_um`, `nail_radius_um`, `shape {outline, holes}`, nails as `[x, y]` lists (index = position), steps as `{from, to}`. The stored `sequence.bin` is not read by the checker. Recommendation: accept, and T043 implements exactly this format. Decision taken: accepted. Your choice: ____

- [ ] Q7. The selftest of T025 has no case for the "other nail" and "inner contour" sub-rules of spec 006 FR-002. Recommendation: add one case each in T043, because T043 owns the checker file. Decision taken: same, in iteration 2. Your choice: ____

- [ ] Q8. Rule labels: the admissibility rule is spec 006 FR-002, and containment and continuity are spec 010 FR-003 and FR-009. The checker's output uses these labels. Recommendation: keep them. Decision taken: kept. Your choice: ____

- Note: the T026 sub-agent parsed its JSON file with `python -I` (json.load) as a syntax check. That is not a test run, and it is recorded here for transparency.

- [ ] Q9. LEMON target choices (T005, chosen by the sub-agent): `loomora_lemon` is STATIC, not INTERFACE, because `core.h` defines `INVALID` in `lemon/base.cc`; `loomora_shared` links it too; LEMON's own `CMakeLists.txt` is not used (it declares CMake 2.8 and calls `hg`), so `LEMON_VERSION` is the pinned Mercurial revision a278d16bd2d0. Recommendation: accept. Decision taken: accepted. Your choice: ____

- [ ] Q11. FR-002 and FR-005 may conflict (T022 pattern tests, T035 outline strings). The admissibility table widens a chord by e/2 + 1 µm and requires it to lie inside the outline. A chord along an outline side leaves the shape by about 0.1 mm, so the table could refuse outline sides that FR-005 requires as edges. Recommendation: follow FR-005, so outline sides are not filtered by the table (the tests already do this). Decision taken: follow FR-005 in T033 to T035; the owner should settle the rule before iteration 2 is merged. Your choice: ____

- [ ] Q12. Pattern test interface (T022, chosen by the sub-agent): `Nail`, `Edge`, `Graph` in `placement/motif.hpp`; `PatternString`, `PatternStrings` and `StringRules` in `path/vector_pattern.hpp`; functions `hatching_strings`, `lattice_strings`, `triangulation_graph` and `outline_strings` as the tests call them. The implementers of T011, T031a and T033 to T035 must match this, or the tests are adjusted in the same iteration. Recommendation: accept. Decision taken: accepted. Your choice: ____

- [ ] Q13. Result schema (T064). `result.schema.json` had no stop reason member, so the sub-agent added an optional `stop_reason` integer (enum 1 to 6), as `contracts/vector-run.md` shows. Photo settings store names (spec 006 D14), so this is a possible conflict. Recommendation: keep the integer enum, and decide the naming with Q16. Decision taken: kept. Your choice: ____

- [ ] Q14. Optional members (T063, T065). The `triangulation` object is optional with `spacing_mm` default 10, and `pairing` is optional with default `greedy_local`, refused with `foreign_member` for other patterns. This keeps the unchanged Compute path page writing valid files. It amends ADR 0028 point 2 as well as ADR 0037 point 3. Recommendation: accept. Decision taken: accepted. Your choice: ____

- [ ] Q15. Not added to the schemas: `transparency` (ADR 0040 supersedes the contract example), `string_length_m` and `residual_error_pct` (they stay in settings as in photo results). `contracts/vector-run.md` in the main repository still lists `transparency` and `spool`, which the format does not have. Recommendation: correct `vector-run.md` in iteration 6 (T066 or T067). Decision taken: same. Your choice: ____

- [ ] Q16. Open points raised by the ADR, for the owner, not covered by T063 to T065: (a) `sequence.bin` has no field for the step kind (pattern, duplicated, joining), so R-17 cannot be stored as written; (b) `compute.json` has no member for the Motif choice before "Generate nails" (spec 004 FR-022); (c) the plan says four Motif placements, the spec table lists five methods; (d) the unit of the `nails.json` coordinates (research C-10). Recommendation: decide (a) before iteration 4 (T041 stores steps), and (b) and (c) before iteration 5 (T045). Decision taken: (a) recorded as a blocker for T041, to be settled by the owner; (b), (c), (d) left open in the ADR. Your choice: ____

- [ ] Q17. Route test intent (T023, chosen by the sub-agent). The test `test_shared_duplicate_edge_counted_once` uses a greedy case where edge A-C is shared, because at a 2-opt local optimum no two pairs share an edge. The test checks that the doubled strings are A-D and B-C, one copy each. The name says "counted once", so the owner may want it renamed. Recommendation: keep the name, since it describes the counting rule (FR-021). Decision taken: kept. Your choice: ____

- [ ] Q18. Stop reason 6 location (T008, chosen by the sub-agent). The motif format test checks stop reason 6 in `results/<id>/settings.json`, where the path job writes `stop_reason`, not in `result.json`. T018 and T041 must follow the same place. The docs agent added `stop_reason` to `result.schema.json` (Q13), which conflicts with this. Recommendation: settings.json as the store for stop reasons (photo results store names, spec 006 D14), and drop the duplicate in `result.schema.json` in a later docs change. Decision taken: settings.json. Your choice: ____

- [ ] Q19. Motif placement tests are shaped by judgement (T010, chosen by the sub-agent): the internal API is fixed by the test file (names of enum classes, structs and functions), since tasks.md names none. The triangulation test asserts at least 20 outline nails and a mean nearest-neighbour distance between 0.5 and 1.5 times the spacing, to allow for Triangle refinement. `foreign_member` is asserted in the placement test, not the format test, because the editor returns no report. Recommendation: accept, and the implementers of T011 to T014 and T028 to T032 must match the API. Decision taken: accepted. Your choice: ____

- [ ] Q20. Reference fixture (T044, chosen by the sub-agent). (a) T021 says the hatching case has "40 nails on its outline", but hatching at 45 degrees with a 5 mm step on the 50 mm square gives 28 nails (14 lines). The 40 nails belong to the contour layout of US1. Recommendation: keep the fixture count (28 nails, 14 strings), and read the 40 nails as the contour layout only. Decision taken: same. (b) The fixture does not apply the widened-inside test of spec 006 D6, which would reject every string ending on the outline, the same point as Q11. Decision taken: same as Q11, to be settled by the owner. Your choice: ____

- [ ] Q21. Containment of joining strings (T024 run tests, O-6 A). The spec says joins lie inside the shape, but a join between two separate squares (Q-14) or around a hole (Q-10) cannot lie inside it. Recommendation: FR-003 containment applies to pattern strings only, and joins are checked by continuity (FR-009). The run test does not check containment for joins. Decision taken: same. Your choice: ____

- [ ] Q22. Key names in the request and the Compute nails call (T024 and T051). The contract text says `"method":"motif"` and `"spool"`. The existing code uses `"placement"` and `"spools"` (an array). Recommendation: keep the existing keys (`"placement"` with token `motif`, and `"spools"`), since renaming a key of a public API breaks files and callers, and correct the contract text in iteration 5. Decision taken: existing keys kept. Your choice: ____

- [ ] Q23. Fixture schema mismatch (T024 against T044). The run test reads `strings` as `[from, to]` pairs, `nails` as `[x_um, y_um]`, and it excludes Eulerian path. The fixture (`core/tests/vectors-010.json`) uses objects for nails, one parameter block for all cases, and includes the Eulerian path case. Recommendation: the fixture is the reference (it was computed independently and is the output of T044), so the run test reader is adapted to the fixture. Decision taken: a test-only reconcile edit in `test_vector_run.cpp`, made after the merge of iteration 1 (see the report). Your choice: ____

- [ ] Q10. Fuzz link for LEMON (new, from T005). `core/fuzz/CMakeLists.txt` must link `loomora_fuzzlib` to `loomora_lemon` once `vector_route.cpp` includes LEMON. That file is outside the list of T049. Recommendation: add it in iteration 4, with the exact pairing task T059. Decision taken: deferred to iteration 4. Your choice: ____
