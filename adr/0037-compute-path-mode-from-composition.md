# ADR 0037: Amendment of ADR 0026, the drawing mode of the Compute path follows the composition's picture

- **Status**: accepted (owner request, 2026-12-01; amends point 1 of ADR 0026)
- **Date**: 2026-12-01
- **Spike / requirement**: spec `specs/006-path-computation` (in the main repository), FR-011, FR-018; spec `specs/007-job-composition` (in the main repository), FR-017, FR-027, FR-028

## Context

ADR 0026 point 1 keeps `compute_path.mode` as the drawing mode of spec 006, `photo` or `vector`, and the Compute path page offers it as a "Picture type" control that the person chooses.

The picture type of an image is already stored for each image, in `images.<id>.adjustments.type` (`solid_shapes` or `photograph`, ADR 0025). ADR 0025 already says that the vector and photographic modes are carried by that member. Spec 007 makes a job take its picture from a composition (FR-027, FR-028), so the picture of a job is known. The control let the mode of a job disagree with the type of its own picture.

## Decision

1. The Compute path page has no picture type control. `compute_path.mode` is `vector` when the picture of the chosen composition has the type `solid_shapes`, and `photo` otherwise (a photograph, or a picture with no type saved). The page sets the mode from the composition each time it saves its parameters.
2. The fill pattern section is shown for `vector`, and the algorithm sections for `photo`.
3. `vector` stays planned (spec 006, FR-018), and the engine refuses it (`core/src/path/request.cpp`). A composition whose picture is `solid_shapes` therefore cannot start a computation yet: the page refuses Start computation and gives the reason "picture type vector". It does not compute such a picture as a photograph, which the page did before this decision for any picture with a saved type.
4. The picture type stays on the Images page, per image (spec 007, FR-017). Changing it changes the mode of each job whose composition uses that picture, at the next save of the job's parameters.

## Rejected alternatives

- **Keep the control and check it against the picture**: the same value would be held in two places, and a rule would be needed to decide which one wins.
- **Keep the photograph for solid-shape pictures until vector patterns are delivered**: the page would compute a picture of solid shapes as a photograph without the person choosing that.

## Consequences

- The engine is unchanged. It still accepts `photo` and `vector` as ADR 0026 defines them, and refuses `vector` until it is delivered.
- The UI contract of spec 006 (`contracts/ui-compute-path.md`) and FR-018 of its spec follow the new behaviour.
- Implementation: branch `feat/compute-path-picture-from-image` in the main repository (tests first, then the page and the icon). The scenario tests `tests/ui/scenarios/compute-path.json` and `tests/ui/scenarios/disabled-features.json` now check that the control is absent. They are written, not run.
