# Clipper2 C++11 port acceptance: macos-mavericks

Contract: specs/006-path-computation/contracts/clipper2-port-acceptance.md. Toolchain file: none specific to Mavericks; the osxcross file in the repository is cmake/toolchains/osxcross-macos10.6.cmake (Snow Leopard floor).

- Toolchain: none present. No osxcross (/opt/osxcross absent) and no macOS SDK on WSL Ubuntu-24.04.
- Command: not run.
- Exit status: not run.
- Corpus cases checked: 0 of 100; passing: 0.
- Status: not_tested.
- Reason: no macOS SDK and no Mac. The VirtualBox macOS VM (OSXMavericks) does not run on this host, because Hyper-V is enabled. Gate G3 is open.
