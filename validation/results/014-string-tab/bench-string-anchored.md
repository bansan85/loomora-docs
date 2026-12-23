# Benchmark: anchored String, time to the first string (host indication)

This record is a host indication. It is not the SC-009 verdict. SC-009 of spec 014 (the first string within 2 seconds on the reference bench, research R11) needs a run on the Windows 10 x64 bench machine, which the owner orders.

- Contract: `specs/014-string-tab` (SC-009, research R11). The time runs from `loomora_path_job_create` to the first `advance` after which `loomora_path_job_step_count` is above 0. The nails are at most 10,000. The times are in milliseconds.
- Benchmark: `core/tests/bench_string_anchored.cpp`, target `loomora_bench_string_anchored`, Release, not part of `all` or `ctest`.
- Code: branch `claude/string-t013`, commit `388ebed2`, the head of the checkout when this record was written. The commit that was built was not recorded.
- Machine: Intel Core i5-8300H at 2.30 GHz, 4 cores and 8 threads, 23.8 GiB RAM, Windows 11 Pro 10.0.26300.
- Compiler: clang++ LLVM 23, Release.
- Load: other processes were running during the runs, so the times are noisy.

## Inputs

- **Solid shapes, Edge**: a 2048 by 2048 pixel image of a solid disk covering 30 % of the picture, a circular support of 400 mm, the Edge fill with a maximum of 10,000 nails.
- **Photograph, Density**: a 2048 by 2048 pixel photograph (a gradient), the Density fill with blue noise at 50 %, a maximum of 10,000 nails.

## Results

| Input | Run 1 (ms) | Run 2 (ms) | Run 3 (ms) | Nails at the first step |
| --- | --- | --- | --- | --- |
| Solid shapes, Edge | 290.1 | 323.6 | 276.3 | 205 |
| Photograph, Density | 1348.4 | 1437.6 | 1373.9 | not recorded |

The bench prints neither the share of the placement nor the share of the table in the time. The share of each part is not measured.

On this host, both inputs stayed under the 2 second limit of SC-009. This result does not replace the verdict on the bench machine.
