# Contrast of the Fluent tokens used by the prototype (values from the WinAppSDK 2.6.5 generic.xaml).
def hx(s):
    s = s.lstrip('#')
    if len(s) == 8:
        return tuple(int(s[i:i+2], 16) for i in (0, 2, 4, 6))  # ARGB
    return (255,) + tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
def over(top, bottom):
    a = top[0] / 255.0
    return tuple(round(top[i] * a + bottom[j] * (1 - a)) for i, j in ((1, 0), (2, 1), (3, 2)))
def lum(rgb):
    def ch(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b
def ratio(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)
themes = {
  "light": dict(page="#F3F3F3", card="#B3FFFFFF", cardstroke="#0F000000", ctrl="#B3FFFFFF",
                text="#E4000000", text2="#9E000000", strong="#72000000", focus="#E4000000"),
  "dark":  dict(page="#202020", card="#0DFFFFFF", cardstroke="#19000000", ctrl="#0FFFFFFF",
                text="#FFFFFFFF", text2="#C5FFFFFF", strong="#8BFFFFFF", focus="#FFFFFFFF"),
}
rows = []
for name, t in themes.items():
    page = hx(t["page"])[1:]
    card = over(hx(t["card"]), page)
    ctrl = over(hx(t["ctrl"]), card)
    def fg(key, bg):
        f = hx(t[key]); return over(f, bg)
    pairs = [
      ("Text primary on page", fg("text", page), page, 4.5),
      ("Text primary on card", fg("text", card), card, 4.5),
      ("Text secondary on page", fg("text2", page), page, 4.5),
      ("Text secondary on card", fg("text2", card), card, 4.5),
      ("Text primary on button fill", fg("text", ctrl), ctrl, 4.5),
      ("Control boundary (strong stroke) on page", fg("strong", page), page, 3.0),
      ("Focus outer on page", fg("focus", page), page, 4.5),
      ("Card border on page (decorative)", fg("cardstroke", page), page, None),
    ]
    for label, a, b, need in pairs:
        r = ratio(a, b)
        ok = "-" if need is None else ("PASS" if r >= need else "FAIL")
        rows.append((name, label, round(r, 2), need, ok))
for r in rows:
    print(f"{r[0]:6} | {r[1]:42} | {r[2]:6} | need {r[3] if r[3] else '-'} | {r[4]}")
