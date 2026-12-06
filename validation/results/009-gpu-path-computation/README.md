# Measurement record: GPU path computation (spec 009)

Speed-up record of spec 009 (quickstart section 9, spike S-G1 of research D8), one measurement campaign on 2026-12-06.

## Environment

- Date: 2026-12-06
- Loomora commit and branch of the measured build: `dc15dc2`, the merge of `feat/gpu-compute` in the main repository
- Build: CMake preset `host-msvc`, configuration Release, compiler `cl` 19.52 (MSVC 14.52.37025, Visual Studio 2026), Windows SDK 10.0.28000.0. Flags as in research.md, section "Spike S-G1 result": `/nologo /O2 /Ob2 /MT /EHsc /GR /W3 /DWIN32 /D_WINDOWS /DNDEBUG /DLOOMORA_HAS_GPU_ENGINE=1`
- Processor, memory and Windows build of the machine: development PC, Intel Core i5-8300H (4 cores, 8 threads), memory not recorded, Windows 11 Pro 10.0.26300
- Graphics adapter: name, driver version, Direct3D feature level, dedicated video memory (from the capability report): NVIDIA GeForce GTX 1050 Ti, driver 32.0.15.8266, feature level not recorded, 4007 MB dedicated video memory
- Command and arguments, with the `gpu_adapter` value (`hardware` or `software`): `loomora_tests.exe "[.gpu-hardware]"`. The GPU requests of the reference case name `gpu_adapter` `hardware`, and the CPU requests carry no adapter field. The same tag also runs the Stop test on the GPU.
- Repetitions, and how each time was taken: one hardware run of the tag (81 assertions, all pass). In the reference case, each engine is timed once, from after job creation to the end of `loomora_path_job_advance`, with the steady clock. The test reads the capability report before the timer starts. The Stop test requests a Stop after about 500 lines and measures the time from that request to the return of `loomora_path_job_advance`. Spike S-G1 ran once at each canvas size in this campaign. The spike run of T021 (research D8, same machine and driver) gives the 5000 px rows for 50, 250 and 1000 nails. Each spike configuration has one warm-up batch of 256 lines, then three measured batches of 256 lines. Ms per line is the mean over the 768 measured lines (research.md). The GPU batch time includes recording, submission, wait and readback, and the CPU time covers `GreedySearch::run` only.

## Results

Each row is one run of one scenario, with the CPU engine and the GPU engine on the same job and the same request.

| Run | CPU time (s) | GPU time (s) | Adapter | Canvas | Nails | Lines | Final residual | Final error (%) | Stop latency (ms) | CPU waits |
|---|---|---|---|---|---|---|---|---|---|---|
| Reference project, 250 nails, 300 m length budget, both engines end at the length limit | 9.307, includes the admissibility preparation, which both engines run on the CPU | 4.423, includes the admissibility preparation, which both engines run on the CPU. One-time costs (capability report, shader compile): not recorded | NVIDIA GeForce GTX 1050 Ti (GPU engine). CPU engine: none | 512 x 512 px, standard level | 250 | 659 (CPU), 659 (GPU) | not recorded | 35.034079 (CPU), 35.034079 (GPU) | CPU: not run. GPU: 88.2 (Stop after about 500 lines, limit 1000) | GPU: 9 waits for 659 lines, one per batch. CPU: not applicable |

Column meaning:

- **Run**: name of the scenario: nails, canvas level, or the reference project.
- **CPU time (s)**: wall-clock time of the CPU engine, from the start of the run to its end.
- **GPU time (s)**: wall-clock time of the GPU engine on the same scope. Say in the row whether the one-time costs (capability report and shader compile, research D8) are inside the time.
- **Adapter**: name of the graphics adapter, or `WARP` for the software device.
- **Canvas**: width and height in pixels, and the resolution level used.
- **Nails**: number of nails of the job.
- **Lines**: lines drawn when the run ended.
- **Final residual**: residual error at the end, the sum of squared residuals of spec 006 (research D1 of spec 006).
- **Final error (%)**: transmittance error at the end, as the Compute path page shows it (ADR 0039).
- **Stop latency (ms)**: time from the Stop request to the end of the run (spec 009 FR-006 requires at most 1000 ms).
- **CPU waits**: number of times the CPU waited for the GPU during the run. The design expects one wait per batch of lines (FR-006).

Spike S-G1 loop: time per line of the loop only, the GPU loop against the CPU loop, not the whole job. The ratio is CPU divided by GPU, to one decimal.

| Canvas | Nails | CPU ms per line | GPU ms per line | Ratio (CPU / GPU) |
|---|---|---|---|---|
| 5000 px | 50 | 8.6086 | 2.6185 | 3.3 |
| 5000 px | 50 (spike run of T021, research D8) | 8.90 | 2.62 | 3.4 |
| 5000 px | 250 | 24.3705 | 3.1851 | 7.7 |
| 5000 px | 250 (spike run of T021, research D8) | 25.39 | 3.19 | 8.0 |
| 5000 px | 1000 (spike run of T021, research D8) | 117.41 | 4.31 | 27.3 (as printed) |
| 5000 px | 1000 (this campaign, GPU only) | not run | 4.3024 | not run |
| 5000 px | 4000 (this campaign, GPU only) | not run | 6.1830 | not run |
| 512 px | 50 | 0.7291 | 0.2860 | 2.5 |
| 512 px | 250 | 1.8254 | 0.2791 | 6.5 |

Every row is without the prefilter. With the prefilter on, the GPU loop was also about 10 percent faster than without it.

## Reference project comparison

The reference project of spec 006 (250 nails, 512 x 512 target, photo mode, greedy) is run on both engines with the same request. Compare with `validation/results/006-path-computation/bench-sc001.md`.

- Lines, stop reason, length and final errors of the two engines, side by side:
  - Hardware adapter, 250 nails, 300 m budget: both engines end at the length limit (stop reason `length_limit`) with 659 lines and a final error of 35.034079 %. The length is not recorded.
  - WARP (software device), 100-line limit: identical results. Lines, stop reason, length and error are not recorded.
- Differences between the two engines, reported as they are (the GPU results may differ, owner decision of 2026-12-06): none on the measured runs, on the hardware adapter or on WARP.
- Speed on WARP: CPU 4.6 s, GPU 10.9 s at 100 lines. The GPU is slower on WARP. WARP is the software device, so this result says nothing about the hardware adapter.
- Spec 006 benchmark: the bench record gives 747 lines, a final error of 80.004 % and 23.387 s (preparation plus run) for the capped 300 m run, while this record gives 659 lines, a final error of 35.034079 % and 9.307 s on the CPU engine. The current `bench_path.cpp` differs from the hardware test in its target (grey gradient against RGB gradient), its budget (512 MiB against 1 GiB), its engine (`auto` against `cpu`) and its length cap (100000 m against 300 m). The 300 m run came from commit d9597f3, whose bench file is not checked here, so the owner must check that setup. The CPU and GPU engines agree inside this run (659 lines and error 35.034079 % on both), so the gap does not come from the GPU path.

## Auto threshold

Research D8 adds a threshold to "Auto" only where the GPU is slower than the CPU and that case matters.

- Scenario where the GPU is slower than the CPU, or "none": none on the hardware adapter. On WARP the GPU is slower (see the reference project comparison), but WARP is a software device. The measured spike set at 512 px has the GPU faster at 50 and 250 nails.
- Threshold needed: no. No measured hardware scenario has the GPU slower than the CPU. The decision is recorded as question Q22 of spec 009 (always GPU when usable).

## Status against the criteria

- SC-001 (the target: 5 times faster), per nail count on the GPU loop:
  - 250 nails and above, where a CPU value exists: reached (7.7 times at 5000 px and 6.5 times at 512 px at 250 nails, 27.3 times at 1000 nails in the T021 run).
  - 50 nails: below the target (3.3 times at 5000 px, 2.5 times at 512 px).
  - Whole job at the reference project: not reached, 2.10 times (9.307 s against 4.423 s), because the CPU preparation is the same for both engines. Open for the owner (question Q27 of spec 009).
- SC-007 (one CPU wait per 10 lines): met, 9 waits for 659 lines.
- SC-004 (stop within 1 s): met, 88.2 ms.

## Not verified

- ARM64: built, never run (FR-013 of spec 009).
- Graphics cards other than the GTX 1050 Ti: not run in this campaign, only one adapter was measured.
- Windows 10 1809: not run in this campaign, all runs were on Windows 11 Pro 10.0.26300.
- Full job at 512 px: not run. Only the spike loop was measured at that size.
- Software device (WARP) as a speed reference: not verified. WARP is not the hardware, and the GPU is slower on it.
- MinGW Windows 2000 build: not built, owner decision needed on the Windows 2000 build of the lock (question Q26 of spec 009).
- Final residual: not recorded, the hardware test prints the final error only.
- One-time costs (capability report, shader compile) inside the GPU time: not recorded.
- CPU at 1000 nails in this campaign: not run. The 1000 nails CPU value comes from the T021 spike run only (research D8). CPU at 4000 nails: not run, in this campaign and in the T021 run.
- Repetitions: one hardware run. Each spike size has one campaign run, and the 5000 px rows also have the T021 run, so no further variance is measured.
