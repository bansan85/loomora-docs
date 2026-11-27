# Path benchmark: Linux x86_64, GCC, Release

Contract: specs/006-path-computation (SC-001: the path of the reference project within 2 minutes; 3,000 lines requested or the end of the search when it stops earlier). No threshold applies on this target: the time is measured and reported, not compared to a limit.

- Code: detached worktree C:/r/loomora-bench-floors at commit 0d9091d (branch feat/spec-006-backend-p5, "test: remove the length cap of the benchmark"). Benchmark source core/tests/path/bench_path.cpp, unchanged from that commit.
- Submodules of the worktree, at their pinned commits: third_party/zlib 51b7f2a, third_party/rapidjson 297637bc, third_party/nanoflann 92911c0 (checked out from local copies, no network).
- Clipper2 port: LOOMORA_CLIPPER2_DIR=/mnt/c/r/Clipper2-c11, commit 3adb5de (the port commit of the main repository).
- Target: loomora_bench_path, Release. Configured with CMake 3.31.12 and Ninja, with the cache of the host-gcc preset (CMAKE_C_COMPILER=gcc, CMAKE_CXX_COMPILER=g++) and CMAKE_BUILD_TYPE=Release, in ~/loomora-build/bench-floors-linux (outside the repository).
- Compiler: GCC 13.3.0 (Ubuntu 13.3.0-6ubuntu2~24.04.1). Compile flags of bench_path.cpp: -O3 -DNDEBUG -std=c++11 (the target sets CXX_STANDARD 11 with CXX_EXTENSIONS OFF).
- Command: ../core/tests/loomora_bench_path bench-path.loomora, run from ~/loomora-build/bench-floors-linux/run. The project file is removed by the benchmark at the end.
- Reference project: 250 nails, 512 x 512 target, standard resolution, greedy, sequential, photo mode, error threshold 0, 3,000 lines requested. Uncapped request: max_length_m 100000 (the largest value the request accepts), so the search ends by itself.
- Machine: Intel Core i5-8300H at 2.30 GHz (4 cores, 8 threads), 20,483,736 kB RAM (MemTotal), Ubuntu 24.04.5 running under WSL2 (kernel 6.18.58.1-microsoft-standard-WSL2), so the run is inside a virtual machine.
- CPU: no ninja or loomora_tests process was running just before the run (checked; another test run had finished). The run was a single process.
- Date: 2026-11-27 (09:50 UTC).

## Result: uncapped run

| Measure | Value |
| --- | --- |
| Prepare time (job creation, admissibility build) | 0.308 s |
| Run time (greedy, wall clock) | 68.508 s |
| Total (prepare + run) | 68.816 s |
| Lines drawn | 1435 |
| Stop reason | 4, no_improvement |
| Length | 493393.6 mm |
| Error | 74.990 % |
| Exit code | 0 |

No threshold applies on this target.

## Notes

- The lines, stop reason, length and error are the same as in the Windows x64 record (bench-sc001.md, uncapped run: 1435 lines, stop reason 4, 493393.6 mm, 74.990 %). Only the times differ: Windows x64 gave 48.7 s and 49.0 s total in its two runs on the same CPU under Windows 11, against 68.8 s here (WSL2). This difference is not analysed here.
- Stop reason codes (core/include/loomora_path.h): 1 line_limit, 2 length_limit, 3 error_threshold, 4 no_improvement, 5 user.
- A single run only; no variance is measured on this target.
