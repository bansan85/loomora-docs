# Contract: Nails page (WinUI 3, Modern UI)

**Scope**: what the Nails page shows and how it is driven. The page holds no rule of placement or storage (constitution II): availability, refusals and storage come from the core (`contracts/nails-format.md`).

## 1. Place in the navigation

- One entry **Nails** in the Computation part, replacing **Nail layouts**, **Composition** and **Compute nails** (`Navigation.cs`, `ShellWindow.xaml`).
- Automation id prefix: `nails.` (`tests/ui/automation-ids.md`). The prefixes `layouts.`, `composition.` and `computenails.` are removed in the same change.

## 2. Screens

| Screen | Content |
|---|---|
| List | Compositions (name, support, zone, picture, fill, storage badge). Zones (name, support, offset, number of compositions using it). New item. |
| Wizard | Five steps as below, with the stage on every step. Footer Back and Next buttons. Back is disabled on step 1. A back arrow button under the page title returns to the list. |

## 3. Wizard steps

The steps are not numbered on the page.

| Step | Controls | Source of the rule |
|---|---|---|
| Support | Drop-down list of the project's supports, each with the thumbnail and name shown in the Supports list. | Frame entries. |
| Zone and picture | Zone: one radio button per stored zone of the chosen support, the first one selected by default. With exactly one zone, it is shown as read-only text. With no zone, see section 5. Zones are created on the Supports page. Image: drop-down list of the project's images, each with its thumbnail and name, first item "No image". Under the Image box, the picture type from the Images page, as read-only text. Brightness of the picture when an image is chosen. | Zone members (`contracts/nails-format.md`, section 3). |
| Fill | Six fills, each with its storage badge and, when disabled, its reason. Parameters of the chosen fill only. | Availability from the core (section 2 of `nails-format.md`). |
| Options | Number of nails (5 to 100,000), nail diameter, minimum distance. | Ranges from the core check. |
| Generate | Summary, storage note of the fill, Generate nails, Save. | Storage rule of `nails-format.md`, section 1. |

## 4. Storage badge

| Fill | Badge | Storage note shown in step 5 |
|---|---|---|
| outline, grid | **Stored in the zone** (shared) | The nails are stored in the zone and shared by every composition that uses it. |
| edge, density, motif, mesh with contours | **Recomputed on use** | The nails are recomputed when needed. Nothing is stored. The same inputs give the same nails. |

## 5. Behaviour rules

- A change of support lists the stored zones of the new support and selects the first one.
- A support with no stored zone: the zone step shows "No zone", Generate nails and Save are disabled, and a message gives the reason: the support has no zone, and zones are created on the Supports page.
- A change of picture to one that does not allow the chosen fill resets the fill to outline, and says so on the page.
- Generate nails shows the run report (placed, missing, reason). For a picture-dependent fill, the nails stay in memory.
- Save writes only what `nails-format.md` allows. A refused save shows the core's reason beside the button.

## 6. Accessibility

- Each control has an accessible name. A disabled fill has its reason as help text, read by the screen reader.
- The step rail is reachable with the keyboard, in the order of the steps (FR-002).

## 7. Compatibility

- The page does not read the nails of a picture-dependent fill from a layout (ADR 0044, point 6).
- Files written before this change open when they pass `nails-format.md`. Others show their validation report.
