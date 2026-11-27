# ADR 0032: Triangle for the Delaunay refinement, as a pinned submodule (amends ADR 0022)

- **Status**: accepted (owner validation of spec 005, 2026-11-27)
- **Date**: 2026-11-27
- **Spike / requirement**: spec 005 (`specs/005-nail-generation`, tasks T001 to T006, T062, T068; research R15) / FR-011 (mesh placement, US4)

Accepted with the owner's validation of spec 005.

## Context

The mesh placement of spec 005 (US4, FR-011) refines a Delaunay triangulation of the nail points by circumcentre insertion (Ruppert and Shewchuk, 2002). A robust refinement is hard to write, because the geometric predicates must be exact on degenerate inputs such as aligned or cocircular points. The reference implementation is Triangle, by Jonathan Richard Shewchuk, version 1.6, a C program (research R15).

Triangle's licence is not one of the two the project allows (MIT or BSD-3; GPL and LGPL are excluded, spec Clarifications). The licence text read in the spike (the archive `triangle.zip`) allows free redistribution provided that the copyright notices are not removed and no compensation is received. The archive does not contain the sentence "may not be sold or included in commercial products without a license". On 2026-11-22 the owner accepted the exception, because the software is free and not used commercially (spec Clarifications; research R15).

ADR 0022 allows two third-party libraries in the backend, zlib and RapidJSON, as pinned git submodules. This record adds Triangle as a third one, with a C target of its own: Triangle is C, not C++, so it stays outside the C++11 target property of the backend (principle I of spec 005, ADR 0011).

The first choice of spec 005 was a download at build time: CMake `FetchContent` from the netlib archive, with a pinned SHA-256 (spec Clarifications of 2026-11-22, research R15, plan Build). The owner's decision D6 (`tasks.md`, 2026-11-25) replaces the download by a git submodule, so that the build needs no download. The text of spec 005 that describes the download is superseded by D6 and by this record.

## Decision

1. **Triangle 1.6 with one change, the 64-bit pointer fix of commit 21a41f8 of the fork `bansan85/triangle` (`unsigned long` replaced by `uintptr_t`, `<stdint.h>` included; the import is 67db8f2), as the git submodule `third_party/triangle`.** The commit is **21a41f8** (decision D6). The fork is not changed for the error handling (decision D5): the pointer fix is its only change, and the source is compiled with that change only. No copy of it is kept in the repository of the project. The archive read in the spike (`triangle.zip`, 158,528 bytes, SHA-256 `1766327add038495fa3499e9b7cc642179229750f7201b94f8e1b7bee76f8480`) is the reference of Triangle 1.6, before the pointer fix.
2. **Build.** The static library `loomora_triangle` is built as **C90** (`C_STANDARD 90`, `C_STANDARD_REQUIRED ON`, `C_EXTENSIONS OFF`), on that target only, so the C++11 target property of the backend is not changed (principle I). The definitions are `TRILIBRARY`, `ANSI_DECLARATORS` and `NO_TIMER`; `SINGLE` is not defined, so `REAL` is `double`. The warnings `-Wall -Wextra -pedantic -ffp-contract=off` are set on GCC and Clang. The library is linked privately into `loomora` and `loomora_shared` (`core/CMakeLists.txt`).
3. **Switches and size criterion.** The wrapper calls Triangle with the constant switches `pq20uQ`: `p` (the planar graph of the support and its exclusion zones), `q20` (minimum angle of 20 degrees, research R8), `u` (the size criterion) and `Q` (no terminal output). The size criterion is the function `triunsuitable`, the hook of the `-u` switch: the wrapper defines `EXTERNAL_TEST` and provides it, and it returns 1 for a triangle larger than the target size `h(p) = s / sqrt(rho(p))`, capped at `4 s` (research R8, R15).
4. **Errors and `exit()`.** Triangle ends the process with `exit()` on its error paths, reached through `triexit()` (42 call sites, and `internalerror()` on 11). The wrapper checks its input before the call (checks C1 to C6 of research R15, T003): at least three distinct vertices with finite coordinates; a valid planar graph (no shared or crossing segments, no vertex on a segment, no segment shorter than 1 µm); coordinates at most 1,000,000 mm in absolute value, with separations of at least 0.001 mm; every corner of the support and of the zones of at least 60 degrees; a size function that is finite and at least the spacing `s`; and the constant switch string. For an accepted input, the error paths E1 to E4 of the source are not reached. The source is not edited to intercept `exit()`: this is the checks-only option of research R15 (option A), which decision D5 of `tasks.md` names "option X".
   - **Not covered**: the out-of-memory path. When `malloc` fails, Triangle still ends the process through `exit()`. The placement cannot recover from it. This record documents it, as decision D5 requires.
5. **Floating point and determinism.** Triangle's circumcentres are ordinary floating-point operations. Its single `cos()` call, made once per run to set the minimum angle from the constant 20 degrees, is the only transcendental call on the refinement path: it is accepted (ADR 0034, rule 1; research R15), with the digest comparisons of T005 and T068 as evidence. On the i686 build, the guard of ADR 0034, rule 7 (decision D7 of `tasks.md`) applies; research R4 first proposed the compile switch `-mfpmath=sse -msse2` for the whole i686 target.
6. **ADR 0022 is amended**: the third-party sources of the backend are zlib, RapidJSON and Triangle. No other dependency is added (research R14).

## Rejected alternatives

- **Build-time download with a pinned SHA-256** (the first choice of spec 005, research R15): it needs CMake 3.14 or later, above the minimum 3.13 of the root; it needs the network at the first build; and the archive is served over plain HTTP, so only the checksum protects it. Replaced by the submodule (decision D6).
- **An own refinement on Shewchuk's public-domain predicates** (research R15, option B; plan, Complexity Tracking): rejected by the owner in favour of the reference implementation.
- **umeshu** (MIT, same algorithm): archived since 2017, depends on Boost, no sizing field.
- **geogram** (BSD-3): needs C++17, which the backend (C++11) cannot use; no refinement found.
- **TriMe++** (BSD-3): uses OpenMP threads and moves points instead of inserting circumcentres; the Voro++ it bundles has a licence with extra clauses.
- **CGAL**: GPL or a commercial licence.
- **delaunator-cpp**: unmaintained for about eight years and no refinement (owner's rejection).
- **Qhull**: licence classed as limited copyleft, no refinement.

## Consequences

- The backend has three pinned third-party sources: zlib (`third_party/zlib`), RapidJSON (`third_party/rapidjson`) and Triangle (`third_party/triangle`). A clone needs `git submodule update --init` for each of them (ADR 0022).
- The licence exception stays. It rests on the owner's statement that the software is free and not used commercially, and it must be reviewed if that changes. The conditions of the licence (copyright notices kept, no compensation) are kept by the source as the fork holds it. Open point: the fork's `triangle.c` carries no notice of the pointer fix, and the licence requires a modified version to be clearly marked (note of T082 in `tasks.md`).
- The source gives 13 warnings with GCC 13.3 (research R15, T004, measured on the 1.6 archive; the lines of the fork are one more, because of the include). They are not errors: the target has no `-Werror`.
- The out-of-memory path ends the process (point 4).
- This record declares no fallback. The i686 guard of ADR 0034, rule 7 is declared in `validation/fallbacks.json` with its code (decision D7).
- Not verified yet: the exit paths by running them (the list comes from reading the source), and the digests on MSVC and MinGW-w64 i686, which were not run on 2026-11-27 (note of T068 in `tasks.md`).

## Sources

Documents read for the record (2026-11-27):

- `specs/005-nail-generation/research.md`: R4, R8, R14, R15 (the spike findings of T001 to T004, the licence, the residual risk)
- `specs/005-nail-generation/spec.md`: FR-011 and Clarifications of 2026-11-22 (licence and distribution)
- `specs/005-nail-generation/plan.md`: Constitution Check (principles I, III, VIII), Build, Complexity Tracking
- `specs/005-nail-generation/tasks.md`: D5, D6, D7, T001 to T006, T062, T068 and their notes
- `adr/0022-vendored-zlib-rapidjson.md`: the submodule rule that this record amends

Not read: the Triangle source and the fork `bansan85/triangle` themselves. The facts about the source come from the spike recorded in research R15.
