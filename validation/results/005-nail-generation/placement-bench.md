# Placement benchmark (spec 005, T067)

Program: `loomora_bench_placement` (`core/tests/bench_placement.cpp`, target `EXCLUDE_FROM_ALL`, quickstart section 1).
Run as `loomora_bench_placement 100000` (the count of the large scenario, the default). Source: `feat/nail-generation`
at b8bb1ee, not changed for this record. Build: GCC 13.3.0 (Ubuntu 24.04 in WSL), Release, `-O3 -DNDEBUG`,
`-std=c++11 -Wall -Wextra -pedantic`. Host: Windows 11, WSL2 Ubuntu 24.04 (kernel 6.18), Intel Core i5-8300H, 8 logical
CPUs, 19 GB visible to WSL. The host was not idle: another agent's build and check job ran in the same WSL instance during
the run (load average 2 to 5). The run was made once and not repeated.

## Large scenario (SC-005 input): 100,000 nails, 3,000 x 3,000 mm support, minimum distance 0.1 mm

| Method | Placed | Reason | Time (s) | Max gap (s) | Mesh spacing (mm) |
| --- | ---: | --- | ---: | ---: | ---: |
| outline | 99,996 | min_distance | 0.188 | 0.046 | - |
| edge (Canny) | 52,000 | min_distance | 0.232 | 0.110 | - |
| density, blue noise | 100,000 | none | 12.466 | 0.565 | - |
| density, Poisson disk | 100,000 | none | 2.081 | 0.112 | - |
| density, Voronoi | 100,000 | none | 2.632 | 0.152 | - |
| mesh, adaptive grid | 95,516 | no_room | 7.017 | 0.106 | 13.121 |
| mesh, Delaunay | 53,397 | min_distance | 1.731 | 1.713 | 9.000 |

Max gap: the longest time between two calls of the progress callback (start and end of the run included).

## Small scenario (SC-004): 200 nails, 300 x 300 mm support, minimum distance 2 mm

| Method | Placed | Reason | Time (s) | Max gap (s) | Mesh spacing (mm) |
| --- | ---: | --- | ---: | ---: | ---: |
| outline | 200 | none | 0.000 | 0.000 | - |
| edge (Canny) | 166 | min_distance | 0.027 | 0.027 | - |
| density, blue noise | 200 | none | 0.036 | 0.036 | - |
| density, Poisson disk | 200 | none | 0.041 | 0.041 | - |
| density, Voronoi | 200 | none | 0.761 | 0.039 | - |
| mesh, adaptive grid | 200 | none | 0.101 | 0.026 | 37.709 |
| mesh, Delaunay | 143 | min_distance | 0.016 | 0.016 | 20.000 |

## Stop latency (SC-005): stop requested 0.2 s after the start, large scenario

| Method | Outcome | Time (s) | Nails kept | Latency (s) |
| --- | --- | ---: | ---: | ---: |
| outline | completed before the stop | 0.208 | 99,996 | - |
| edge (Canny) | completed before the stop | 0.191 | 52,000 | - |
| density, blue noise | stopped | 0.315 | 0 | 0.115 |
| density, Poisson disk | stopped | 0.220 | 0 | 0.020 |
| density, Voronoi | stopped | 0.209 | 0 | 0.008 |
| mesh, adaptive grid | stopped | 0.250 | 0 | 0.050 |
| mesh, Delaunay | stopped | 1.707 | 0 | 1.507 |

Latency: the time from the stop request to the return of `place()`, which must hold no nail.

## Requirements

- SC-004 (200 nails in 5 s or less, all methods): **met**, slowest 0.761 s (density, Voronoi).
- SC-005 (stop answered within 1 s, no nail kept): **not met**. Slowest latency 1.507 s (mesh, Delaunay). The other six
  methods answer in 0.008 to 0.115 s. The Delaunay method also has the longest gap between two progress calls (1.713 s),
  which is consistent with one long step between two stop checks. Not changed here: the owner decides on the fix.
