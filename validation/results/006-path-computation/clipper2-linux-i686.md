# Clipper2 C++11 port acceptance: linux-i686

Contract: specs/006-path-computation/contracts/clipper2-port-acceptance.md. Host: WSL Ubuntu-24.04 (gcc -m32, g++-multilib).

- Toolchain: g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0, with -m32.
- Command: g++ -m32 -std=c++11 -O2 -I<port>/include <port>/src/clipper.engine.cpp clipper.offset.cpp clipper.rectclip.cpp tools/clipper2_dump/dump.cpp -o ~/loomora-build/clipper2-target/linux-i686/clipper2_dump; then clipper2_dump <case file> for each of the 100 cases; then python3 tools/check_clipper2_port.py --reference build-spec-006/clipper2-ref --port build-spec-006/clipper2-target/linux-i686.
- Exit status: build 0 (no warnings); dumper 0 for 100 of 100 cases; checker 0.
- Corpus cases checked: 100; passing: 100 (PASS 100, FAIL 0).
- Status: pass.
- Reason for not_tested: not applicable.
- Dumps: /mnt/c/r/build-spec-006/clipper2-target/linux-i686/ (100 .dump files, not committed).
