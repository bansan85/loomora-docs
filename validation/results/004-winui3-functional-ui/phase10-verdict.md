# Phase 10 verdict, spec 004 (WinUI 3 functional UI)

- Date: 2026-11-24
- Host: Windows 11 Pro 10.0.26300, x64. No ARM64 host is available, so ARM64 is not run.
- Loomora commit of the verify branch (feat/winui3-functional-ui-phase10-verify): 4c7e2bc
- Status: the ui-full run is incomplete (stopped during lossy-double by the hang guard). Not a passing verdict.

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

Summary: `ui-full: 1 passed, 1 failed` (verify.py exit status 1)

- PASS ui test windows modern large-project 35 checks, 35 passed, 0 skipped (5.6s)
- FAIL ui test windows modern lossy-double: run_ui_tests status 4294967295 (run stopped by the hang guard, see below)

Lossy-double, one line per field. The runner prints its own per-field verdict only when the whole scenario ends, which did not happen. The lines below apply the runner's rule to the field logs: a field passes when a FAIL line that is new compared with the baseline names the field. The scenario fails in each field run by design (the double drops the field, so roundtrip-matrix must fail).

- baseline (no field dropped): ran; 3 FAIL lines of its own (steps 111, 240, 410, the same as the quick run); 510 passed, 3 failed
- manifest.title: PASS (21 new FAIL lines, 6 name the field); 489 passed, 24 failed
- frame.name: PASS (42 new FAIL lines, 1 names the field); 469 passed, 44 failed
- frame.outline.type: PASS (83 new FAIL lines, 1 names the field); 428 passed, 85 failed
- frame.dimensions.width_mm: NOT COMPLETED: stopped at roundtrip-matrix step 499 of 556 (last logged step); no summary, no verdict
- frame.dimensions.height_mm: NOT RUN (stopped before)
- layout.name: NOT RUN (stopped before)
- spool.name: NOT RUN (stopped before)
- spool.diameter_mm: NOT RUN (stopped before)
- spool.available_length_mm: NOT RUN (stopped before)
- image.name: NOT RUN (stopped before)
- image.width_px: NOT RUN (stopped before)
- image.height_px: NOT RUN (stopped before)

## Not verified

- ARM64: no ARM64 host is available.
- The skip path (scenario skipped when the test-double build is missing) on a real headless host.
- A Linux or WSL run (the std check was skipped on this host; the Linux UIs were not run).
- lossy-double: 8 fields not run, and frame.dimensions.width_mm not completed; the ui-full verdict stays open until the whole scenario has run.
- The quick run's roundtrip-matrix failure (3 steps) is not resolved by this run.
