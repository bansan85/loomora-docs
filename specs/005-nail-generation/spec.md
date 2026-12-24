# Feature Specification: Nail Generation

**Feature Branch**: `feat/nail-generation` (proposed, not created yet)

**Created**: 2026-11-22

**Status**: Implemented and archived (2026-11-27)

**Input**: User description: "Implement the nail generation algorithm (the "Generate nails" button of spec 004) in spec 005."

## Scope

Spec 004 turned the Windows prototype into a working application, but left the nail positioning algorithm disconnected: the "Generate nails" button of Compute nails is disabled. This feature connects it. The person chooses a support, a nail layout, a placement method and a number of nails; the application computes the nails and stores them in a new nail layout of the same frame. The computed nails then behave like any other nails of the project: they are shown on the Nail positioning page, written by the exports, and offered to the path computation.

**Not in this feature:**

| Where | What stays as it is |
|---|---|
| Compute path | "Start computation" and the path algorithm (including the minimum step between two consecutive nails of §3.4 of the requirements, which is a path rule). |
| Supports | 3D supports (requirements §3.6). |
| Nail positioning | "Augmented reality" (requirements §8.4), still disabled. |

The algorithm flow of each option is described in [graph.md](graph.md). It is a **recommendation, not a binding requirement**: an implementation may order its steps differently, provided the functional requirements and the success criteria are met.

## Clarifications

### Session 2026-11-22

- Q: Which branch does the implementation start from? → A: `master`. `feat/winui3-functional-ui` was merged into `master` on 2026-11-25 (`439eacb`).
- Q: Write the ADR for the determinism of the nail placement (plan open point 2)? → A: yes, ADR 0034 (0025 belongs to spec 004; renumbered 2026-11-25, then 2026-11-27 because 0031 is taken by the path libraries, ADR 0031).
- Q: Own code or external libraries for the placement? → A: prefer an external C++11 library to a reimplementation whenever one is needed; no external library for a minor function.
- Q: What is the "Delaunay triangulation" mesh (US4, FR-011)? → A (superseded by the Q2 answer): option B, the nails are irregular points spread over the support, and their Delaunay triangulation is used to compute the final nail positions. The triangles are an intermediate of the computation: they are never stored or exported.
- Q: How does the triangulation set the final nail positions? → A: option A, Delaunay refinement: a nail is added at the circumcentre of each triangle that is too large or too flat for the local density, until the triangle size follows the density of the image. The final nails are the vertices.
- Q: Which licence does the project use, and which libraries may it depend on? → A: MIT or BSD-3. Libraries under GPL or LGPL are excluded.
- Q: Which library does the Delaunay refinement use, and how is it distributed? → A: Triangle (J. R. Shewchuk), version 1.6 with one change, the 64-bit pointer fix of commit `21a41f8` of the fork `bansan85/triangle`, vendored as a git submodule at `third_party/triangle` (decision D6 of [tasks.md](tasks.md), which replaces the first choice: a download by the build from its author's site, http://www.netlib.org/voronoi/triangle.zip, with a pinned SHA-256 checksum). The project never copies Triangle's source into its repository (owner decision, 2026-11-22). Exception to the licence rule: Triangle is copyrighted and may not be sold or included in commercial products without a licence; the owner accepts it because the software will be free and not used commercially (2026-11-22). Triangle's licence allows free redistribution of the program under two conditions: its copyright notices are kept, and no compensation is received; modified versions are allowed if the changes are clearly marked (see ADR 0032).
- Q: When the refined triangulation holds more nails than requested, what happens? → A: the grid spacing grows in small steps until the count fits, and the report gives the effective spacing (confirmed 2026-11-22).
- Decision (owner, 2026-11-22): the five open points of [graph.md](graph.md) are settled with the recommended values. Initial points of the Delaunay mesh are drawn by Poisson disk; the minimum triangle angle is 20° (to confirm at the spike); no edge is shorter than the grid spacing (FR-011); caps per nailing area in the density placement follow research R7. The spike still decides the name of Triangle's size callback and its error path.
- Decision (owner, 2026-11-22, accepting the analysis): an edge shorter than the grid spacing is never kept; the vertex that creates it is dropped and counted with reason `min_distance`.
- Decision (owner, 2026-11-22, accepting the analysis; numbers as of 2026-11-25): ADR 0034, ADR 0032 and ADR 0033 (amendment of ADR 0028) and the matching schema edit are accepted by the owner before any code (gate T010 of `tasks.md`).
- Decision (2026-11-25, recommendation applied): the minimum distance of a layout is greater than zero, in the placement and in the stored entry (ADR 0033).
- Decision (2026-11-25, recommendation applied): the page holds no rule. Every check is in the backend (`loomora_placement_validate`); the page shows its message and enables Generate nails from its result.
- Decision (owner, 2026-12-25): every placement keeps each nail at least the minimum distance of the layout from the edge of the support. The outer contour gets no exemption, and a nail closer than that is not kept, with reason `min_distance`. See spec 008, Clarifications of 2026-12-25, for the details.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Nails evenly along the outline (Priority: P1)

The person places a set number of nails evenly along the outline of a support, for example 200 nails on a circle, to build the simplest nail layout. This is the base case of the feature: it needs no image.

**Why this priority**: It is the simplest placement, needs no image, and gives a usable nail layout on its own.

**Independent Test**: On a circular support with no exclusion zone, choose "Nails evenly spaced around the outline", 200 nails, then Generate nails. Check the new layout holds 200 nails spaced equally on the circle.

**Acceptance Scenarios**:

1. **Given** a circular support with no exclusion zone, a nail layout with a minimum distance of 5 mm, and a target nailing area whose outline lies at least 5 mm inside the edge of the support, **When** the person generates 200 nails with "Nails evenly spaced around the outline", **Then** a new nail layout of the same frame holds 200 nails, each one two-hundredth of the length of that outline after the previous one, within 0.1 %, each with the diameter of the layout.
2. **Given** a rectangular support, **When** the person generates nails with "Nails evenly spaced around the outline", **Then** the kept nails are spaced equally along the outline of the target nailing area, following its sides and corners, and none lies closer than the minimum distance to the edge of the support.
3. **Given** a support with one exclusion zone and "Inner edges (exclusion zones)" checked, **When** the person generates nails with "Nails evenly spaced around the outline", **Then** nails are placed on the contour of the exclusion zone and on the outer contour, where they lie at least the minimum distance from the edge of the support, and none lies inside the exclusion zone.

---

### User Story 2 - Denser where the image is darker (Priority: P1)

The person places nails inside the support so that dark or detailed areas of the image receive more nails, with one of the three density methods (Blue noise, Voronoi halftoning, Poisson disk sampling) and a density percentage.

**Why this priority**: It is the method that turns an image into a string-art image, and the first image-based placement the person needs.

**Independent Test**: With an image whose left half is black and right half is white, generate 300 nails with "Nails denser where the image is dark", Density 100 %, Interior checked. Count the nails in each half.

**Acceptance Scenarios**:

1. **Given** that image, **When** the person generates 300 nails with Density 100 %, **Then** the dark half receives at least twice as many nails per unit area as the light half.
2. **Given** any density method, **When** the person generates nails, **Then** no two nails are closer than the minimum distance of the layout.
3. **Given** Density 0 %, **When** the person generates nails, **Then** the nails are spread without regard to the image (uniform density over the support).
4. **Given** "Interior" is checked, **When** the nails are generated, **Then** some nails lie inside the support, not only on its contours; with "Interior" unchecked, all nails lie on the outer or inner contours.

---

### User Story 3 - Nails along the strong edges of the image (Priority: P2)

The person places nails on the outline where the image has strong edges, such as a silhouette, so that the outline of the image is rendered with more nails. The edge detector is Canny (with a low and a high threshold) or Sobel.

**Why this priority**: It refines the outline for portraits and silhouettes, but depends on the image placement of User Story 2 being understood first.

**Independent Test**: With an image of a dark disc on a white background and placement "Along the strong edges of the image", generate 200 nails and check where they fall.

**Acceptance Scenarios**:

1. **Given** an image whose strong edges reach the outer contour only on its left side, **When** the person generates 200 nails with "Along the strong edges of the image", **Then** at least twice as many nails lie on the left side of the outline than on the right side.
2. **Given** Canny with low threshold 50 and high threshold 150, **When** the person changes the low threshold above the high threshold, **Then** the application refuses the value and explains why, and generates nothing.
3. **Given** Sobel, **When** the person generates nails, **Then** the thresholds are not used and the result follows the Sobel edges.

---

### User Story 4 - Structured inner mesh (Priority: P3)

The person places nails on a structured mesh inside the support, with a grid spacing in millimetres, using either an adaptive grid (finer where the image has detail) or a Delaunay triangulation.

**Why this priority**: It is an alternative inner structure for openwork supports; the other placements cover the common cases.

**Independent Test**: On a 100 mm square support with no exclusion zone and grid spacing 10 mm, generate the mesh with "Adaptive grid" on a flat image, then check the spacing between nodes.

**Acceptance Scenarios**:

1. **Given** a flat image and grid spacing 10 mm, **When** the person generates the mesh with "Adaptive grid", **Then** neighbouring nails are 10 mm apart within 10 %.
2. **Given** a support with an exclusion zone, **When** the person generates the mesh, **Then** no nail lies inside the exclusion zone.
3. **Given** "Delaunay triangulation" with grid spacing 10 mm and an image whose left half is black, **When** the person generates 300 nails, **Then** the nails are the vertices of a Delaunay triangulation of the support, the triangles are smaller on the dark half, no two nails are closer than 10 mm, and none lies in an exclusion zone.

---

### Edge Cases

- The number of nails requested does not fit at the minimum distance of the layout (for example 200 nails on a 10 mm circle): the application places as many nails as fit, and reports the number placed.
- The support is entirely covered by exclusion zones, or the chosen target nailing areas are empty: nothing is generated and a message says so.
- An image-based placement is chosen and no image is selected in the project: Generate nails is refused with a message naming the missing image.
- The image has no edge at all (flat colour) with the edge placement: no nails are generated from edges, the report says so, and the application does not fill the gap with random nails.
- The image is perfectly uniform with the density placement: the nails are spread evenly and the report says so.
- The minimum distance of the layout is zero or negative: refused, nothing generated.
- The person enters a name for the computed nails that is empty or already used by another nail layout of the same frame: refused, the name must be unique.
- The person stops a computation in progress: no nail layout is created, no partial result is saved.
- The application is closed during a computation: the computation is restarted on the next run, as stated in the requirements (§2 and §10.2); nothing is persisted.
- A very large count (100,000 nails): the window stays responsive and the computation can be stopped.
- An image rotated or cropped on import: the placements use the image as it is adjusted in the project.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The "Generate nails" button of Compute nails MUST be enabled when its inputs are valid, and it MUST be the only control of the page that starts a computation. The button no longer shows the "not connected" reason of spec 004.
- **FR-002**: Before any computation, the application MUST check the inputs and refuse invalid ones with a message naming the field: the number of nails is a whole number from 5 to 100,000; the minimum distance of the layout is greater than zero; the low threshold is not above the high threshold, for both edge detectors; both thresholds are from 0 to 255; the density is from 0 to 100 %; the grid spacing is from 1 to 100 mm; an image-based placement has an image; the computed-nail name is not empty and is unique among the nail layouts of the project.
- **FR-003**: The result MUST be a **new nail layout** of the frame of the chosen layout, named with the value of "Computed nails". The existing nail layouts MUST NOT be modified.
- **FR-004**: Each computed nail MUST have a position in millimetres within the frame of the support, the diameter of the new layout, and a kind: `boundary` for a nail on the outer contour, `exclusion_boundary` for a nail on the contour of an exclusion zone, `interior` for a nail inside the support. Every placement MUST keep each nail at least the minimum distance of the layout from the edge of the support, measured on the support outline before the target nailing area cuts it. The outer contour gets no exemption. A nail closer than that is not kept, with reason `min_distance`. Exclusion contours keep the rule of FR-007.
- **FR-005**: "Nails evenly spaced around the outline" MUST place nails at equal spacing along the outline of the support, following every side and corner of a rectangle and of any other shape, and keep only the nails at least the minimum distance from the edge of the support (FR-004). The exact criterion is the one of SC-001.
- **FR-006**: No two computed nails MUST be closer than the minimum distance of the layout (centre to centre, in millimetres).
- **FR-007**: No computed nail MUST lie inside an exclusion zone. A nail on the contour of an exclusion zone is allowed only when "Inner edges (exclusion zones)" is checked.
- **FR-008**: The application MUST place no more nails than requested. When the nails requested do not fit, it places as many as fit and reports the number placed.
- **FR-009**: "Along the strong edges of the image" MUST detect the edges of the image as adjusted in the project, with the chosen detector (Canny with its two thresholds, or Sobel), and MUST place the nails on the outline, more of them where the strong edges reach the outline, and keep only the nails at least the minimum distance from the edge of the support (FR-004).
- **FR-010**: "Nails denser where the image is dark" MUST spread the nails with the chosen density method (Blue noise, Voronoi halftoning or Poisson disk sampling), so that the local density follows the darkness of the image. Density 0 % means no dependence on the image; 100 % means the strongest dependence (measured by SC-006).
- **FR-011**: "In a structured inner mesh" MUST place the nails inside the support and outside exclusion zones, with the chosen structure and the grid spacing in millimetres:
  - **Adaptive grid**: the nails are the nodes of a square grid of that spacing, refined where the image has detail.
  - **Delaunay triangulation**: the nails are the vertices of a Delaunay triangulation of the support, refined so that the triangles follow the density of the image: they are smaller where the image is darker, so the dark areas receive more nails. No two nails are closer than the grid spacing: a candidate vertex closer than the grid spacing to a nail already kept is dropped and counted with reason `min_distance`. The check is made against the kept nails, not against the edges of the triangulation. The nails are also kept at least the minimum distance of the layout apart, with the same reason. The triangulation is an intermediate of the computation: it is never stored or exported.
- **FR-012**: "Interior" MUST be available only for the density and mesh placements, as on the Compute nails page. The outline and edge placements place their nails on the contours, and keep only those at least the minimum distance from the edge of the support (FR-004). The mesh is an inner structure: "Outer edge" and "Inner edges (exclusion zones)" are disabled for it, with the reason shown.
- **FR-013**: Placements that use randomness MUST use a seed saved with the computation settings of the project. Same image, same settings and same seed MUST give the same nails, to the millimetre.
- **FR-014**: While the computation runs, the window MUST stay responsive, show progress (updated at least every 1,000 attempts, research R10), and let the person stop it. A stopped or failed computation MUST create no nail layout.
- **FR-015**: After a computation, the application MUST report the number of nails requested, the number placed, and the reason when fewer were placed (no room, no edge found, no detail found, or an image with no structure for the density placement).
- **FR-016**: The computed nail layout MUST be saved in the project and reopened with the same nails, and MUST be offered to the Nail positioning page, to the exports of nails and template, and to the path computation like any other nail layout of the frame.
- **FR-017**: The computation parameters (placement, target nailing areas, count, density, edge detector and thresholds, mesh, grid spacing, name, seed) MUST be saved in the project and shown back when the page is reopened.
- **FR-018**: Augmented reality and 3D supports stay disabled as specified in spec 004. Nothing else in the Compute nails page changes behaviour.

### Key Entities *(include if feature involves data)*

- **Mesh**: the structure of FR-011 (adaptive grid or Delaunay triangulation). In the interface, the label "Outer edge" is the outer contour of FR-004.
- **Nail layout**: a set of nails of a frame, with the minimum distance and the diameter that apply to the nails generated for it. Existing entity (spec 002); the computation creates one.
- **Nail**: the record of FR-004 (identifier, position, diameter, kind), with an optional label.
- **Placement request**: the chosen placement, the image, the target nailing areas, the number of nails, the density method and percentage, the edge detector and its thresholds, the mesh structure and grid spacing, the name of the new layout, and the seed.
- **Generation report**: the number requested, the number placed, and the reason when fewer were placed.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On a circular support with no exclusion zone and a target nailing area whose outline lies at least the minimum distance inside the edge of the support, 200 nails placed "Nails evenly spaced around the outline" are each one two-hundredth of the outline length after the previous one, within 0.1 %.
- **SC-002**: Across the acceptance test set of all placements, 0 pairs of nails are closer than the layout's minimum distance and 0 nails lie inside an exclusion zone.
- **SC-003**: Generating twice with the same image, settings and seed gives the same nail coordinates in 100 % of the test runs.
- **SC-004**: 200 nails on a 1,000 × 1,000 pixel image are generated in 5 seconds or less on the reference test bench of the requirements (Windows 11 x64, §15.1.2).
- **SC-005**: A computation of 100,000 nails keeps the window responsive (no freeze longer than 1 second), and it can be stopped within 1 second with no nail layout created.
  Exception (2026-11-27, owner-approved): the Delaunay mode stops within 1.5 s, not 1 s. Its refinement is one call to Triangle, which cannot be interrupted, so the stop is checked between calls. The benchmark (100,000 nails, GCC, WSL2 on a loaded host) measured 1.507 s for Delaunay and 0.008 to 0.115 s for the other six modes. A measurement on an idle host is still to be done.
- **SC-006**: With Density 100 %, the dark half of the test image receives at least twice the nails per unit area of the light half.
- **SC-007**: With "Along the strong edges of the image", the side of the outline where the strong edges are receives at least twice the nails of the opposite side.
- **SC-008**: With "Adaptive grid" on a flat image and 10 mm spacing, neighbouring nails are 10 mm apart within 10 %.
- **SC-009**: A computed layout saved and reopened keeps every nail and every parameter; its nail count in the nail export equals the count reported.
- **SC-010**: In every invalid case listed in FR-002, the application refuses before computing and nothing is created.

## Assumptions

- The count range is 5 to 100,000 nails, as on the Compute nails page (FR-020 of spec 004). The requirements' standard range of 100 to 500 is a typical value, not a limit.
- The minimum distance and the diameter are read from the chosen nail layout's parameters (spec 004 `layouts` entry of `compute.json`, `min_distance_mm` and `nail_diameter_mm`); the new layout receives copies of them.
- Positions use the frame's convention (spec 002 FR-015): millimetres, origin at the centre of the frame's bounding box, X to the right, Y up. The image covers the frame's bounding box, its top row at +height/2.
- The computed nails go into a **new** nail layout, so that hand-placed or imported nails are never overwritten. The name in "Computed nails" names this new layout.
- "Interior" is offered only for density and mesh, and the edge placement stays on the outline, with each nail at least the minimum distance from the edge of the support (FR-004), as the Compute nails page already states.
- The image used is the one adjusted in the project (cropped and rotated on import, spec 004), not the original file.
- Only 2D supports are handled. 3D supports and their nails (requirements §3.6) are not part of this feature.
- The minimum step between two consecutive nails of the path (requirements §3.4) is a rule of the path computation and is not checked here.
- The random seed is fixed for each project unless the person changes it in a later version; it is saved so that results can be reproduced.
- Nothing is persisted during a computation (requirements §2): an interrupted computation is restarted.
- The results of this feature are used by the path computation of a later spec; this feature does not compute paths.
- The Delaunay triangulation of FR-011 is an intermediate of the nail computation. Its triangles are not stored in the project, not exported and not shown.
- When the refined triangulation holds more nails than requested, the grid spacing grows in small steps until the count fits (FR-008); the report gives the effective spacing. Confirmed by the owner (Clarifications, 2026-11-22).
- For the Delaunay mesh, the grid spacing is the minimum distance between two kept nails, checked against the kept nails and not against the edges of the triangulation (FR-011). This reading is my design choice, not yet confirmed by the owner.
- The software is free and not used commercially (owner, 2026-11-22). This is the basis of the Triangle exception recorded in Clarifications.
- The algorithm flow of each option, in [graph.md](graph.md), is a recommendation and not a binding requirement (owner, 2026-11-22).
- Sections 3 to 6 of graph.md (outline, edges, density, adaptive grid) need no external library: all their code is in the backend. Only the Delaunay mesh (section 7) uses Triangle.
