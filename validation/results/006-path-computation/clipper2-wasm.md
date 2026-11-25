# Clipper2 C++11 port acceptance: WebAssembly

- Status: pass
- Toolchain: Emscripten emcc 7.0.0, node v26.13.1, WSL Ubuntu-24.04
- Port: fork branch cpp11 at ceece78 (base 884ba82 plus the port commits)
- Command: em++ -std=c++11 -O2 -fexceptions -sNODERAWFS=1 -I CPP/Clipper2Lib/include clipper.engine.cpp clipper.offset.cpp clipper.rectclip.cpp tools/clipper2_dump/dump.cpp -o dump.js; node dump.js <case file>
- Build exit status: 0. Runs: 100 of 100 exit 0.
- Checker (tools/check_clipper2_port.py): 100 PASS, 0 FAIL on rules 1 to 4.
- Note: the first build failed on a missing <iterator> in clipper.core.h, fixed in the fork (ceece78).
- Dumps and run status are kept outside the repository.
