# Feature Specification: Nails wizard (nailing areas, compositions and fills)

> **Note (2026-12-22).** The Nails page of this spec is replaced by the String tab of spec 014 (`specs/014-string-tab/` in the main repository, ADR 0046). The compositions become Strings, and the fills of an image become its anchored rules. The text below is kept as it was.

**Feature Branch**: `feat/nails-wizard` (worktree `../loomora-nails-wizard`, created at implementation time)

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "Implement the Design result of the nails prototype: one Nails page with a wizard replaces Nail layouts, Composition and Compute nails. Files saved before this change may become unreadable."

**Decision record**: ADR 0044 (`docs/implementation/adr/0044-nail-sets-nailing-area-and-composition.md`) holds the rules this spec applies.

## Scope

The three pages Nail layouts, Composition and Compute nails become one Nails page. The page lists the nailing areas and the compositions. A new item opens a wizard of six tabs, in this order: Source, Image, Nailing area, Fill, Options, Generate. The stage of the Composition tab (support, image, nailing area and nails on millimetre rulers) stays on every tab, with the nailing area outline shown as FR-003 says.

Two rules drive the page (ADR 0044):

- A fill that reads only the nailing area (outline, grid) stores its nails in the nailing area. Every composition that uses the nailing area shares them.
- A fill that reads the image (along the contour of the image, density, motif, grid following the contours) is recomputed from its composition when needed. Nothing is stored for it.

**Included**: the wizard and its six tabs, the nailing area (shape, size, offset, minimum distance), the six fills, the availability of each fill by image type, the options of each fill, the refusals with their reasons, the import of nails from a file, the sharing and deletion rules of nailing areas, the reading of the nails by Compute path, the schema and the UI test scenarios of the new page.

**Not included**:

| What | Why |
|---|---|
| Motif engine, its tokens and its parameters | Spec 010 defines them. This spec consumes the Motif placement as spec 010 defines it. |
| Compute path page (fill pattern section, algorithm options) | Behaviour unchanged. Only the source of its nails changes (FR-018). |
| Reading and conversion of files saved before this change | Owner decision (ADR 0044): these files may become unreadable. No migration is provided. |
| Storage of computed image-dependent nails | Rejected in ADR 0044. Measured before release. |
| Legacy, Android, web, Linux, Apple and Windows MAUI UIs | Outside the proof of concept, as in spec 006 and spec 010. |
| Fills on a parametric or geometric image | Not implemented in the project yet. |

**Impact on existing work** (what this change breaks, to be rewritten in the same change):

| Item | Impact |
|---|---|
| `ui/modern/windows-winui3/Prototype/`: `LayoutsPage`, `CompositionPage`, `ComputeNailsPage`, `Navigation.cs`, `ShellWindow.xaml` | Replaced by the Nails page. |
| `tests/ui/scenarios/` (layouts, composition and nails scenarios), `tests/ui/automation-ids.md`, `tools/gen_ui_scenarios.py` | Rewritten for the new page and its automation ids. |
| `core/tests/placement/`, `core/tests/format/`, `tools/gen_field_matrix.py`, `core/tests/format/field_matrix.json` | Updated for the nailing area rules and the image-dependent fills. |
| `.loomora` schema `compute.schema.json` and `tools/check_loomora.py` | Changed by ADR 0044. Old files fail validation. |
| Contracts of spec 005 (`ui-generate-nails.md`) and spec 007 (`ui-composition.md`) | Superseded by this spec. |
| Requirements document §2.2 (functional parity) | Wording of the nail screens. |

## Clarifications

No open question. The rules come from the prototype review and ADR 0044:

- All six fills stay available. The image type limits the fills that cannot apply.
- Nailing areas are shared only for nailing-area-only fills.
- Motif and grid following the contours are image dependent, because the geometry of the solid shape changes their nails.
- Files saved before this change are not converted.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Nailing-area-only nails are shared (Priority: P1)

A person creates a nailing area on a support in the wizard and fills it with an outline or a grid. The nails are stored in the nailing area. Another composition on the same support uses the nailing area, and its nails are the nailing area's nails shifted by the nailing area offset.

**Why this priority**: it is the base of the sharing. Without it, every nail set is a copy.

**Independent Test**: a nailing area with a grid fill and an offset is generated. A second composition uses it. The two sets of nails match once the nailing area offset is applied.

**Acceptance Scenarios**:

1. **Given** support A and no image, **When** the person chooses New nailing area, draws a rectangle of 200 by 150 mm, chooses a grid fill, generates the nails, **Then** the nailing area stores its nails and the composition refers to the nailing area.
2. **Given** a nailing area stored with nails and an offset of 10 mm on x, **When** a second composition on the same support uses it, **Then** its nails are the stored nails shifted by 10 mm on x.
3. **Given** a nailing area used by two compositions, **When** the person deletes it, **Then** the deletion is refused and the refusal names both compositions.

### User Story 2 - Image-dependent nails belong to one composition (Priority: P1)

A person chooses a photograph and the density fill. The nails are computed from the composition. Changing the brightness of the image changes the nails, and the nailing area keeps its stored nails.

**Why this priority**: it is the case the prototype was built for, and it is where the storage rule matters most.

**Independent Test**: a photograph with a density fill is computed, the brightness is changed, and the computed nails change while the nailing area does not.

**Acceptance Scenarios**:

1. **Given** a photograph and the density fill, **When** the brightness changes, **Then** the nails of the composition change and no nail is written to the nailing area.
2. **Given** the same image, settings and seed, **When** the nails are computed twice, **Then** the two sets are identical.
3. **Given** a saved composition with a density fill, **When** the project file is read, **Then** the file holds the fill settings and no list of nails for that fill.

### User Story 3 - The fills follow the image type (Priority: P1)

A person chooses the image type on the Images page. The Nails page offers only the fills that apply to that type.

**Why this priority**: a fill offered for a wrong image type gives a refusal later, which is confusing.

**Acceptance Scenarios**:

1. **Given** a photograph, **When** the fill list is shown, **Then** motif and grid following the contours are disabled, with the reason "the image is not solid shapes".
2. **Given** solid shapes, **When** the fill list is shown, **Then** every fill but density is enabled.
3. **Given** no image, **When** the fill list is shown, **Then** only outline and grid are enabled.
4. **Given** solid shapes with the motif fill chosen, **When** the image is changed to a photograph, **Then** the fill goes back to outline and the page says so.

### User Story 4 - Refusals come with their reason (Priority: P2)

A person enters a value that cannot be computed. The page refuses it before the run and shows the reason beside the Generate button.

**Acceptance Scenarios**:

1. **Given** a number of nails of 4, **When** the person generates, **Then** the page refuses it with the range 5 to 100,000.
2. **Given** a minimum distance of 0 mm, **When** the person generates, **Then** the page refuses it with the reason.
3. **Given** a motif step outside the range of spec 010, **When** the person generates, **Then** the page refuses it with the reason that spec 010 defines.
4. **Given** a nailing area with no nail inside the shape, **When** the person generates, **Then** the page refuses it with the reason "no nail of the layout lies in the shape".

### User Story 5 - Compute path uses the nails of the composition (Priority: P2)

A person runs Compute path on a composition. For an image-dependent fill, the path uses the nails computed from the composition as they are at that moment. For a nailing-area-only fill, it uses the nails of the nailing area with the nailing area offset.

**Acceptance Scenarios**:

1. **Given** a composition with a density fill, **When** Compute path runs, **Then** the nails it uses are the same as the nails that Generate nails reports for that composition.
2. **Given** a composition with a grid fill, **When** Compute path runs, **Then** the nails it uses are the stored nails of the nailing area shifted by the nailing area offset.

### Edge Cases

- A change of support selects New nailing area (rule in `contracts/nails-page.md`, section 5).
- An image-dependent fill finds no contour in the image: the page refuses it with the reason, and nothing is stored.
- A count larger than the nailing area can hold: the report gives the number placed and the number missing, with the reason. This is the behaviour of spec 005.
- A circle nailing area with a diameter of 0 or less: refused.
- A nailing area deleted while a composition refers to it: refused, as in User Story 1.
- A file written before this change: its validation fails. No conversion is attempted.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Nails page replaces the Nail layouts, Composition and Compute nails pages in the navigation. Those three pages are removed.
- **FR-002**: The wizard has six tabs in this order: Source, Image, Nailing area, Fill, Options, Generate. A tab can be reached with its label. Back and Next move one tab.
- **FR-003**: The stage shows the support and the image as edited on every tab. It draws the outline of the nailing area on the Nailing area tab only, and the nails of the nailing area on the tabs after Source. The offset of a new nailing area can be moved on the stage, by a drag or a keyboard nudge. A stored nailing area is read only in the wizard.
- **FR-004**: The Source tab chooses a support of the project and an image of the project or none. The Nailing area tab chooses a nailing area of that support (a stored nailing area or a new nailing area) from one dropdown: the stored nailing areas, then a separator, then the shapes. The image type comes from the Images page and is read only on the Nails page.
- **FR-005**: A nailing area has a shape (rectangle, circle or a shape from a file), a size in millimetres, an offset x and y in millimetres (ADR 0038) and a minimum distance between nails. A new nailing area is stored by the first Generate nails of its composition.
- **FR-006**: Six fills are defined: outline, grid, motif (hatching or triangulation), along the contour of the image, density, and grid following the contours.
- **FR-007**: The availability of a fill follows the image type: outline and grid are always available; along the contour needs an image; density needs a photograph; motif and grid following the contours need solid shapes. An unavailable fill is disabled and shows its reason.
- **FR-008**: A nailing-area-only fill (outline, grid) stores its nails in the nailing area when the nails are generated. Every composition that uses the nailing area shares them.
- **FR-009**: An image-dependent fill (along the contour of the image, density, motif, grid following the contours) is computed from its composition: the image as edited, the nailing area offset, the fill settings and the seed. Its nails are not written to any stored nailing area.
- **FR-010**: A change to the image or its adjustments changes the image-dependent nails of that composition only. Stored nailing areas cannot change their offset on the Nails page (FR-003), so their nails keep their position relative to the nailing area. New nailing areas get their offset in the wizard, before they are stored (FR-005).
- **FR-011**: The same inputs (image, adjustments, nailing area, nailing area offset, fill, parameters and seed) give the same nails (ADR 0034).
- **FR-012**: The options are the number of nails (5 to 100,000, default 500), the nail diameter, and the minimum distance. Each fill adds only its own parameters: the density method (blue noise, Voronoi halftoning, Poisson disk sampling), the motif pattern and its parameters (spec 010), and the grid spacing for the grid and for the grid following the contours.
- **FR-013**: Generate nails computes the nails and shows a report with the number placed and, when it is lower, the number missing and its reason. For a nailing-area-only fill, the nails are stored in the nailing area. For an image-dependent fill, no nail is stored.
- **FR-014**: Generate nails first saves the composition and its fill settings, then runs the fill. A refused save stops the run and shows its reason. An image-dependent fill stores no list of nails. The title-bar Save writes the `.loomora` file.
- **FR-015**: A composition refers to one nailing area and at most one image. A nailing area can be used by several compositions of the same support.
- **FR-016**: A nailing area used by at least one composition cannot be deleted. The refusal names the compositions that use it.
- **FR-017**: Nails imported from a file (CSV, TSV, JSON, SVG or DXF) create a nailing area with fixed nails. These nails are nailing-area-only and are stored in the nailing area.
- **FR-018**: Compute path uses the nails of the composition as defined by FR-008 and FR-009.
- **FR-019**: Any value or fill that cannot run is refused before the run, and the reason is shown beside the Generate button.
- **FR-020**: Files saved before this change are not converted and are not guaranteed to open (ADR 0044). Their validation reports the rules they break.
- **FR-021**: The `.loomora` schema (`compute.schema.json`) and the check tool (`tools/check_loomora.py`) follow ADR 0044 in the same change.
- **FR-022**: The UI test scenarios, the automation ids and the accessible names of the Nails page replace those of the three removed pages in the same change.

### Key Entities *(include if feature involves data)*

- **Nailing area**: a shape on a support, with its size, its offset, its minimum distance and, when its fill reads only the nailing area, its nails. Shared by the compositions of its support.
- **Composition**: a nailing area, at most one image with its adjustments and the settings of one fill. Its nails are computed for an image-dependent fill.
- **Fill settings**: the fill, its parameters, the number of nails, the nail diameter, the minimum distance and the seed. Stored with the composition.
- **Image**: the existing image of the Images page, with its type (photograph or solid shapes). Not changed by this spec.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A person creates a composition with an image-dependent fill in six steps or fewer, without leaving the page.
- **SC-002**: Every refusal listed in User Story 4 shows its reason beside the control that caused it, in 100% of the cases tested.
- **SC-003**: Two compositions that share a nailing area show the same nailing area nails, shifted by the nailing area offset, in 100% of the cases tested.
- **SC-004**: Changing the brightness of an image changes the nails of its image-dependent compositions only, and no stored nailing area changes.
- **SC-005**: One hundred runs with the same inputs give identical nails.
- **SC-006**: Deleting a nailing area used by a composition is refused in 100% of the cases tested.
- **SC-007**: No saved file holds a list of nails for an image-dependent fill.

## Assumptions

- The owner decisions are those of ADR 0044. The prototype review of 2026-12-10 is their source.
- The motif fill depends on the Motif placement of spec 010, whose record ADR 0042 is still pending owner validation. The motif part of this spec waits for that validation or for a frozen contract from spec 010.
- Tests are written before the code, and they run only when the owner orders it (constitution, principle IV).
- The UI labels are in English, as in the application. The prototype labels are the reference.
- The time of each recomputation is not a blocking constraint for this release. It is measured before release (ADR 0044).
- The image type is set on the Images page (ADR 0037). This spec does not change it.
- The format version stays 1.0, as in ADR 0035 and ADR 0038. Files that break the new rules fail validation.
