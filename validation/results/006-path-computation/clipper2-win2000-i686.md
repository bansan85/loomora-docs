# Clipper2 C++11 port acceptance: Windows 2000 floor (i686), run in a virtual machine

- Status: pass on the corpus (100 of 100), run on Windows 2000 build 5.0.2195 without service pack, in the VirtualBox VM "Windows 2000". The run covers the port's dumper only; the backend tests (`loomora_tests`) were not run on Windows 2000 (see "Not done").
- Port: fork `bansan85/Clipper2`, branch `cpp11`, commit `3adb5de` (base `884ba82`). The branch is not pushed yet (owner action A-FORK), so the record cites the commit only.
- Corpus: `core/tests/clipper2-corpus/`, 100 case files (75 official, 13 boundary, 12 reference).
- Reference: official Clipper2 at `884ba82`, C++17, g++ 13.3 on Linux (WSL, Ubuntu-24.04). Regenerated, not stored.
- Port dumper: i686-w64-mingw32-g++ 13-win32, `-std=c++11 -O2 -static -D_WIN32_WINNT=0x0500 -DWINVER=0x0500`, with the shim `ui/legacy/windows-win32/getthreadid_shim.cpp` (ADR 0002). Port dumps regenerated, not stored.
- Working copy of the dumper (not committed): `tools/clipper2_dump/dump.cpp` with `ParseInt64` written without `std::strtoll`. `strtoll` links to `_strtoi64`, which the guest's `msvcrt.dll` does not export; the first run was refused by the loader (exit status 128 on every case). The same working copy built the reference and the port, so both dumps come from one source.
- Imports, against the guest's own system DLLs (`check_imports.py --no-allowlist --against`): 101 imports, all exported by the guest's `kernel32.dll` (28 of 28) and `msvcrt.dll` (73 of 73). The Windows 2000 allowlist of `tools/win2000_imports.json` is for `loomora.exe`, not for this helper; the helper's 34 imports outside it were settled by the guest's export tables, not by adding them to the allowlist.
- Run in the guest: the 100 case files and `dump.exe` are copied to `C:\Documents and Settings\name\loomora-clipper2`; a batch file runs each case and writes `dumps\<case>.dump`; it prints `DONE bad=0`. All 100 dumps were copied back, none empty.
- Checker: `python tools/check_clipper2_port.py --reference <reference dumps> --port <port dumps>`: 100 PASS, 0 FAIL (rules 1 to 4).
- Earlier record (`ceece78`, Windows 11 native run, 100 of 100 exit 0): superseded by this run for the port state at `3adb5de`.
- VM: running before and after the run, started on the owner's order on 2026-11-26 (it was powered off). Current snapshot `Claude Firefox 10`, not restored, not changed. Guest Additions 6.1.18 r142142, run level 3.

## Not done

- `loomora_tests` on Windows 2000 is blocked. `third_party/nanoflann` (v1.9.0, header-only, pinned) includes `<mutex>` and uses `std::mutex` and `std::thread` for its parallel tree build. The toolchain's GCC thread model (win32) does not provide `std::condition_variable` (`__gthread_cond_t` is missing), so `admissibility.cpp` does not compile. A decision on the thread model or on the feature for this floor is needed (owner); no fallback has been added.
