# Clipper2 C++11 port acceptance: Windows 2000 floor (i686)

- Status: pass on the corpus; the Windows 2000 floor is shown at import-table level only (no Windows 2000 run).
- Toolchain: i686-w64-mingw32-g++ 13-win32 (cmake/toolchains/mingw-w64-win2000-i686.cmake flags), -std=c++11 -O2 -static -D_WIN32_WINNT=0x0500
- Port: fork branch cpp11 at ceece78 (base 884ba82 plus the port commits)
- Win2000 compatibility: the Vista and XP names pulled by libstdc++ (GetThreadId, InitializeConditionVariable, SleepConditionVariableCS, WakeConditionVariable, WakeAllConditionVariable) are provided by the project shim ui/legacy/windows-win32/getthreadid_shim.cpp (ADR 0002); the executable imports none of them.
- Build exit status: 0. Runs: 100 of 100 exit 0, on Windows 11 (run natively, not on Windows 2000).
- Checker (tools/check_clipper2_port.py): 100 PASS, 0 FAIL on rules 1 to 4.
