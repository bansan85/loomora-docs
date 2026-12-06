# Measurement record: GPU path computation (spec 009)

Template for the speed-up record of spec 009 (quickstart section 9, spike S-G1 of research D8). Copy the sections below into one record per measurement campaign and fill every cell from the run. A cell that was not measured holds "not run", and the section "Not verified" gives the reason. A repeated run is added to the same record with its result.

## Environment

- Date:
- Loomora commit and branch of the measured build:
- Build: CMake preset, compiler and version, configuration, flags:
- Processor, memory and Windows build of the machine:
- Graphics adapter: name, driver version, Direct3D feature level, dedicated video memory (from the capability report):
- Command and arguments, with the `gpu_adapter` value (`hardware` or `software`):
- Repetitions, and how each time was taken:

## Results

Each row is one run of one scenario, with the CPU engine and the GPU engine on the same job and the same request.

| Run | CPU time (s) | GPU time (s) | Adapter | Canvas | Nails | Lines | Final residual | Final error (%) | Stop latency (ms) | CPU waits |
|---|---|---|---|---|---|---|---|---|---|---|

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

## Reference project comparison

The reference project of spec 006 (250 nails, 512 x 512 target, photo mode, greedy) is run on both engines with the same request. Compare with `validation/results/006-path-computation/bench-sc001.md`.

- Lines, stop reason, length and final errors of the two engines, side by side:
- Differences between the two engines, reported as they are (the GPU results may differ, owner decision of 2026-12-06):

## Auto threshold

Research D8 adds a threshold to "Auto" only where the GPU is slower than the CPU and that case matters.

- Scenario where the GPU is slower than the CPU, or "none":
- Threshold needed: yes or no, with the reason:

## Not verified

List every platform and graphics card that was not run, with the reason. Include at least: ARM64 (FR-013 of spec 009), any graphics card other than the one above, and Windows 10 1809.
