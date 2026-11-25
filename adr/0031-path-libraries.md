# ADR 0031: External C++11 libraries for the path computation (extends ADR 0022)

- **Status**: proposed (the owner accepts it at gate G2)
- **Date**: 2026-11-25
- **Spike / requirement**: T002, T007, T021 to T023 (spec 006, gate G2) / FR-020, FR-022, FR-023

## Context

The path computation of spec 006 needs two things the backend does not have: polygon operations on integer coordinates (difference, offset, containment) and a k-d tree for radius queries over the nail centres. The backend is C++11 as a target property (ADR 0001, ADR 0011), and every target of FR-020 compiles it. Two floors are older than the usual toolchains: Windows 2000 with MinGW-w64 (ADR 0012, ADR 0002) and macOS Mavericks with clang 3.4 and libc++ (ADR 0027).

ADR 0022 pinned zlib and RapidJSON as git submodules, so that the exact bytes come from one pinned upstream commit. This record applies the same rule to the two libraries of spec 006. No other third-party code is added without an ADR.

## Decision

1. **Clipper2, the owner's fork.** The polygon library is the C++11 port of Clipper2 in the fork `bansan85/Clipper2` (`https://github.com/bansan85/Clipper2`), at a pinned commit that contains the port. The upstream Clipper2 is C++17 and is not used as is. The port covers the whole library and changes the upstream sources only where C++11 requires it (syntax, attributes, library calls); it does not change the algorithms, the integer coordinate type or the public interface (FR-023). The port starts from the upstream commit `884ba82` (the head of the fork's `main`), on the branch `cpp11`.
   - **Publication** (plan owner decision 12, decided): the fork is published and the port is not vendored as a subtree. The owner pushes the branch `cpp11` to `bansan85/Clipper2` (gate G4); no agent pushes.
   - **Pinned commit**: to be filled by T023 (the port commit on the branch `cpp11`).
   - **Submodule**: `third_party/clipper2`, built as the static C++11 target `loomora_clipper2` (`cmake/loomora_clipper2.cmake`, `CXX_STANDARD 11`, `CXX_STANDARD_REQUIRED ON`, `CXX_EXTENSIONS OFF`, include directory as a SYSTEM include), like `loomora_zlib`.
   - **Licence**: Boost Software License 1.0. The `LICENSE` file at the root of the fork starts with "Boost Software License - Version 1.0 - August 17th, 2003" (read on the branch `cpp11`, commit `884ba82`, on 2026-11-25). The copyright notices and the licence text stay in every copy of the source, the port included.

2. **nanoflann, the k-d tree of the nail prefilter.** It is pinned as the git submodule `third_party/nanoflann` (URL `https://github.com/jlblancoc/nanoflann.git`) at the **tag `v1.2.3`**, commit **`f2efec0110eb68edf8cae90fce394a5044bf3db8`** (committed 2016-12-20). It is header-only: the only file used is `include/nanoflann.hpp`, a SYSTEM include of `loomora`.
   - **Licence**: BSD 2-Clause. The file `COPYING` at the root of the tree and the header itself ("Software License Agreement (BSD License)", conditions 1 and 2) give it.
   - **Why this tag**: the plan requires nanoflann to be C++03 compatible (research D16). Tag `v1.3.0` and later include `<array>`, a C++11 header that stops the C++98 compilation. Tag `v1.4.0` and later use `nullptr`; tag `v1.9.0`, the one first suggested for the pin, also uses `constexpr` and `std::atomic`. The latest GitHub release, `2.0.2` (2026-11-14), needs C++11 at least and uses C++17 for its optional manifold code. So the latest release that is C++03 compatible is `v1.2.3`, the last tag before `<array>` appears.
   - **Check made on 2026-11-25**: a probe that builds a k-d tree and runs a kNN query and a radius query compiles with g++ 13.3 (WSL, Ubuntu 24.04) under `-std=c++98 -pedantic-errors -Wall -Wextra`, with no diagnostic, and runs. The header is parsed as a whole in C++98 mode; the templates the path module does not instantiate are only parsed. The probe is not stored (ADR 0014).
   - A newer nanoflann is a new pin in a visible commit, with its own C++03 or C++11 check and an amendment of this record.

3. **Not used.**
   - Clipper 6.4.2: C++98 and obsolete according to its author, with no further updates. The fork replaces it.
   - Boost.Geometry: large to vendor, and its Windows 2000 MinGW build is an unknown risk.
   - CGAL: needs C++14 or later, and GMP.
   - GEOS: LGPL, a large C API, more than the feature needs.
   - Clipper2 upstream as is: C++17, against the C++11 rule of the backend.

4. **Toolchains that compile the libraries.** The port and nanoflann are built with the backend on every target of FR-020: Windows 2000 with MinGW-w64 i686 (ADR 0012, `cmake/toolchains/mingw-w64-win2000-i686.cmake`), Windows x64 with MinGW-w64, Linux with GCC (from WSL), Android with the NDK r15c (ADR 0016), WebAssembly with Emscripten (ADR 0017), iOS with Xcode 5.1.1 (ADR 0020), macOS Mavericks with clang 3.4 of Xcode 5.1 (ADR 0027) and the latest macOS, whose version is fixed at gate G5 (ADR 0027).

## Consequences

- **Windows 2000.** The port and nanoflann are built with MinGW-w64 i686. Their imported functions are checked against the allowlist of `tools/check_imports.py` (T081). A function outside the allowlist is reported to the owner; no fallback is added without a decision.
- **macOS Mavericks.** The floor is clang 3.4 with libc++ (ADR 0027): no C++14 or later language feature and no library function absent from that toolchain. The port removes what the floor lacks, in the port itself (T022). Constructs still unverified on this toolchain are `<optional>` (included by `clipper.offset.h`, which every consumer includes), `std::max_align_t` and the clang pragma (research D16); they are checked at T031.
- **Pins.** The fork commit is recorded in this record and in the settings field `clipper2_commit` (research D14) at T023. The nanoflann commit is the one given above. Any change of pin is a visible commit and an amendment of this record.
- **Licences.** The Boost 1.0 licence and the BSD 2-Clause licence both need the notices to stay with the source; both trees keep them. BSD 2-Clause also asks for the notice in the documentation that comes with a binary distribution. This is not verified here and is for the owner to check at release.
- **Fallbacks.** This record declares none.
- **To verify.** The port acceptance on the host and on each target (T016, T022c, T026 to T032), the SYSTEM includes and the target properties (T083), and the nanoflann queries in the backend tests.

## Sources

Documents read for the draft (2026-11-25):

- `specs/006-path-computation/research.md`: D6, D14, D16, D17, D18
- `specs/006-path-computation/plan.md`: Technical Context, Constitution Check, owner decisions 9 to 12
- `specs/006-path-computation/tasks.md`: T002, T007, T021 to T023, T081, T083
- `LICENSE` at the root of the Clipper2 fork (branch `cpp11`, commit `884ba82`), read only
- `COPYING` and `include/nanoflann.hpp` of nanoflann `v1.2.3`; the tag list and the release list of the nanoflann repository (2026-11-25)
