# WinUI 3 prototype: contrast ratios (spec 003, task T058)

Scope: the 13 pages and the 2 secondary windows of `ui/modern/windows-winui3/Prototype/`.
Method: the prototype uses no hard-coded colour (checked by grep); every colour comes from
Fluent theme tokens of Windows App SDK 2.6.5. The values were read from the SDK `generic.xaml`
(`lib/net6.0-windows10.0.17763.0/Microsoft.WinUI/Themes/generic.xaml`), the light and default
(dark) dictionaries. Translucent tokens are composited over their background. The ratio is the
WCAG 2 contrast ratio. The script is `contrast.py`, kept with this record.

Because every page and window uses the same tokens on the same page background, the ratios below
hold for each of the 13 pages and the 2 windows.

| Theme | Pair | Ratio | Needed | Result |
|-------|------|-------|--------|--------|
| light | Primary text on page background | 15.68 | 4.5 | pass |
| light | Primary text on card | 16.65 | 4.5 | pass |
| light | Secondary text on page background | 6.03 | 4.5 | pass |
| light | Secondary text on card | 6.17 | 4.5 | pass |
| light | Primary text on button fill | 17.08 | 4.5 | pass |
| light | Control boundary (strong stroke) on page | 3.28 | 3 | pass |
| light | Focus outer ring on page | 15.68 | 4.5 | pass |
| light | Card border on page (decorative, not a control) | 1.14 | - | not required |
| dark | Primary text on page background | 16.29 | 4.5 | pass |
| dark | Primary text on card | 14.16 | 4.5 | pass |
| dark | Secondary text on page background | 10.15 | 4.5 | pass |
| dark | Secondary text on card | 9.09 | 4.5 | pass |
| dark | Primary text on button fill | 11.90 | 4.5 | pass |
| dark | Control boundary (strong stroke) on page | 5.79 | 3 | pass |
| dark | Focus outer ring on page | 16.29 | 4.5 | pass |
| dark | Card border on page (decorative, not a control) | 1.03 | - | not required |

Not measured here:
- High contrast themes (SC-005): the tokens are system colours there, read at run time. They
  must be checked on screen (quickstart C13).
- Pixel measurement on the running app: these are token values, not sampled pixels.
- Built-in controls (buttons, toggles, list items): their colours come from Fluent and are not
  overridden by the prototype; only their tokens above are checked.
