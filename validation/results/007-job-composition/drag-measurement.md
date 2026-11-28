# Drag measurement: loomora_composition_fit_check (spec 007)

Contract: specs/007-job-composition, research.md D6 (FR-010, FR-011: the refusal during a move). Task T029, quickstart step 6. Date: 2026-11-27. Text only; no image.

## Question

How long does one containment check take as the layout grows? The Composition tab calls the check on each pointer move while the layout has at most 20,000 nails, and on release above that. The threshold is 20,000 nails.

## Setup

- Function: `loomora_composition_fit_check` (ADR 0035, point 7). One call scans the whole layout and returns the number of nails outside the support. In the square run every call returned 0.
- Layout: nails of 1 mm on a grid inside the support (square run). The circle run is the same measurement (research.md D6), at zero offset.
- Support: 200 mm square; 200 mm circle (the default circle is a polygon of 192 points, `core/src/shape/shape.cpp`).
- Build: Release build of the backend. The square run used clang with -O3. The compiler of the circle run is not stated in research.md (MSVC or clang is not recorded): to be confirmed before this record is relied on.
- Host: Windows 11. CPU and RAM are not recorded in research.md.
- Share of a frame: the median divided by 16 ms.

## Square support

Two runs, values as recorded in research.md (the two runs agree within 1 %).

| Nails | Calls per run | Median per call | Mean per call | Share of a 16 ms frame |
|---|---|---|---|---|
| 200 | 2,000 | 0.010 ms | 0.011 ms | 0.07 % |
| 2,000 | 1,000 | 0.102 ms | 0.103 ms | 0.6 % |
| 20,000 | 300 | 1.017 ms | 1.04 ms | 6 % |

The square support was not measured at 100,000 nails.

## Circular support

Median of 5 calls per count, zero offset.

| Nails | Median per call | Min to max | Share of a 16 ms frame |
|---|---|---|---|
| 200 | 0.017 ms | 0.017 to 0.017 ms | 0.1 % |
| 2,000 | 0.126 ms | 0.126 to 0.134 ms | 0.8 % |
| 20,000 | 1.209 ms | 1.205 to 1.242 ms | 7.6 % |
| 100,000 (format maximum) | 7.08 ms | 6.21 to 13.4 ms | 44 % |

## Threshold

**20,000 nails.** It is the largest count whose circular median stays under 4 ms, a quarter of a 16 ms frame, which leaves a margin for slower machines. At 100,000 nails the median (7.08 ms) is above that margin, so above 20,000 nails the Composition tab calls the check on release only.

## Not measured

- The frame time of the stage during a real 10-second drag. It needs the Composition tab (T031). The check is not the limit of the drag; this record measures the check alone.
- Machines other than the one above.
- The square support at 100,000 nails.

## Notes

- The measurement programs are throwaway and are not committed (research.md, D6).
- The figures measure one backend call. They are not evidence of the tab behaviour.
