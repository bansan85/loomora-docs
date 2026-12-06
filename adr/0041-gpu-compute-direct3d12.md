# ADR 0041: GPU compute with Direct3D 12, HLSL kernels loaded at run time

- **Status**: accepted (owner decisions, 2026-12-06)
- **Date**: 2026-12-06
- **Spike / requirement**: spec `specs/009-gpu-path-computation` (in the main repository), research D1, D8 and D13, FR-001 to FR-017. Requirements §2.3 and §2.4

## Context

The path computation of spec 006 runs on the CPU only. The Engine choice of the Compute path page offers "GPU", disabled. A run of the reference project takes about 49 s on the CPU (`validation/results/006-path-computation/bench-sc001.md`).

Requirements §2.4 asks for two interchangeable engines, a CPU engine and a GPU engine with compute shaders. The requirement names wgpu and WGSL. Those names are historic (reading note of the requirements): wgpu is a Rust library, and the backend is C++11 (constitution I).

The Windows Modern UI is a WinUI 3 application. It runs on Windows 10 (version 1809 or later) and on Windows 11 only. The GPU engine therefore has to exist on those two systems only.

## Decision

1. **API.** The GPU engine uses Direct3D 12 only, with compute shaders at feature level 11_0 or higher. There is no Direct3D 11 back end.
2. **Kernels.** The kernels are HLSL compute shaders. They are embedded in the library as text and compiled at the first use of the engine with `D3DCompile` (target `cs_5_1`, flag `D3DCOMPILE_IEEE_STRICTNESS`). The build machine needs no shader compiler, and no compiled shader is committed.
3. **Loading.** `d3d12.dll`, `dxgi.dll` and `d3dcompiler_47.dll` are loaded at run time with `LoadLibraryExW` and the flag `LOAD_LIBRARY_SEARCH_SYSTEM32`. Their functions are then looked up with `GetProcAddress`. Only the system folder is searched, so a DLL of the same name placed next to the executable is never loaded (security rule, project guidelines §9). The library has no link-time dependency on these DLLs.
4. **Dependencies.** No third-party library is added. The three DLLs belong to Windows. The build needs only the Windows SDK headers `d3d12.h`, `dxgi1_6.h` and `d3dcompiler.h`. ADR 0022 is not extended.
5. **Other graphics cards.** A graphics card whose driver has no Direct3D 12 at feature level 11_0, or where a step of the capability report fails, uses the CPU engine. The CPU engine is the fallback `gpu-engine` of `validation/fallbacks.json`.
6. **Exception to principle I.** Principle I (single backend in C++11) applies to the backend. The HLSL kernels implement the greedy line search a second time, on the GPU. They are the documented exception, decided by the owner on 2026-12-06. The C++ code stays the reference and the oracle of the tests. The constitution is not amended.
7. **C API.** The GPU additions to the C API are additive. `LOOMORA_ABI_VERSION` stays 1 (FR-016, ADR 0023).

## Rejected alternatives

- **Direct3D 11 compute**: no machine that the application supports needs it (owner decision).
- **Vulkan compute**: needs a loader and a driver that are not guaranteed on Windows ARM64.
- **OpenCL**: not installed by default on Windows.
- **wgpu and Dawn**: wgpu is a Rust library, and the backend has no Rust. Dawn is C++17 and very large.
- **CUDA**: one graphics card vendor only. It is planned as a separate engine after this feature (research D1).
- **Shader model 6 with DXC**: 64-bit integers and wave operations are optional hardware and need another compiler. Shader model 5.1 is used, and the 64-bit arithmetic is emulated in HLSL.
- **CPU-only speed-up (threads, SIMD)**: keeps one implementation and needs no exception to principle I, but it does not use the GPU, which the owner asked for.

## Consequences

- **Fallback.** The fallback `gpu-engine` is declared in `validation/fallbacks.json` with the macro `LOOMORA_HAS_GPU_ENGINE`. It is compile-time on every platform of `validation/platforms/` except `windows-11-x64` and `windows-arm64`. On those two it is a run-time check: the capability report decides whether the GPU is usable (research D8).
- **Results.** The whole iterative loop runs on the GPU, geometry included (owner decision, 2026-12-06). The GPU results may differ from the CPU results, and they are reviewed after the run. The CPU engine stays the reference.
- **Scope.** Requirements §2.3 lists the GPU engine as not available on the other platforms. Requirements §2.4 records the owner decisions. The wgpu and WGSL back end of §2.4 is not built by this feature.
- **Types.** Direct3D types appear only in `.cpp` files. The engine hides its Direct3D device behind a pimpl, so no header of the backend includes a Direct3D header.
- **Later platforms.** Metal, Vulkan, WebGPU and CUDA are separate features. They plug in behind the `LineSearch` interface, which this record does not decide.
- **Not verified by this record.** The engine itself (its code and tests are written in later tasks of spec 009), any run on ARM64 (FR-013), any graphics card other than the one of the development machine, and any run on Windows 10 1809.

## Open point

The threshold of "Auto" (research D8) waits for the measurements of spike S-G1. The records go to `validation/results/009-gpu-path-computation/`.

## Sources

Documents read for the record (2026-12-06):

- `specs/009-gpu-path-computation/research.md`: D1, D4, D5, D8, D13
- `specs/009-gpu-path-computation/plan.md`: Technical Context, Constitution Check, Complexity Tracking
- `specs/009-gpu-path-computation/spec.md`: FR-001 to FR-017
- `specs/009-gpu-path-computation/tasks.md`: T002
- `.specify/memory/constitution.md`: principles I to III
- `validation/results/006-path-computation/bench-sc001.md`: the CPU time of the reference project
