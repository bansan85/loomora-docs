# Engine and implementation overview

This page describes how Loomora is built: the engine (the backend), the code layout, the technical rules and where the decisions are recorded. The decisions themselves are the numbered records in this folder; the product description is in the root `README.md`.

## The engine

- One backend, written in strict C++11 (namespace `loomora`), in `core/`. Every interface uses it and none of them computes anything.
- The only way in is a handwritten C API, `core/include/loomora.h`. The backend is the static library `libloomora.a`. Interfaces never include anything from `core/src`.
- The backend is always compiled as C++11 (`CXX_STANDARD 11`, `CXX_STANDARD_REQUIRED ON`, `CXX_EXTENSIONS OFF`), set as a target property and never globally, so the standard of an interface never leaks into it.
- The HLSL kernels of the GPU engine are the exception: they implement the greedy search a second time, on the GPU (ADR 0041).
- Tests are in `core/tests/`: Catch2, `selftest` and the reference vectors in `vectors.json`.
- At this stage the engine only builds the probe record and the greeting "Bonjour " followed by the input.

## Code layout

| Path | Content |
|---|---|
| `core/` | the backend, its C API and its tests |
| `bridge/` | glue with no logic: `jni/` (Android, built by the Android Legacy UI), `wasm/` (Emscripten, not built yet) |
| `ui/legacy/`, `ui/modern/` | one folder per platform and UI variant, each in the native language, with no logic |
| `cmake/toolchains/` | toolchain files: MinGW-w64 (Windows 2000 i686, Windows x86_64), Linux i686 and Android NDK r15c |
| `tools/` | Python host tools: `verify.py`, `build.py`, `run_vectors.py`, `check_std.py`, `check_imports.py`, `check_probe.py`, `check_ui_logic.py`, `validate_records.py`, `measure_sharing.py`, `prefix_check.py`, `report.py`, `diff_verdicts.py`, and `trials/` (drivers that produced the evidence) |
| `specs/001-loomora-cross-platform/` | specification, plan, research, tasks, quickstart, contracts |
| `docs/implementation/` | this git submodule (`../loomora-docs`): the ADRs and `validation/` (platforms, verdicts, deliverables, fallbacks, evidence, procedures, report) |
| `third_party/catch2/` | git submodule, Catch2 (tests only) |
| `third_party/zlib/`, `third_party/rapidjson/` | git submodules, zlib v1.3.1 and RapidJSON 297637bc (ADR 0022); only the zlib sources needed are built, through `cmake/loomora_zlib.cmake` |

## Interfaces

Each interface is native and thin. Four exist: Windows Legacy (plain Win32, C++11), Linux Legacy (Xlib with Xft, C++11), Linux Modern (gtkmm, up to C++17) and Android Legacy (Java views and JNI glue, API 9 to 23). The Legacy ones target very old systems (down to Windows 2000), the Modern ones current systems.

## Technical rules

- Legacy interfaces are C++11; Modern ones may use up to C++17 (for example gtkmm 4 needs it).
- Linux interfaces are C++ built with CMake; Meson and Makefiles are not used.
- Linux binaries are compiled on the machine that runs them. Windows binaries are cross-compiled with MinGW-w64 from WSL.
- A fallback applies only to the problematic case (platform, compiler, OS version, architecture), never to everyone, and is declared in `validation/fallbacks.json`.
- The minimum GTK version is 3.10; newer features sit behind compile-time macros.
- Evidence is stored only when it proves something new. No image is added without the owner's authorization.
- `python tools/verify.py quick` verifies any branch; `full` only for a graphical change.

The complete rules are in `CLAUDE.md` at the root of the repository. Building and running are described in `docs/building/README.md`.

## Decision records

| Record | Subject |
|---|---|
| 0001 | backend in C++11 behind a C API |
| 0002 | Windows 2000 `GetThreadId` shim |
| 0003 | Windows 2000 VM and Unicode launcher |
| 0004 | fallback per case |
| 0005 | GTK version policy |
| 0006 | Linux Modern interface in gtkmm with CMake |
| 0007 | Linux builds on the target machine |
| 0008 | native interfaces per platform, Legacy and Modern |
| 0009 | Win32 instead of MFC for Windows Legacy |
| 0010 | Linux interfaces in C++ with CMake |
| 0011 | C++ standards per target |
| 0012 | MinGW-w64 cross toolchain from WSL for Windows |
| 0013 | verification levels, `quick` and `full` |
| 0014 | evidence rules |
| 0015 | Python host tools: Python 3.8+, standard library only |
| 0016 | Android Legacy: NDK r15c, CMake toolchain file and scripted APK build for API 9 |
| 0017 | Web: WebAssembly path with the current Emscripten, JavaScript path with Emscripten 1.39.20 fastcomp, Internet Explorer up to 9 dropped |
| 0018 | continuous integration on GitHub-hosted runners only; what they cannot run is a local run |
| 0019 | Apple trials in macOS virtual machines: QEMU/KVM in WSL2 on the owner's PC, prepared and not yet run |
| 0020 | Apple cross toolchain per target: Xcode 26 on the hosted runner, osxcross and Xcode 5.1.1 only for real hardware |
| 0021 | `.loomora` project file: ZIP container, deterministic writer, entry layout and identifiers (accepted) |
| 0022 | zlib and RapidJSON as pinned git submodules (accepted) |
| 0023 | opaque handles extend rule 3 of ADR 0001; additive project API, `LOOMORA_ABI_VERSION` stays 1 (accepted) |
| 0024 | the WinUI 3 interface prototype (spec 003) has no automated tests; manual checks replace them, deviation from principle IV limited to spec 003 (accepted) |
| 0025 | compute parameters in the extension entry x-loomora/jobs.json (option A of spec 004, accepted; storage superseded by 0029) |
| 0026 | amendment of 0025: four `compute_path` members added, `nail_count` dropped, pruning at validation, practical maxima, no leading zero in keys (accepted) |
| 0027 | macOS Mavericks floor: clang 3.4 of Xcode 5.1 with libc++, built natively in a Mavericks virtual machine, osxcross not used; latest macOS version open until gate G5 (accepted for the floor; latest macOS open until G5) |
| 0028 | the compute interface parameters without a member (target nailing areas, computed layout name, hatching, polygon shape, algorithm parameters, seed, job items) are stored with the compute parameters; replaces point 6 of 0026 (accepted; storage superseded by 0029) |
| 0029 | the compute parameters are the official entry `compute.json` (full and light profiles), with an official schema; `x-loomora/` reserved for the product; no version bump, no migration (accepted) |
| 0030 | format corrections for spec 004: identifier 4294967295 valid, `next_id` as a 64-bit counter, mesh size, mesh source name in bytes, image source in a full project, name limits in bytes (accepted) |
| 0031 | external libraries of the path computation, extends ADR 0022: the Clipper2 fork with its C++11 port (Boost 1.0), nanoflann v1.9.0 (BSD 2-Clause, C++11) (accepted) |
| 0032 | Triangle for the Delaunay refinement, as a pinned submodule, extends ADR 0022 (accepted) |
| 0033 | amendment of ADR 0028: the compute nails members of `compute.json` (accepted) |
| 0034 | deterministic nail placement: integer micrometres, own generator, no transcendental function (accepted) |
| 0035 | compositions in `compute.json`: kept when incomplete (exception to 0026), result snapshot, `loomora_composition_fit_check`; `LOOMORA_ABI_VERSION` stays 1 (accepted) |
| 0036 | singular-point nails: the `targets` member removed (point 1 of 0028, fixed nailing areas per placement), `edge.black_white_threshold` added (accepted) |
| 0037 | amendment of 0026: `compute_path.mode` follows the image of the composition (`vector` for solid shapes), no image type control on the Compute path page (accepted) |
| 0038 | amendment of 0029 and 0033: optional `offset_mm` member of the `layouts` entries of `compute.json`, no version bump (proposed, pending owner validation) |
| 0039 | amendment of 0026: Compute path transparency layers over the support colour, spool diameter per step, `compute_path.string_diameter_mm` and `compute_path.contrast` not required and ignored when present, no version bump (proposed, pending owner validation) |
| 0040 | amendment of 0039: the transparency of a Compute path job is the spool's opacity, `compute_path.transparency` removed from `compute.json` and from the path request, the job result reports `opacity` (accepted) |
| 0041 | GPU compute with Direct3D 12 and HLSL kernels loaded at run time, the exception to principle I for the kernels (accepted) |
| 0042 | vector mode: Motif placement, optional layout member `motif`, result counts and stop reason 6, format stays 1.0, amends 0037 point 3, 0028 point 2 and spec 006 FR-018 (proposed, pending owner validation) |
| 0043 | motif corner nails: optional nail member `corner` in `nails.json`, never paired by a vector run, amends 0042 point 2 and 0028 (accepted) |
| 0044 | nailing areas shared, image-dependent nails per composition and recomputed on use, one Nails page, amends 0033 points 1 to 3 and 6 and 0035 points 1 and 4, format stays 1.0, files saved before are not converted (accepted) |
| 0045 | path strings drawn as tangents between the effective circles, nails in the preview, thumbnails and real-size drawing, new function `loomora_path_job_segments` (proposed, pending owner validation) |
| 0046 | Strings with their own compute parameters, fixed and anchored nails: compositions become Strings, anchored rules on the image, exclusive nail sources, results store their nails, amends 0029, 0035 points 1, 3 and 6 and 0044 points 1, 3 and 5 (proposed, pending owner validation) |
