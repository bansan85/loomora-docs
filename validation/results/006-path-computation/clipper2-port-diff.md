# Clipper2 C++11 port: diff against the base (T022c)

Spec 006 (path computation), task T022c: record of the diff between the upstream Clipper2 sources and the C++11 port.

| Item | Value |
|---|---|
| Upstream base commit | `884ba82` |
| Port head | `3adb5de` |
| Branch of the fork | `cpp11` (fork of Clipper2) |
| Commits in the port (`884ba82..3adb5de`) | 10 |
| Date of the record | 2026-11-27 |

Each change of the port is a commit with its reason in the commit message (T022a to T022c).

Acceptance: the port is accepted by the port tests, T016 (`tools/check_clipper2_port.py`, the four comparison rules of `contracts/clipper2-port-acceptance.md`, run on the host). This record does not repeat that result; it only records the diff.

## Diff stat

Command: `git diff --stat 884ba82 3adb5de`

```
 CPP/Clipper2Lib/include/clipper2/clipper.core.h   | 78 +++++++++++++----------
 CPP/Clipper2Lib/include/clipper2/clipper.engine.h | 13 ++--
 CPP/Clipper2Lib/include/clipper2/clipper.h        | 10 +--
 CPP/Clipper2Lib/include/clipper2/clipper.offset.h |  1 -
 CPP/Clipper2Lib/src/clipper.engine.cpp            | 14 ++--
 CPP/Clipper2Lib/src/clipper.offset.cpp            | 10 +--
 CPP/Clipper2Lib/src/clipper.rectclip.cpp          |  6 +-
 7 files changed, 75 insertions(+), 57 deletions(-)
```

## Changed upstream files

| File | Changed lines |
|---|---|
| `CPP/Clipper2Lib/include/clipper2/clipper.core.h` | 78 |
| `CPP/Clipper2Lib/include/clipper2/clipper.engine.h` | 13 |
| `CPP/Clipper2Lib/include/clipper2/clipper.h` | 10 |
| `CPP/Clipper2Lib/include/clipper2/clipper.offset.h` | 1 |
| `CPP/Clipper2Lib/src/clipper.engine.cpp` | 14 |
| `CPP/Clipper2Lib/src/clipper.offset.cpp` | 10 |
| `CPP/Clipper2Lib/src/clipper.rectclip.cpp` | 6 |

Total: 7 files, 75 insertions and 57 deletions.
