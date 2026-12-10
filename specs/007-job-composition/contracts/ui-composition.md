Superseded by spec 011 (ADR 0044) for the nail pages.
# Contract: Composition tab (WinUI 3)

Follows the spec's "Interface direction" (colour tokens, type scale, wide and narrow layouts, copy). This file fixes what the code must expose: sections, states, automation ids and keyboard. Names follow the existing automation ids (`compute.support-combo`, and so on).

## Sections (rail, in order; numbered, FR-039)

| # | Section | Control | Automation id | Enabled when |
|---|---|---|---|---|
| 1 | Nail layout | ComboBox of the nail layouts of the project, with the support of the chosen layout shown; NumberBox x (mm), NumberBox y (mm), step 0.1 (the position (x, y) of the layout, FR-008) | `composition.layout-combo`, `composition.x-box`, `composition.y-box` | always |
| 2 | Image | ComboBox of images | `composition.image-combo` | a nail layout is chosen |
| 2 | Image (geometry) | one row of icon buttons above the rotation slider: rotate left, rotate right (quarter turns), mirror horizontal, mirror vertical; rotation slider; Size slider 5 % to 2000 % (logarithmic, its automation value is the percent); fit; Image x (mm), Image y (mm) | `composition.rotate-left-button`, `composition.rotate-right-button`, `composition.mirror-button`, `composition.mirror-vertical-button`, `composition.rotation-slider`, `composition.zoom-slider`, `composition.fit-combo`, `composition.image-x-box`, `composition.image-y-box` | an image is chosen |
| 3 | Adjustments | brightness, contrast, gamma, blur, threshold, grayscale, invert | `composition.adjust-*` | an image is chosen |
| 4 | Save | name box (starts with "Composition"), Save button | `composition.name-box`, `composition.save-button` | complete (FR-018) |

Step 2 covers the image choice and its geometry; the numbering follows FR-039: nail layout with its position, image, adjustments, save. The tab has no support selector (FR-005).

## Stage (large preview)

- Automation id `composition.stage`. Focusable (Tab order follows the rail, FR-038).
- Draws, in this order: picture (whole, at the Size, no dim and no crop window), rulers in mm, support outline, nails (pins), layout outline (dashed), picture outline and its handles. No board under the picture (FR-037).
- Pointer: drag the layout (drag starts only on a nail or on the layout outline); drag the picture inside the crop; drag the crop edges and corners; wheel zooms by a ratio of 1.05 per notch (logarithmic, FR-013).
- Keyboard: arrows move the focused element by 0.1 mm (layout) or 1 px of the picture; Shift + arrow by 1 mm or 10 px. `+` and `-` zoom by the same ratio of 1.05. Escape cancels a drag in progress.
- Hover shows the nail number and the position of the pointer in mm.

## States and copy (FR-042)

| State | Text |
|---|---|
| No nail layout chosen | "Choose a nail layout to start." |
| No image in the project | "Import an image on the Images page first." |
| Move refused | "Move refused. Nail 14 would leave the support. The layout stays at x 12.0 mm, y −4.5 mm." |
| Typed value not a number | "x must be a number in millimetres. The value stays at 12.0." |
| Name taken | "A composition named "Test" already exists. Choose another name." |
| Saved | "Composition saved" |
| Incomplete (on reopen) | "This composition is missing its image. Choose an image to use it." |
| Edit or delete with results | "Deleting this composition deletes 2 results computed from it. Delete them?" with the buttons "Delete results" and "Cancel" |

Buttons name the action (no "Submit", no "OK" for a deletion).

## Compute nails and Compute path

- The preview of Compute nails is the composition as the Composition tab shows it, on a read-only stage (`nails.preview`): the picture as edited, the support outline and the nails at the offset.
- One selector `composition-selector` (Compute nails: `computenails.composition-combo`; Compute path: `compute.composition-combo`), with a one-line summary in the wording of the edit summary: "Test: Circle 200 mm, layout Ring 200, rotated 90°, crop 200 × 120 px."
- Compute path: the Edit image for this job button (`compute.edit-image-for-this-job-button`) is removed, and the image, support and layout selectors of the job are removed (FR-027).
- Compute nails: the image, support and layout selectors are removed; "Generate nails" is enabled by the backend check of the run (`loomora_placement_validate`), as today.

## Support page (FR-001)

- The default shape of a new support is Rectangle, 200 mm × 200 mm. Zones keep their default circle (FR-002).

## Additional automation ids

- Step 2 (geometry): the quarter-turn and mirror controls are icon buttons on one row above the rotation slider (ids in the table above).
- Step 3 (adjustments): `composition.adjust-brightness-slider`, `composition.adjust-contrast-slider`, `composition.adjust-gamma-slider`, `composition.adjust-blur-slider`, `composition.adjust-threshold-slider`, `composition.adjust-grayscale-check`, `composition.adjust-invert-check`.
- Step 2 (picture position): `composition.image-x-box`, `composition.image-y-box`, labelled "Image x (mm)" and "Image y (mm)", in mm from the centre of the crop frame.
- Stage empty state text: `composition.empty-text`.
- Tab order: the rail comes first (steps 1 to 4 in order), then the stage.
- Composition list and actions: `composition.list`, `composition.status-text`, `composition.rename-button`, `composition.delete-button`.
- Y axis (decided 2026-11-27): the offset keeps the sign of the nails stored in the project file, as the layout editor and the stage draw them (Y down), so no conversion is made. The wording "Y up" of requirements §9.1 is to be corrected when the spec is closed.

## Accessibility floor

- Text contrast of at least 4.5:1 in both themes; focus ring on the stage and every control; each nail announced as "Nail <id>, x <value> mm, y <value> mm"; reduced motion respected (FR-041): the move to the centre is skipped when Windows animation effects are off.
