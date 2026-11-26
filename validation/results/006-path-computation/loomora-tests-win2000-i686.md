# Backend path tests on Windows 2000 (i686): loomora_tests

- Status: pass for the path tests (`[path]` tag, 73 test cases, 86714 assertions, all passed) in the Windows 2000 guest. The other tests of loomora_tests were not run in the guest.
- Spec: 006 (path computation), decision A (posix thread model on Windows 2000).
- Code: branch `feat/spec-006-win2000-finish` of the main repository, commit `b4aa74a` (fix: define _strtoll and _strtoull in the shim). Not merged.
- Shim: `ui/legacy/windows-win32/getthreadid_shim.cpp` (ADR 0002 technique), fallback `win2000-posix-names-shim` in `validation/fallbacks.json`.

## Target and toolchain

- Target: `loomora_tests`, Windows 2000 SP4 floor, i686, built with `cmake/toolchains/mingw-w64-win2000-i686.cmake` (`LOOMORA_TARGET_WIN2000`, `_WIN32_WINNT=0x0500`, static libstdc++ and libgcc).
- Thread model: posix (`LOOMORA_MINGW_THREADS=posix`, default), packages `i686-w64-mingw32-g++-posix` and `-gcc-posix`, GCC 13 of Ubuntu 24.04 in WSL, build directory under `$HOME` (`~/loomora-build/w2k006-tests`). The vectors path compiled into the test executable is the guest path `C:\Documents and Settings\name\loomora-tests\vectors-006.json` (set in the build copy only, not committed).
- Executable: 11925169 bytes.

## Names shimmed (import table of the executable)

- Kernel32: `GetTickCount64`, `AddVectoredExceptionHandler`, `RemoveVectoredExceptionHandler`. Not imported any more (the shim defines the import entries).
- Msvcrt: `_strtoll` and `_strtoull`, which the posix runtime (libmsvcrt member `libmsvcrt_defs01203.o`, `libmsvcrt_defs01198.o`) and libmingwex (`mingw_vfscanf.o`) call. The shim defines them, so the members are no longer taken, and the import of `_strtoi64` and `_strtoui64` (names of msvcrt.dll from a later version) is gone. `objdump -p` lists no strtoi, strtoui, GetTickCount64, AddVectoredExceptionHandler, RemoveVectoredExceptionHandler or GetThreadId entry.

## Import check

- Command: `python3 tools/check_imports.py loomora_tests.exe --objdump i686-w64-mingw32-objdump --no-allowlist --against <guest DLLs>` (guest DLLs: kernel32.dll, msvcrt.dll, user32.dll, gdi32.dll from the Windows 2000 guest).
- Result: exit status 0, 192 imports checked (kernel32.dll 95, msvcrt.dll 97), 0 not exported. The allowlist `tools/win2000_imports.json` was not changed.

## Guest run

- VM: "Windows 2000" (VirtualBox), already running, left running. Its snapshots were not touched; no VM was started, stopped, snapshotted or restored.
- Folder: `C:\Documents and Settings\name\loomora-tests` (executable, vectors-006.json, path-out.txt).
- Command in the guest: `loomora_tests.exe "[path]" > path-out.txt 2>&1` through a batch file run by `VBoxManage guestcontrol run`, exit status of the batch 0.
- Result (final run): `All tests passed (86714 assertions in 73 test cases)`.
- Earlier run of the same executable path (before the vectors path was corrected in the build copy): 72 of 73 test cases passed, 1 failed (`path greedy: the reference vectors, step by step`, `test_greedy_vectors.cpp:299`, the vectors file was not found). The cause was the escaping of the compiled-in path in the build copy (backslashes lost), not the code under test. The test passed when the path was correct.
- Cleanup: the folder, the helper batch files `run-path.bat` and `clean-path.bat` in `C:\Documents and Settings\name` were removed, and their absence was checked in the guest.

## Not done

- Other tests of loomora_tests (ctest battery, other filters) were not run in the guest.
- The other Windows 2000 executables (loomora_selftest, loomora_format_selftest, format tests) were not built or checked here.
- The vectors path in the build copy is not the one of the repository (the repository keeps the relative path `core/tests/vectors-006.json` for the host build).
