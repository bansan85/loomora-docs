# Phase 10 verdict, spec 004 (WinUI 3 functional UI)

- Date: 2026-11-24
- Host: Windows 11 Pro 10.0.26300, x64. No ARM64 host is available, so ARM64 is not run.
- Loomora commit of the verify branch (feat/winui3-functional-ui-phase10-verify): 3caa4ae (`feat: print lossy-double progress per field`, on top of 4c7e2bc). It only prints the lossy-double progress live; no scenario, expectation or app code changed.
- Status: the ui-full run ended normally (the hang guard did not fire). lossy-double passed in full; large-project failed once on a timing check, so ui-full is not green.

## Quick run (tools/verify.py quick)

Summary: `quick: 17 passed, 1 failed, 1 skipped`

- PASS build core + loomora.exe
- PASS ctest 3/3
- PASS format-files (basic, empty, escape40, multi, multi-light, one pass)
- PASS readonly
- PASS run_vectors windows legacy 15/15
- PASS run_vectors windows modern 15/15
- PASS cli validate 3345 corpus files, 35 option rows
- PASS ui project windows legacy 39/39
- PASS corpus+validator 3345 files, 34850 assertions
- PASS field matrix 145 test cases, 4 failed as expected
- SKIP std: no g++ on this host (run quick in WSL)
- PASS ui-logic 13 UI(s), no greeting built in a UI
- PASS records
- PASS diff_verdicts
- PASS run_vectors_selftest
- PASS ui double ok (the shipped zip holds no test double)
- PASS ui test windows modern a11y-names 85/85
- PASS ui test windows modern usual-project-timing 25/25
- FAIL ui test windows modern roundtrip-matrix: 3 failed: step 111 (image.source); step 240 (frame.outline.params.shape, frame.outline.polyline, frame.outline.params.outer_diameter_mm); step 410 (spools.spools[3].domain)

The three roundtrip-matrix steps also fail in the lossy-double baseline (no field dropped), so the failure is not caused by the test double.

## ui-full run (tools/verify.py ui-full)

Summary: `ui-full: 1 passed, 1 failed` (verify.py exit status 1); lossy-double took 3506.9 s.

- FAIL ui test windows modern large-project: 35 checks, 34 passed, 1 failed: step 36-heartbeat, expected the UI thread blocked at most 1000 ms, read 1234 ms. Every other check passed, including timer.open 999 ms, timer.first-edit 2322 ms, timer.save 983 ms. The earlier ui-full run passed this scenario (35/35), so the check is timing-sensitive on this host; it was not re-run and not changed.
- PASS ui test windows modern lossy-double: 13 check lines passed (baseline and 12 fields).

Lossy-double, one line per field (a field passes when a FAIL line that is new compared with the baseline names it):

- baseline (no field dropped): PASS, 3 FAIL lines of its own (steps 111, 240, 410, the same as the quick run)
- manifest.title: PASS (21 new FAIL lines, step 14 names it)
- frame.name: PASS (42 new FAIL lines, step 240)
- frame.outline.type: PASS (83 new FAIL lines, step 240)
- frame.dimensions.width_mm: PASS (78 new FAIL lines, step 240)
- frame.dimensions.height_mm: PASS (78 new FAIL lines, step 240)
- layout.name: PASS (42 new FAIL lines, step 319)
- spool.name: PASS (39 new FAIL lines, step 410)
- spool.diameter_mm: PASS (81 new FAIL lines, step 410)
- spool.available_length_mm: PASS (5 new FAIL lines, step 410)
- image.name: PASS (2 new FAIL lines, step 110, check-image-fields)
- image.width_px: PASS (80 new FAIL lines, step 110)
- image.height_px: PASS (80 new FAIL lines, step 110)

## Not verified

- ARM64: no ARM64 host is available.
- The skip path (scenario skipped when the test-double build is missing) on a real headless host.
- A Linux or WSL run (the std check was skipped on this host; the Linux UIs were not run).
- The large-project heartbeat check (1000 ms) was not repeated after its one failure at 1234 ms, so whether it is a flake or a regression is open.
- The quick run's roundtrip-matrix failure (steps 111, 240, 410) is not resolved by this run.

## large-project repeated (three runs, one after another)

Command: `python tools/run_ui_tests.py --timeout 1800 large-project` from the verify worktree, run three times strictly in sequence. Before run 1, no process of the worktree or of a build was running (a VS Code C# build host and two idle watcher loops were running; none drives the desktop). The duration is the wall time measured by the wrapper, not a value printed by the runner.

- Run 1: `summary: 35 checks, 34 passed, 1 failed, 0 skipped`; 36-heartbeat FAIL, read 1371 ms (limit 1000 ms); duration 7 s; exit status 1.
- Run 2: `summary: 35 checks, 35 passed, 0 failed, 0 skipped`; 36-heartbeat PASS, longest gap 358 ms; duration 6 s; exit status 0.
- Run 3: `summary: 35 checks, 35 passed, 0 failed, 0 skipped`; 36-heartbeat PASS, longest gap 296 ms; duration 6 s; exit status 0.

The hang guard did not fire. In the three runs, the timer checks all passed (timer.open 934 to 968 ms; timer.first-edit 822 to 1461 ms; timer.save 991 to 1254 ms). The runs lasted 6 to 7 s each, far shorter than the about 6 minutes expected for this scenario. No machine load was measured, so the busy-machine case is not established by these runs. Over the five runs known on this host (the earlier ui-full pass, the last ui-full fail, and runs 1 to 3), the heartbeat check failed twice.

## Final run on feat (2026-11-24, loomora commit 8450f29, x64)

- `verify.py quick`: 6 passed, 0 failed (75 s).
- `verify.py all`: 19 passed, 0 failed, 1 skipped (`std`: no g++ on the host), 397 s.
- UI scenarios, one run each: settings 56/56, unsaved 94/94, open-valid 452/452, open-invalid 750/750, open-errors 68/68, validate-file 68/68, file-activation 64/64, 3d-preserved 84/84, exports-content 39/39, export-profiles 156/156, atomic-save 45/45, disabled-features 82/121 (39 failures: Compute pages, tasks T086 and T087), dependents 374/374, workshop-progress 1250/1250, a11y-names 85/85, roundtrip-matrix 514/514. fallbacks not run (its fixture is not generated).
- `ui-full`: `lossy-double` PASS (baseline plus 12 fields, 13 PASS lines, 0 FAIL, 3532.8 s). `large-project` PASS when run alone (35/35, longest UI-thread gap 297 ms in step 19, limit 1000 ms). In the `ui-full` run itself large-project was skipped: the verify step does not build the regular WinUI executable (tracked as a tooling fix).
- ARM64: not run, no ARM64 host is available.
