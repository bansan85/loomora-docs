# Contract: WinUI 3 interface of the Support, Images and String tabs (spec 014)

**Scope**: the tabs and sub-tabs, their main controls with automation ids, and the core call behind each. The UI holds no rule of placement, exclusivity, deletion, default lines and length, or fill reset (constitution II, spec FR-031). The rules come from the core ([c-api.md](c-api.md)). Every id below goes into `tests/ui/automation-ids.md`. The ids of the Nails section (`nails.`) and of the Compute path section (`compute.`) are deleted in the same change, and the controls they named move here with new ids.

**Replaces**: spec 012 contract `contracts/nails-page.md` and the Compute path section of `tests/ui/automation-ids.md`.

## 1. Navigation

| Control | Automation id | Rule |
|---|---|---|
| NavigationViewItem "String" (tag `string`, under Computation) | `shell.nav-string` | Replaces `shell.nav-nails` and `shell.nav-compute` |

The first-run flow opens the String list after the first spool (`FirstRunFlow.SectionAfter`, `Prototype/Navigation.cs:45-57`). Every editor below is an `IEditorTab`: a navigation change saves it, and a sub-tab change inside it saves nothing.

## 2. Support tab: sub-tabs

| Control | Automation id | Rule |
|---|---|---|
| SelectorBar | `supports.subtabs` | Shape, then Fixed nails |
| SelectorBarItem Shape | `supports.tab-shape` | Today's editor controls, unchanged ids, with the stage `supports.stage` in place of the preview `supports.support-preview-canvas`. There is no Next or Finish button: a value is stored when its field loses focus or Enter is pressed, a new support is added when its tile is clicked in the picker, and the Fixed nails sub-tab (`supports.tab-fixed-nails`) stores the changes and opens Fixed nails. The page title (`shell.page-title-button`) returns to the list. Shape and Fixed nails share that one stage and its layout: the rail of fields beside it or under it on a narrow page. Shape draws the support alone, Fixed nails adds the nailing area and the nails of the chosen set |
| SelectorBarItem Fixed nails | `supports.tab-fixed-nails` | Opening it on a new support saves the support first (spec FR-004) |
| Fixed nail set dropdown, + and − | `supports.fixed-set-combo`, `supports.fixed-add-set-button`, `supports.fixed-remove-set-button` | The layouts of the support, then New fixed nail set while a new set is made. Disabled and empty when the support has no set: + is then the main action, and no field is shown until it starts a set. The dropdown is enabled while it lists a set, and + lists the new set at once. The name is typed in the dropdown itself (`supports.fixed-set-combo`), which is editable while a set is shown: Enter or the loss of focus stores it. A new set is named by its description (kind, size and offset in mm, for example Circle 70 mm at X -55 Y 0) until a name is typed, and the description follows the shape. + starts a new set, − deletes the chosen set and runs the dependents dialog (section 5) |
| Name | `supports.fixed-set-combo` (text) | Unique in the project. A blank name falls back to the description |
| Blocks of the fields of a set | `supports.fixed-layout-block`, `supports.fixed-size-block`, `supports.fixed-nails-block` | Three expanders, one open at a time, the first open when a set is chosen: Layout (Shape, Fill, Placement, Combine with outline), Size and position (Grid spacing, the shape panel, X and Y), Nails (Maximum number of nails, Diameter, Minimum distance). A field of a closed block is not shown |
| Nailing area ComboBox | `supports.fixed-area-combo` | The eleven shapes, CSV disabled with its reason. Each item has the id `supports.fixed-shape-<shape>`, the shape name with `_` written as `-` (`supports.fixed-shape-free` for CSV coordinates) |
| Shape panel, size, details, offset fields | `supports.fixed-area-shape-panel`, `supports.fixed-area-<field>` | As the shape panel of the Nailing area tab of spec 012, with the prefix `supports.fixed-area-`. `<field>` is each of its fields. The pointer sets them too on the stage of an editable set: a press inside the box of the nailing area moves it, and the eight handles of the box resize it, as the image of the String tab |
| Fill ComboBox | `supports.fixed-fill-combo` | Outline, Interior. Each item has the id `supports.fixed-fill-<fill>`, `<fill>` being `outline` or `interior`. Interior is the interior fill, the antonym of Outline. Its fill token is `interior`. The value is stored with the set on each run, as `layouts.<id>.fill` (`interior` or `outline`). A stored set without the `fill` member takes Outline |
| Placement ComboBox | `supports.fixed-placement-combo` | Delaunay, Grid (the interior placement). Each item has the id `supports.fixed-placement-<method>`, `<method>` being `delaunay` or `grid`. Shown for the Interior fill only, under the Fill ComboBox. A new set takes Delaunay, a stored set without the `method` member takes Grid. A change of the placement re-checks the Grid spacing against the rule of its row. An Interior set stores it on each run, as `layouts.<id>.method` (`delaunay` or `grid`). An Outline set keeps the member its entry holds. Hidden on a set that a String uses |
| Combine with outline check box | `supports.fixed-outline-check` | Shown for the Interior fill only, under the Placement ComboBox. Checked for a new set. A stored set shows its `outline` member, unchecked when its layout entry has none. The value is stored with the set on each run, as `layouts.<id>.outline` (written only when true, spec 011 nails-format.md). It is independent of the placement: a checked Interior set sends the top-level `outline` flag with either mesh, an unchecked one sends no flag. The Interior fill runs `delaunay_triangulation` for Delaunay and `adaptive_grid` for Grid. The Outline fill sends no flag and keeps `adaptive_grid` |
| Maximum number of nails, Diameter, Minimum distance | `supports.fixed-count-number`, `supports.fixed-diameter-number`, `supports.fixed-min-distance-number` | Ranges of data-model.md. The Minimum distance is labelled `Minimum distance (mm)`, and its help text gives the meaning: the smallest distance between the centres of two nails |
| Grid spacing | `supports.fixed-grid-spacing-number` | Shown for the Interior fill only. Default 10 mm. The rule is checked against the Minimum distance of the same set on each change. On the Grid placement, the spacing is a whole multiple of the minimum distance, so the grid is regular. On the Delaunay placement, it is at least the minimum distance, and no multiple is needed. The value is stored with the set on each run, for both fills, as `layouts.<id>.grid_spacing_mm`. A stored set without that member reads 10 mm. The Outline fill ignores it. A value that breaks the rule is not stored and starts no run. The reason shows in the Reason text (`supports.fixed-reason-text`), for example "The grid spacing must be a multiple of the minimum distance, 10 mm." |
| Run (no control) | none, each change of a value | `loomora_placement_run` starts with each change of a value of the set shown (shape, offset, fill, count, grid spacing, diameter, minimum distance, combine with outline, placement) and when a new set is made. A successful run stores the set and its nails (`loomora_editor_add_layout`). Not started while `frames.<id>.blocked_by` is not empty (`loomora_jobs_nail_sources`). Only the latest run is stored |
| Name | `supports.fixed-set-combo` (text) | Stores the name of a stored set when the dropdown loses focus or Enter is pressed. A set that a String uses can change its name only. A new set takes its name with its first run |
| Note of a stored set | `supports.fixed-set-note-text` | Names the Strings that use the set |
| Fixed nails panel | `supports.fixed-nails-panel` | The content of the Fixed nails sub-tab |
| View options under the stage | `supports.fixed-show-area-check`, `supports.fixed-show-nails-check` | Two check boxes under the stage, Show fixed nail area and Show nails, both checked by default. A box that is cleared stops the drawing of its own part: the nailing area (with its handles) or the nails. Shown on the Fixed nails sub-tab only: Shape draws the support alone whatever they hold. They are view options of the page, not stored: a change redraws the stage, and the set and its fields stay as they are |
| Refusal | `supports.fixed-refusal-text` | Assertive live region: the reason of a refused run or of a refused rename or deletion, under the rail |
| Reason | `supports.fixed-reason-text` | The reason the nails are not computed: a String blocks the support, or a value is missing or refused |
| Run report | `supports.fixed-report-text` | Polite live region: the nails placed and missing by the last successful run, with the reason |

A stored set is read only while a String uses it, with a note naming those Strings. Its disabled controls show the reason "This set is stored, so it is read only." A set that no String uses stays editable.

## 3. Images tab: sub-tabs and the "+" flow

| Control | Automation id | Rule |
|---|---|---|
| SelectorBar | `images.subtabs` | Source, Customisation, Anchored nails |
| SelectorBarItem Source | `images.tab-source` | Today's editor controls, unchanged ids |
| Image type (Source) | existing id | `loomora_jobs_set_image_type`, then `loomora_jobs_validate`. A `jobs.fill_reset` warning shows "Fill set to Edge. [fill name] [reason]." on Anchored nails (spec FR-016). The notice is a text with no automation id yet (the code sets none), so a scenario cannot read it |
| Title (page header) | `shell.page-title-button` | Returns to the list. Each change was already stored when its control committed it (there is no OK). A new image with no anchored choice keeps the editor open. It replaces the Back arrow of the editor |
| SelectorBarItem Customisation | `images.tab-customisation` | Groups Orientation, Tone, Filters, collapsed by default |
| SelectorBarItem Anchored nails | `images.tab-anchored` | "+" opens the editor here (spec FR-010) |
| Orientation, Tone, Filters groups | `images.orientation-section`, `images.tone-section`, `images.filters-section` | The controls of spec 012 FR-011 and FR-015, with the prefix `images.` (for example `images.rotate-left-button`, `images.brightness-slider`) |
| Customisation preview | `images.customisation-preview` | `loomora_image_crop_rotate` and `loomora_image_adjust` on a copy of at most 512 pixels (spec 012 research R5) |
| Reset all edits | `images.reset-edits-button` | Rotation, mirrors, tones and filters only |
| Anchored Fill ComboBox | `images.anchored-fill-combo` | "No anchored nails", Edge, Density, Motif, Grid following the contours. Empty after "+". A fill the image type forbids is disabled with its reason. The four fills are disabled with a reason naming the Strings when `images.<id>.blocked_by` is not empty |
| Edge detector, Edge thresholds | `images.anchored-edge-detector-combo`, `images.anchored-edge-low-number`, `images.anchored-edge-high-number` | The Edge fill's detector (Canny, Sobel) and its low and high thresholds: whole numbers from 0 to 255, 50 and 150 by default, and the boxes keep that range. A value that is not a whole number, or a high threshold below the low one, is not stored, and its reason shows in `images.edit-problem-text` |
| Density method | `images.anchored-density-radio`, `images.anchored-density-blue-noise-radio`, `images.anchored-density-voronoi-radio`, `images.anchored-density-poisson-radio` | The Density fill's methods: Blue noise, Voronoi halftoning, Poisson disk sampling |
| Density percent | `images.anchored-density-percent-number` | The Density fill's percent, from 0 to 100, 50 by default. The box keeps that range. A value that is not a number is not stored, with its reason in `images.edit-problem-text` |
| Motif pattern | `images.anchored-motif-radio`, `images.anchored-motif-hatching-radio`, `images.anchored-motif-triangulation-radio` | The Motif fill's patterns: Hatching, Triangulation |
| Motif step, Grid spacing | `images.anchored-motif-step-number`, `images.anchored-grid-spacing-number` | Number boxes in millimetres: the Motif step and the Grid spacing |
| Other fill options | `images.anchored-<option>` | The sub-options of spec 012 FR-020, as listed in tests/ui/automation-ids.md |
| Nail diameter, Minimum distance, Maximum number of nails | `images.anchored-diameter-number`, `images.anchored-min-distance-number`, `images.anchored-max-number` | Maximum required, 5 to 100,000, default 500 |
| Width of the image, Height | `images.anchored-width-number`, `images.anchored-height-text` | The width of the image in centimetres, 10 by default, stored on commit. A value that is not above 0, above 1000 or not a number is not stored, and its reason shows in `images.edit-problem-text`. The height is read only, from the pixel ratio of the image as customised (turned and mirrored, as the preview shows it) |

Leaving the editor stores the image record of compute.json through `loomora_jobs_validate`. A refusal keeps the editor open with the reason (requirements §12, rule 4).

While a new image has no anchored choice, leaving the editor is refused with a reason that names the choice to make. Removing it is done from the row menu of the list, once the editor is closed. Saving the project does not consult the open editor, as today, so a project saved in that state stores the image with no anchored rules (spec FR-010).

## 4. String tab

**List**: introduction with `overview-strings.svg` (`string.intro-image`), "+" (`string.add-button`) opens the editor on a new String, the list of Strings (`string.string-list`). Rename and Delete (`string.rename-button`, `string.delete-button`) act on the selected row, and are enabled while no editor is open. Rename asks for the new name in a dialog, and the core checks it. Delete keeps the saved results of the String (spec FR-044).

| Sub-tab | Control | Automation id | Rule |
|---|---|---|---|
| (bar) | SelectorBar | `string.subtabs` | Data, Parameters, Run |
| (bar) | SelectorBarItem Data, Parameters, Run | `string.tab-data`, `string.tab-parameters`, `string.tab-run` | The items of `string.subtabs`, in this order |
| (page header) | Title | `shell.page-title-button` | Returns to the list whatever the sub-tab, and the String is saved first. It replaces the Back arrow of the editor |
| (page) | Message | `string.refusal-text` | Assertive live region: the reason of a refused action on the page |
| Data | Name | `string.name-box` | Unique in the project |
| Data | Support ComboBox | `string.support-combo` | A support with fixed nails is disabled while the chosen image has anchored rules, reason "This support has fixed nails. The image has anchored nails." |
| Data | Fixed nail set ComboBox | `string.fixed-set-combo` | The layouts of the support. Disabled and empty when the support has none. Selects the set when the support has exactly one. Cleared when the support changes |
| Data | Image ComboBox | `string.image-combo` | Each entry shows the image name, then its type: "Portrait, Photograph" (spec 012 FR-006). An image with anchored rules is disabled while the chosen support has fixed nails, reason "This image has anchored nails. The support has fixed nails." |
| Data | Image x, Image y, Size | `string.image-x-number`, `string.image-y-number`, `string.size-slider` | Millimetres from the centre of the support, percent 10 to 300. Stored as `placement` (research R6) |
| Data | Reset position and size | `string.reset-placement-button` | 0, 0, 100 |
| Data | Spools | `string.spool-list` | Multiple selection. A new String selects no spool (spec FR-019, FR-024) |
| Data | Stage | `string.stage` | Support outline, image, nails of the fixed set. No anchored nail before the run. Rulers, zoom (wheel around the pointer, buttons), pan (drag of the empty area), image handles and the + and - keys, as today's Nails stage (spec FR-022, FR-023). The nails are not movable: a press on them or an arrow key moves the image only (ADR 0046, point 4) |
| Parameters | The Expanders of today's `ParamsPanel` | `string.<parameter>` (today's `compute.<parameter>` ids renamed) | Stored in `strings.<id>.compute`. A String that holds no line count or maximum length shows the values of `loomora_jobs_string_defaults` (c-api.md section 7.1), which come from its first spool |
| Run | Result name | `string.result-name-box` | `compute.result_name` |
| Run | Start, Stop, Save computation | `string.start-button`, `string.stop-button`, `string.save-result-button` | Start saves the String (`loomora_jobs_validate`), validates it (`loomora_path_validate` on its request), then runs (`loomora_path_job_create` with `string`). Enabled from the saved String: `loomora_path_validate` on its request, and the page's own `Problem()`. Disabled with the reason of the first missing item (spec FR-026). Unsaved edits are checked when Start is pressed (spec FR-027) |
| Run | Progress, preview, layer slider, residual gauge | `string.progress-panel`, `string.compute-progress`, `string.path-stage`, `string.layer-slider`, `string.residual-gauge` | As today's Compute path page |
| Run | Children of the stage | `string.path-strings`, `string.support-fill` | Children of `string.path-stage`: the strings of the job (their name carries the colour, the opacity and the lines shown) and the support background (layout mode only) |
| Run | Anchored nails placed | `string.anchored-count-text` | Anchored nails only, once the placement ends: "Anchored nails placed: <n> of <max>", n from `loomora_path_job_nail_count` (spec FR-025) |

The dropdown rules use `loomora_jobs_nail_sources` only. The UI does not decide the pairing itself.

## 5. Dependents dialog

`Session/DependentsDialog.cs`: one `ContentDialog` for a removal.

| Control | Automation id | Rule |
|---|---|---|
| Title | existing id | "Remove <kind> "<name>"?" |
| Item list | `dependents.results-list` | One line per item of `loomora_editor_dependents`: `Fixed nail set "<name>"`, `String "<name>"`, `Result "<name>"` |
| Primary button | existing id | "Remove all". Cancel is the default button and removes nothing |

The list has the id `dependents.results-list`. Its accessible name is "Items that will be removed", and its text reads "<description>. These will be removed with it:".

A question refused because another dialog is open shows the notice "Close the open dialog first, then save again." in the page's message area, so the person knows why the save did nothing.

A support is removed only from the menu of its row in the supports list, and that menu shows this dialog. The support editor has no removal, and its separate "Remove support?" dialog is deleted (research R9).
