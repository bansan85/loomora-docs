# Contract: Nails page (WinUI 3, Modern UI)

> **Superseded**: sections 2, 3 and 6 of this contract are replaced by `specs/012-nails-page-interface/contracts/nails-page.md` in the main repository (spec 012). The other sections are unchanged.

**Scope**: what the Nails page shows and how it is driven. The page holds no rule of placement or storage (constitution II): availability, refusals and storage come from the core (`contracts/nails-format.md`).

## 1. Place in the navigation

- One entry **Nails** in the Computation part, replacing **Nail layouts**, **Composition** and **Compute nails** (`Navigation.cs`, `ShellWindow.xaml`).
- Automation id prefix: `nails.` (`tests/ui/automation-ids.md`). The prefixes `layouts.`, `composition.` and `computenails.` are removed in the same change.

## 2. Screens

| Screen | Content |
|---|---|
| List | Compositions (name, support, nailing area, picture, fill, storage badge). Nailing areas (name, support, offset, number of compositions using it). New item. |
| Wizard | Six tabs in the order Source, Picture, Nailing area, Fill, Options, Generate, with the stage on every tab (the nailing area outline on the Nailing area tab only). Footer Back and Next buttons. Back is disabled on Source. A back arrow button under the page title returns to the list. |

## 3. Wizard tabs

The tabs are not numbered on the page.

| Tab | Controls | Source of the rule |
|---|---|---|
| Source | Drop-down list of the project's supports, each with the thumbnail and name shown in the Supports list. Drop-down list of the project's images, each with its thumbnail and name, first item "No image". Under the Image box, the picture type from the Images page, as read-only text. | Frame and image entries. |
| Picture | The picture as edited: image x and y, rotation, size, crop, adjustments (brightness, contrast, gamma, blur, threshold) and reset. | Image adjustments (ADR 0025). |
| Nailing area | One drop-down: "New nailing area", then the stored nailing areas of the chosen support, then a separator, then the shapes. A new nailing area takes its shape from the drop-down and its size and offset x and y from boxes. Its offset can be moved on the stage, and stored nailing areas are read only (FR-003). | Nailing area members (`contracts/nails-format.md`, section 3). |
| Fill | Six fills, each with its storage badge and, when disabled, its reason. Parameters of the chosen fill only. | Availability from the core (section 2 of `nails-format.md`). |
| Options | Number of nails (5 to 100,000), nail diameter, minimum distance. | Ranges from the core check. |
| Generate | Name (required by Generate nails, at most 256 characters, unique in the project), summary, storage note of the fill, Generate nails. | Storage rule of `nails-format.md`, section 1. |

## 4. Storage badge

| Fill | Badge | Storage note shown on the Generate tab |
|---|---|---|
| outline, grid | **Stored in the nailing area** (shared) | The nails are stored in the nailing area and shared by every composition that uses it. |
| edge, density, motif, mesh with contours | **Recomputed on use** | The nails are recomputed when needed. No nail is stored. The same inputs give the same nails. |

## 5. Behaviour rules

- A new composition starts with a new nailing area of the default size.
- A change of support resets the nailing area to New nailing area. A support with no stored nailing area starts on New nailing area.
- A change of picture to one that does not allow the chosen fill resets the fill to outline, and says so on the page.
- Generate nails shows the run report (placed, missing, reason). For a picture-dependent fill, the nails stay in memory.
- Generate nails first saves the composition and its fill settings, in the form `nails-format.md` allows, then runs the fill. A refused save stops the run and shows the core's reason beside the Generate nails button. The title-bar Save writes the `.loomora` file. The Nails page has no Save button.

## 6. Accessibility

- Each control has an accessible name. A disabled fill has its reason as help text, read by the screen reader.
- The tabs are reachable with the keyboard, in the order of the tabs (FR-002).

## 7. Compatibility

- The page does not read the nails of a picture-dependent fill from a layout (ADR 0044, point 6).
- Files written before this change open when they pass `nails-format.md`. Others show their validation report.
