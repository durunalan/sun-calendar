#!/usr/bin/env python3
"""
30 · Link preview images (1200 x 630) for the essay: site/sun/og_en.png and og_tr.png.

Left: the title. Right: the sun's year in Istanbul, with 28 April and 8 September marked at the
same noon UV index. Numbers come from results/sun.json and results/cities.json, so run
10_analysis.py first. Fonts are in fonts/ (SIL Open Font License 1.1, fonts/OFL-*.txt).
Needs Pillow:  python3 scripts/30_og_images.py
"""
import datetime as dt
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "results" / "sun.json").read_text())
C = json.loads((ROOT / "results" / "cities.json").read_text())
IST = R["istanbul"]
UV = C["Istanbul_Turkey"]["uv"]

S = 2  # draw at twice the size, then scale down, so lines and dots come out smooth
W, H, PAD = 1200 * S, 630 * S, 72 * S
BG, CARD, INK, INK2, SUN, GRID = "#2a1320", "#3a2230", "#f6e9ee", "#cdb7c1", "#ff8a4c", "#5c4050"
FILES = {"regular": "Bricolage-Regular", "semibold": "Bricolage-SemiBold", "bold": "Bricolage-ExtraBold",
         "italic": "Fraunces-Italic", "mono": "SpaceMono-Regular", "monobold": "SpaceMono-Bold"}


def font(kind, size):
    return ImageFont.truetype(str(ROOT / "fonts" / f"{FILES[kind]}.ttf"), size * S)


COPY = {
    "en": {"kicker": "Essay  ·  Data and everyday life",
           "headline": "The sun keeps its own calendar",
           "sub": "In Istanbul the September sun is as strong as the April sun.",
           "card": "Istanbul, noon UV index on a clear day",
           "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September",
                      "October", "November", "December"],
           "mon": ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"],
           "thr": "Protection from 3"},
    "tr": {"kicker": "Deneme  ·  Veri ve gündelik hayat",
           "headline": "Güneşin takvimi bizimkinden farklı",
           "sub": "İstanbul’da eylül güneşi nisan güneşi kadar güçlü.",
           "card": "İstanbul, açık bir günün öğle UV indeksi",
           "months": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
                      "Kasım", "Aralık"],
           "mon": ["O", "Ş", "M", "N", "M", "H", "T", "A", "E", "E", "K", "A"],
           "thr": "3 ve üstü korunma"},
}


def wrap(draw, text, f, width):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + [cur]


def upper(s, lang):
    return (s.replace("i", "İ").replace("ı", "I") if lang == "tr" else s).upper()


def smooth(v, k=4):
    """running mean over 2k+1 days, only to draw the curve"""
    return [sum(v[(i + j) % 365] for j in range(-k, k + 1)) / (2 * k + 1) for i in range(365)]


def number(x, lang):
    s = f"{x:.1f}"
    return s.replace(".", ",") if lang == "tr" else s


def day_name(i, lang):
    d = dt.date(2023, 1, 1) + dt.timedelta(days=i)
    return f"{d.day} {COPY[lang]['months'][d.month - 1]}"


def make(lang):
    c = COPY[lang]
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)

    # left: kicker, title, one line from the essay, byline
    left_w = 500 * S
    y = PAD
    d.text((PAD, y), upper(c["kicker"], lang), font=font("semibold", 21), fill=SUN)
    y += 54 * S
    size = 66
    while True:  # the largest headline that fits in four lines
        lines = wrap(d, c["headline"], font("bold", size), left_w)
        if len(lines) <= 4 or size <= 46:
            break
        size -= 2
    for line in lines:
        d.text((PAD, y), line, font=font("bold", size), fill=INK)
        y += int(size * 1.08 * S)
    y += 16 * S
    for line in wrap(d, c["sub"], font("italic", 30), left_w):
        d.text((PAD, y), line, font=font("italic", 30), fill=INK2)
        y += 40 * S
    d.text((PAD, H - PAD - 62 * S), "Duru Ünalan", font=font("semibold", 30), fill=INK)
    d.text((PAD, H - PAD - 24 * S), "duruunalan.com/sun", font=font("regular", 22), fill=SUN)

    # right: the sun's year in Istanbul
    x0, y0, x1, y1 = 636 * S, PAD, W - PAD, H - PAD
    d.rounded_rectangle((x0, y0, x1, y1), radius=28 * S, fill=CARD)
    cx0, cx1 = x0 + 34 * S, x1 - 34 * S
    d.text((cx0, y0 + 28 * S), c["card"], font=font("regular", 21), fill=INK2)
    top, base = y0 + 92 * S, y1 - 64 * S
    X = lambda i: cx0 + (i + 0.5) / 365 * (cx1 - cx0)
    Y = lambda v: base - v / 10 * (base - top)
    pts = [(X(i), Y(v)) for i, v in enumerate(smooth(UV))]

    fill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(fill).polygon([(X(0), base)] + pts + [(X(364), base)], fill=(255, 138, 76, 52))
    img.alpha_composite(fill)
    d = ImageDraw.Draw(img)

    d.line((cx0, base, cx1, base), fill=GRID, width=2 * S)
    for x in range(int(cx0), int(cx1), 14 * S):  # the protection line at 3
        d.line((x, Y(3), min(x + 7 * S, cx1), Y(3)), fill=INK2, width=2 * S)
    first, last = IST["season"]["first"], IST["season"]["last"]
    f = font("mono", 17)
    tw = d.textlength(c["thr"], font=f)
    d.text(((X(first) + X(last)) / 2 - tw / 2, Y(3) + 10 * S), c["thr"], font=f, fill=INK2)
    d.line(pts, fill=INK, width=5 * S, joint="curve")

    for m in range(12):
        mid = (dt.date(2023, m + 1, 15) - dt.date(2023, 1, 1)).days
        lab = c["mon"][m]
        fm = font("mono", 17)
        d.text((X(mid) - d.textlength(lab, font=fm) / 2, base + 14 * S), lab, font=fm, fill=INK2)

    a, b = IST["sep8_spring_twin"], (dt.date(2023, 9, 8) - dt.date(2023, 1, 1)).days
    va, vb = IST["sep8_spring_twin_uv"], IST["uv_sep8"]
    assert number(va, lang) == number(vb, lang)
    ya = Y(va)
    for x in range(int(X(a)), int(X(b)), 12 * S):  # the two days joined at the same height
        d.line((x, ya, min(x + 6 * S, X(b)), ya), fill=SUN, width=3 * S)
    for i in (a, b):
        r, ring = 11 * S, 4 * S
        d.ellipse((X(i) - r - ring, ya - r - ring, X(i) + r + ring, ya + r + ring), fill=CARD)
        d.ellipse((X(i) - r, ya - r, X(i) + r, ya + r), fill=SUN)
    fd, fv = font("semibold", 23), font("bold", 46)
    for i, v, side in ((a, va, "l"), (b, vb, "r")):
        name, val = day_name(i, lang), number(v, lang)
        wn, wv = d.textlength(name, font=fd), d.textlength(val, font=fv)
        if side == "l":
            xn, xv = X(i) - 18 * S - wn, X(i) - 18 * S - wv
        else:
            xn = xv = min(X(i) + 18 * S, x1 - 16 * S - wn)
        d.text((xv, ya - 106 * S), val, font=fv, fill=SUN)
        d.text((xn, ya - 46 * S), name, font=fd, fill=INK)

    out = ROOT / "site" / "sun" / f"og_{lang}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").resize((W // S, H // S), Image.LANCZOS).save(out, optimize=True)
    print(f"{out.relative_to(ROOT)} written ({out.stat().st_size / 1024:.0f} KB)")


for lang in ("en", "tr"):
    make(lang)
