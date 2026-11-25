# Clipper2 C++11 port acceptance: win-x64

Contract: specs/006-path-computation/contracts/clipper2-port-acceptance.md. Host: WSL Ubuntu-24.04 for the build, Windows 11 for the run.

- Toolchain: x86_64-w64-mingw32-g++ (GCC) 13-win32.
- Command: x86_64-w64-mingw32-g++ -std=c++11 -O2 -static-libgcc -static-libstdc++ -I<port>/include <port>/src/clipper.engine.cpp clipper.offset.cpp clipper.rectclip.cpp tools/clipper2_dump/dump.cpp -o clipper2_dump.exe -static; then clipper2_dump.exe <case file, Windows path> for each of the 100 cases; then check_clipper2_port.py on the dumps.
- Exit status: build 0 (no warnings); dumper 0 for 100 of 100 cases; checker 0.
- Corpus cases checked: 100; passing: 100 (PASS 100, FAIL 0).
- Status: pass.
- Reason for not_tested: not applicable.
- Deviation: the planned run through WSL interop was blocked on this host. Every Windows process started from WSL failed with "UtilAcceptVsock: accept4 failed 110" (exit 1, even cmd.exe), so the interop run gave 100 of 100 failures. The same binary was then run natively from Git Bash on the same Windows host, with Windows paths for the case files and dumps. The run was repeated on the corpus in full and the dumps were checked.
- Dumps: /mnt/c/r/build-spec-006/clipper2-target/win-x64/ (100 .dump files, not committed).
