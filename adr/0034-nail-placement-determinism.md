# ADR 0034: Deterministic nail placement (integer micrometres, own generator, no transcendental function)

- **Status**: accepted (owner validation of spec 005, 2026-11-27)
- **Date**: 2026-11-27
- **Spike / requirement**: spec 005 (`specs/005-nail-generation`, plan open point 2; research R4, R6, R9, R12, R15) / FR-013

Accepted with the owner's validation of spec 005.

## Context

Spec 005 (nail generation) has placements that use randomness: density, edge and mesh. FR-013 requires that the same picture, the same settings and the same seed give the same nails, to the millimetre.

The backend is built for every target of the project: Windows 2000 with MinGW-w64 i686 (ADR 0012), Windows x64, Linux with GCC and Clang (WSL), Android with the NDK r15c (ADR 0016), WebAssembly with Emscripten (ADR 0017) and Apple (ADR 0020, ADR 0027). Each compiler and each C library may round a transcendental function (`sin`, `cos`, `atan2`, `exp`, `log`) differently, and the `<random>` distributions are implementation-defined. A difference of one unit in the last place can move a candidate across a distance check, and then the nails differ. A golden file per platform would hide that difference instead of removing it (research R4).

The number 0034 is used because 0031 is the record of the path libraries (ADR 0031, spec 006).

## Decision

The rules below apply to the placement code of `core/src/placement/` (backend, C++11).

1. **No transcendental function.** The placement uses only `+`, `-`, `*`, `/` and `sqrt`, which IEEE 754 requires to be correctly rounded. No `sin`, `cos`, `tan`, `atan2`, `exp` or `log`. The one exception is Triangle (ADR 0032), which calls `cos()` once per run on a constant angle: accepted in research R15, with the digest comparisons of T005 and T068 as evidence.
2. **No contraction, no fast math.** The placement sources are compiled with floating-point contraction off (`-ffp-contract=off` where the toolchain has it; `/fp:precise`, the default, on MSVC). `-ffast-math` is not used.
3. **Own generator.** The random numbers come from `Prng` (`core/src/placement/prng.hpp`): SplitMix64 turns the 64-bit seed into the state of xoshiro256**, and a uniform double is built from the top 53 bits, `(x >> 11) * 2^-53`. No `<random>` distribution is used. The seed is stored in `compute.json` as 16 lowercase hexadecimal digits (ADR 0033). The backend reads no random source and no clock; the UI draws the seed once, when the page first saves a value (research R12).
4. **Integer micrometres.** Every accepted position is rounded to the nearest micrometre (0.001 mm, a half rounded away from zero) before any distance check, so the checks run on the stored values. Distance checks compare squared distances (`d² >= d_min²`), without a square root. The outline step and the outline quantiles are computed in integer micrometres (research R5, R6, R9).
5. **Integer edge pipeline.** The Gaussian, the Sobel gradient and the Canny detector (non-maximum suppression and hysteresis) run on the 8-bit raster with integer arithmetic only. The Gaussian is separable, `[1 4 6 4 1]`, rounded once as `(S + 128) >> 8`; the edge strength is `m = min(255, (|gx| + |gy|) >> 2)`; the Canny sectors are chosen by integer comparisons (research R6).
6. **Fixed orders, no threads.** The placement creates no thread. Iteration orders are fixed: index order, and row-major order for the grids (research R4, rule 5).
7. **Floating-point mode on i686.** The guard is compiled with `#ifdef` on SSE2 (`core/src/placement/fp_mode.hpp`): with SSE2 nothing changes; without SSE2, the x87 precision control is set to 53 bits for the placement run and restored afterwards (decision D7 of `tasks.md`). It is a per-case fallback (ADR 0004).

## Rejected alternatives

- `<random>` distributions: implementation-defined, so another compiler gives other nails.
- A floating-point Canny with `atan2` (research R6): a transcendental function, and the gradient direction would differ between libraries.
- A golden file per platform (research R4): it hides the difference instead of removing it.
- `-ffast-math`: lets the compiler reorder floating-point operations, so the results depend on the compiler.
- Threads inside the backend (research R4, rule 5): the order of the accepted candidates would depend on the scheduling.

## Consequences

- The golden digests of `core/tests/vectors-005.json` (written by `tools/gen_placement_vectors.py`) are compared on each toolchain of the build matrix. Recorded on 2026-11-27: GCC 13.3 and Clang 23 pass; MSVC and MinGW-w64 i686 are not run yet, and the owner accepted that limit (`tasks.md`, note of T068).
- Triangle is the only floating-point code of the refinement that does not come from this project (ADR 0032). Its results are compared by digest on the same toolchains.
- This record declares no fallback. The i686 guard of point 7 is declared in `validation/fallbacks.json` with its code (decision D7).
- To verify: the digests on MSVC and MinGW-w64 i686 (T068), and the rules 1 to 7 by the tests of `core/tests/placement/`.

## Sources

Documents read for the record (2026-11-27):

- `specs/005-nail-generation/spec.md`: FR-013, Clarifications (determinism answer and the numbering)
- `specs/005-nail-generation/research.md`: R4 (rules 1 to 5), R5, R6, R9, R12, R15 (the `cos()` call of Triangle)
- `specs/005-nail-generation/plan.md`: Constitution Check (principles I, III, VIII), open point 2
- `specs/005-nail-generation/tasks.md`: D7, T009, T068 and its note of 2026-11-27
