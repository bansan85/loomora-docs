# Clipper2 C++11 port acceptance: ios

Contract: specs/006-path-computation/contracts/clipper2-port-acceptance.md. Toolchain file: cmake/toolchains/ios-xcode5.cmake.

- Toolchain: Xcode 5.1.1 with the iOS SDK. Not present: no macOS host and no xcrun on WSL Ubuntu-24.04.
- Command: not run.
- Exit status: not run.
- Corpus cases checked: 0 of 100; passing: 0.
- Status: not_tested.
- Reason: the iOS toolchain runs only on a Mac with Xcode. No Mac is available, and no VM was used.
