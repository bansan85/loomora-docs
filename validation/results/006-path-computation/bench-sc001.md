# SC-001 benchmark: Windows x64, MSVC, Release

Contract: specs/006-path-computation (SC-001, relaxed for this run to 3,000 lines or the end of the search when it stops earlier, within 2 minutes). The 10-second threshold of SC-001 is not applied here; the time is measured and reported.

- Code: worktree C:/r/loomora-spec-006-int, branch feat/spec-006-integration at d45e747 (merges of backend phases 5 to 7, Windows 2000 shim and tests, WinUI compute page).
- Target: loomora_bench_path (core/tests/path/bench_path.cpp), Release, x64, built with cmake --preset host-msvc (Visual Studio 18 2026, MSVC 14.52.37025, LOOMORA_BUILD_SHARED=ON), with -DLOOMORA_CLIPPER2_DIR=C:/r/Clipper2-c11.
- Command: loomora_bench_path.exe <Windows path of the project file>, run once from C:/Users/legar/loomora-build/spec-006-int-bench-run.
- Reference project: 250 nails, 512 x 512 target, standard resolution, greedy, sequential, photo mode, max length 300 m, error threshold 0, 3,000 lines requested.
- Machine: Intel Core i5-8300H at 2.30 GHz (4 cores, 8 threads), 23.8 GB RAM, Windows 11 Pro 10.0.26300.

## Result (one run)

| Measure | Value |
| --- | --- |
| Prepare time (job creation, admissibility build) | 0.175 s |
| Run time (greedy, wall clock) | 23.212 s |
| Total (prepare + run) | 23.387 s |
| Lines drawn | 747 |
| Stop reason | 2, length_limit (the 300 m maximum length was reached) |
| Length | 299999.7 mm |
| Error | 80.004 % |
| Total within 120 s | yes |

## Verdict

Pass for the relaxed SC-001: the search ended before the line limit (length_limit at 747 lines), and the total is 23.4 s, within 120 s.

## Notes

- The run was ended by the length cap of the request, not by the line count; 3,000 lines were not reached.
- An earlier run of the same benchmark on this machine (C:/Users/legar/loomora-build/bench-baseline.txt, not stored) gave 45.818 s for the same 747 lines and stop reason. The difference (about 2x) is not analysed here; the two runs do not come from the same build.
- Single run; no repetition and no variance measured.
