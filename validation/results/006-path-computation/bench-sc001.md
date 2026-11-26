# SC-001 benchmark: Windows x64, MSVC, Release

Contract: specs/006-path-computation (SC-001: the path of the reference project within 2 minutes; 3,000 lines requested or the end of the search when it stops earlier). For this record the threshold is a total within 120 s. The 10-second figure of SC-001 is not applied; the time is measured and reported.

- Code: worktree C:/r/loomora-spec-006-int, branch feat/spec-006-integration at d45e747 (merges of backend phases 5 to 7, Windows 2000 shim and tests, WinUI compute page).
- Target: loomora_bench_path (core/tests/path/bench_path.cpp), Release, x64, built with cmake --preset host-msvc (Visual Studio 18 2026, MSVC 14.52.37025, LOOMORA_BUILD_SHARED=ON), with -DLOOMORA_CLIPPER2_DIR=C:/r/Clipper2-c11. The benchmark links the static loomora.lib.
- Command: loomora_bench_path.exe <Windows path of the project file>, run from C:/Users/legar/loomora-build/spec-006-int-bench-run.
- Reference project: 250 nails, 512 x 512 target, standard resolution, greedy, sequential, photo mode, error threshold 0, 3,000 lines requested. The reference spool has no available length, so the request length cap is the only length limit.
- Machine: Intel Core i5-8300H at 2.30 GHz (4 cores, 8 threads), 23.8 GB RAM, Windows 11 Pro 10.0.26300.

## SC-001 result: uncapped run

The request field max_length_m is set to 100000 (the largest value the request accepts), instead of 300. The length cap is then removed in practice: the runs reached 493.4 m, past the former 300 m limit.

The uncapped binary is a scratch build of the same source (d45e747): only the value of max_length_m in bench_path.cpp was changed, from 300 to 100000. It is built with cl from C:/Users/legar/loomora-scratch/bench-uncapped (outside the repository) into C:/Users/legar/loomora-build/spec-006-int-bench-uncapped/bench_path_uncapped.exe, and linked with the Release libraries of the spec-006-int-bench build. The change is not committed.

| Measure | Run 1 | Run 2 |
| --- | --- | --- |
| Prepare time (job creation, admissibility build) | 0.153 s | 0.195 s |
| Run time (greedy, wall clock) | 48.862 s | 48.484 s |
| Total (prepare + run) | 49.015 s | 48.679 s |
| Lines drawn | 1435 | 1435 |
| Stop reason | 4, no_improvement | 4, no_improvement |
| Length | 493393.6 mm | 493393.6 mm |
| Error | 74.990 % | 74.990 % |
| Total within 120 s | yes | yes |

Verdict: pass for the 120 s threshold (49.0 s and 48.7 s). The 10-second figure of SC-001 is not met (about 49 s). The search ended by no_improvement at 1435 lines, before the 3,000-line limit was reached.

## Capped run (not an SC-001 measurement)

The run capped by the 300 m length limit of the request (max_length_m 300), made earlier (commit d9597f3). It does not measure SC-001: the search stopped at the length cap, not at the end of the search.

| Measure | Value |
| --- | --- |
| Prepare time (job creation, admissibility build) | 0.175 s |
| Run time (greedy, wall clock) | 23.212 s |
| Total (prepare + run) | 23.387 s |
| Lines drawn | 747 |
| Stop reason | 2, length_limit (the 300 m maximum length was reached) |
| Length | 299999.7 mm |
| Error | 80.004 % |

## Notes

- The two uncapped runs give the same lines, stop reason, length and error; the times differ by 0.3 s (under 1 %).
- Stop reason codes (core/include/loomora_path.h): 1 line_limit, 2 length_limit, 3 error_threshold, 4 no_improvement, 5 user.
- An earlier run of the capped benchmark on this machine (C:/Users/legar/loomora-build/bench-baseline.txt, not stored) gave 45.818 s for the same 747 lines and stop reason. The difference (about 2x) is not analysed here; the two runs do not come from the same build.
- Each run is a single process; no variance beyond the two runs is measured.
