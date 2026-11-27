# ADR 0027: macOS Mavericks floor: clang 3.4 of Xcode 5.1 with libc++, built natively in a virtual machine

- **Status**: refused by the owner on 2026-11-27: the Mavericks floor is out of the scope of spec 006 (accepted on 2026-11-25, then withdrawn; this record stays as history)
- **Date**: 2026-11-25
- **Spike / requirement**: T003 (gate G5), T031, T032, T088 (spec 006) / FR-020, FR-021

## Context

FR-020 asks that the path computation compile on every backend target, and FR-021 that its unit tests run and pass on macOS Mavericks in a virtual machine (spec 006, Clarifications). The floor is the compiler that Mavericks ships: clang 3.4 of Xcode 5.1, with libc++. The backend may use no C++14 or later language feature and no library function absent from that toolchain.

ADR 0020 records that the osxcross route with the 10.6 SDK was never verified: the SDK is distributed only inside old Xcode packages, and there is no such SDK and no osxcross on the host. This floor needs the compiler the target ships, not an SDK. ADR 0019 runs the macOS virtual machines in QEMU/KVM under WSL2, and no image is downloaded without an explicit order from the owner (gate G3).

## Decision

1. **The floor** is clang 3.4 of Xcode 5.1, with libc++, the toolchain shipped with Mavericks.
2. **Native build.** The backend (the path module, the Clipper2 port, the targets `loomora_clipper2` and `loomora`) is built natively in a Mavericks virtual machine with Xcode 5.1. The path unit tests (`ctest -R loomora_path`) run and pass there with the reference vectors of FR-014 (T031, T088). No performance is measured there (FR-021).
3. **osxcross is not used for this floor.** The reason is the one of ADR 0020: the osxcross 10.6 route was never verified (no SDK, no osxcross on the host), and a cross build with a newer clang would not prove the floor, which is about the compiler the target ships. The osxcross route of ADR 0020 is left as recorded there; this record does not use it for the path computation.
4. **Open points, fixed at gate G5.** The latest macOS version run by the owner's virtual machine and its Xcode version are left open: **to be fixed at gate G5**. They are the subject of T032 and T082. Until then the latest-macOS target is `not_tested`, with the reason.

## Rejected alternatives

- **osxcross with the 10.6 SDK**: unverified (ADR 0020), and the SDK is not redistributable and not on the host.
- **osxcross with a 10.9 deployment target**: it uses a newer clang, so it does not prove the floor (research D18).
- **Xcode 26 on the hosted runner with `-mmacosx-version-min`**: a newer clang, compile only, and the runners have no Mavericks system (ADR 0018, ADR 0020).

## Consequences

- The Mavericks virtual machine needs an explicit owner order to download its image (ADR 0019, gate G3). Without it, T030, T031, T032 and T088 wait while the other targets proceed. The Apple licence question stays the owner's decision (2026-11-15).
- The port must compile with clang 3.4 and libc++. A construct that cannot be ported is decided by the owner (FR-023), not removed silently. The constructs still unverified on this toolchain are `<optional>` (included by `clipper.offset.h`), `std::max_align_t` and the clang pragma of the port (research D16); they are checked at T031.
- The Mavericks build and test records go in the port acceptance file of each target (`clipper2-<target>.md`, T026 to T032 and T082). A missing virtual machine is recorded as `not_tested`, with the reason.
- This record declares no fallback.

## Sources

Documents read for the draft (2026-11-25):

- `specs/006-path-computation/spec.md`: Clarifications, FR-020, FR-021
- `specs/006-path-computation/research.md`: D16, D18
- `specs/006-path-computation/plan.md`: Technical Context, Constitution Check (principle IX)
- `specs/006-path-computation/tasks.md`: T003, T004, T031, T032, T082, T088
- ADR 0018, ADR 0019 and ADR 0020 of this folder
