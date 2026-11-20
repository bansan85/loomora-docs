# ADR 0024: The WinUI 3 interface prototype has no automated tests

- **Status**: accepted (owner decision, 2026-11-20)
- **Date**: 2026-11-20
- **Spike / requirement**: constitution principle IV (tests first), governance rule on deviations; spec `specs/003-winui3-ui-prototype` (in the main repository)

## Context

Spec 003 builds the Modern Windows UI (WinUI 3) as a prototype: every screen and every control of `docs/requirements-specification.md`, with navigation between windows and no real action. Nothing is computed, read, written or sent; the backend is not called. Its purpose is to let the owner review a visual proposal.

Principle IV of the constitution requires tests written before the code, and governance requires an ADR for any deviation from a principle. The planning analysis reported the absence of tests as a critical deviation.

## Decision

- The WinUI 3 prototype of spec 003 has **no automated test**. No test project is added to `ui/modern/windows-winui3/`.
- The acceptance of the prototype is:
  1. a successful build with warnings treated as errors, for x64 and ARM64, and for the .NET 8 and .NET 10 targets;
  2. the manual checks C1 to C19 of `specs/003-winui3-ui-prototype/quickstart.md`, written before the code and run by a person (navigation, actions, windows, keyboard, Narrator, high contrast, text size, themes, colours, language, the probe mode still working).
- The manual checks replace the tests for this prototype only. Principle IV is unchanged for the rest of the project.
- **Limit of the deviation**: this ADR covers spec 003 only. Any later spec that adds logic (calls to the C API, persistence, computation, file access) writes its tests before its code, as principle IV requires.

## Rejected alternatives

- **Automated UI tests** (WinAppDriver, UI Automation): the cost exceeds that of the prototype itself, and such tools cannot judge what Narrator says or whether a contrast ratio is sufficient, which are the criteria that matter here.
- **Amend principle IV now**: it would weaken the rule for the whole project to cover a prototype without behaviour. An amendment, if wanted, is a separate decision of the owner.
- **Write tests for the screens anyway**: a screen without behaviour yields tests that only restate the layout, with no value as proof.

## Consequences

- There is no automated regression check on the prototype. Any change to it must be followed by the manual checks C1 to C19.
- The manual checks are the evidence for this prototype. They are reported as text in the verification report of the branch; no screenshot is stored without the owner's approval (principle V, ADR 0014).
- When the prototype becomes product code (its implementation in later specs), tests come first, and this ADR no longer applies.
- The deviation is recorded in `specs/003-winui3-ui-prototype/plan.md` (principle IV row and Complexity Tracking) with a reference to this record.
