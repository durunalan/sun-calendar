#!/usr/bin/env python3
"""
20 · Build the essay pages duruunalan.com/sun/ (English) and /sun/tr/ (Turkish):
     "The sun keeps its own calendar" / "Güneşin takvimi bizimkinden farklı".

Reads  essay/essay_en.md, essay/essay_tr.md, results/sun.json, results/cities.json, web/sun.js
Writes site/sun/index.html, site/sun/tr/index.html, site/sun/sun.js

The charts are plain HTML, CSS and SVG, so they show without JavaScript. sun.js only runs the city
tool, and this script writes the city data into it. The site's Content Security Policy allows no
inline scripts, so the page keeps all JavaScript in that file. Every number the essay text quotes is
checked against results/sun.json, and the visible text is checked for dashes and question marks.
Standard library only.
  python3 scripts/20_build_pages.py
"""
import datetime as dt
import hashlib
import html
import json
import re
import statistics as st
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://duruunalan.com"
BASE = SITE + "/sun/"
URL = {"en": BASE, "tr": BASE + "tr/"}
REPO = "https://github.com/durunalan/sun-calendar"
PUBLISHED = "2026-12-16"
MODIFIED = {"en": PUBLISHED, "tr": PUBLISHED}
OG_VERSION = "1"
WPM = {"en": 230, "tr": 170}
SECTION_IDS = ["sun", "turkey", "curiosity", "why", "close", "limits", "method", "sources"]
CHARTS = ["istanbul", "days", "shapes", "twins", "holiday"]
NOTES_FROM = "limits"
PERSON = {"@type": "Person", "name": "Duru Ünalan", "url": SITE + "/"}
CITATIONS = ["https://doi.org/10.1111/phpp.12289", "https://doi.org/10.2307/1412159",
             "https://doi.org/10.1214/aos/1176344552", "https://doi.org/10.1126/science.1199644",
             "https://doi.org/10.2797/41353", "https://www.who.int/publications/i/item/9241590076",
             "https://blog.sciencemuseum.org.uk/the-story-of-sun-cream/"]
DATASETS = ["https://doi.org/10.21944/temis-uv-oper-v2", "https://doi.org/10.2908/TOUR_DEM_TTMD",
            "https://doi.org/10.1002/qj.3803",
            "https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/reference/page-views.html"]
DASHES = "-‐‑‒–—―−"
# titles quoted as published in the sources list
ALLOWED = ("what happened in 12 years?", "Open-Meteo.com")
SCRIPTS = ("01_fetch.py", "10_analysis.py", "20_build_pages.py")
DAY0 = dt.date(2023, 1, 1)
LANGS = ["el", "it", "he", "fr", "cs", "de", "nl", "da", "ru", "sv", "fi", "no"]
GEO = {"el": "EL", "it": "IT", "fr": "FR", "cs": "CZ", "de": "DE", "nl": "NL", "da": "DK", "sv": "SE", "fi": "FI",
       "no": "NO"}
TURKEY = ["Adana_Turkey", "Ankara_Turkey", "Antalya_Turkey", "Erzurum_Turkey", "Istanbul_Turkey", "Izmir_Turkey",
          "Kayseri_Turkey", "Mardin_Turkey", "Mugla_Turkey", "Rize_Turkey", "Samsun_Turkey", "Van_Turkey"]
ASIA = ["Tel_Aviv_Israel", "Seoul_South_Korea", "Tokyo_Japan"]
WHO = [3, 6, 8, 11]

T = {
    "en": {
        "og_locale": "en_US", "og_locale_alt": "tr_TR",
        "title_tag": "The sun keeps its own calendar: the UV index and sunscreen",
        "description": "In Istanbul the September sun is as strong as April’s, yet curiosity about sunscreen roughly halves. "
                       "The sun’s calendar from 20 years of satellite data and Wikipedia in 12 languages.",
        "og_alt": "The sun keeps its own calendar: an essay with data on the UV index and sunscreen, by Duru Ünalan.",
        "keywords": "UV index, sunscreen, SPF, sun protection, September sun, skincare, holiday calendar, "
                    "Wikipedia pageviews, TEMIS, data analysis",
        "about": [("Sunscreen", "https://en.wikipedia.org/wiki/Sunscreen"),
                  ("Ultraviolet index", "https://en.wikipedia.org/wiki/Ultraviolet_index")],
        "home": SITE + "/", "lang_nav": "Language",
        "eyebrow": "Essay · Data and everyday life",
        "date": "16 December 2026", "read": "{n} min read",
        "gh": "See the code on GitHub", "tool_link": "Find your city’s sun calendar",
        "cards_aria": "The noon UV index of two dates in Istanbul",
        "card_unit": "UV index at noon",
        "cards_note": "Istanbul, clear day, 2005 to 2024 average. The World Health Organization recommends "
                      "protection from 3 up.",
        "table_view": "Table view",
        "code": "**Code.** Every number on this page comes from 10_analysis.py in the essay’s "
                "[GitHub repository]({repo}). The same repository holds 01_fetch.py, which downloads the data, and "
                "20_build_pages.py, which builds this page.",
        "footer": "By Duru Ünalan, December 2026. An independent analysis of open data from KNMI TEMIS, Wikimedia, "
                  "Eurostat and ERA5. It is not affiliated with any brand. Built with Python.",
        "pct": lambda v: v + "%",
        "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September",
                   "October", "November", "December"],
        "mon": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "cats": ["Low", "Moderate", "High", "Very high", "Extreme"],
        "langs": {"el": "Greek", "it": "Italian", "he": "Hebrew", "fr": "French", "cs": "Czech", "de": "German",
                  "nl": "Dutch", "da": "Danish", "ru": "Russian", "sv": "Swedish", "fi": "Finnish",
                  "no": "Norwegian"},
        "countries": {"EL": "Greece", "IT": "Italy", "FR": "France", "CZ": "Czechia", "DE": "Germany",
                      "NL": "Netherlands", "DK": "Denmark", "SE": "Sweden", "FI": "Finland", "NO": "Norway"},
        # chart istanbul
        "i_title": "The sun’s year in Istanbul",
        "i_sub": "Noon UV index on a clear day, for every day of the year. The coloured bands follow the World "
                 "Health Organization’s scale.",
        "i_line": "Noon UV index", "i_sol": "21 June, the sun at its highest", "i_twin": "Days with equal UV",
        "i_tag": "{d} · {v}", "i_peak": "Peak {v}", "i_thr": "Protection from 3",
        "i_aria": "Line chart. In Istanbul the noon UV index on a clear day rises and falls over the year. It is {v} "
                  "on 28 April and on 8 September. It peaks around {pd} at {pk}, while the sun stands highest on "
                  "21 June.",
        "i_head": ["Month", "Average UV index"],
        # chart days
        "d_title": "Most sun protection days fall outside summer",
        "d_sub": "Days a year when the noon UV index on a clear day is 3 or more, in 12 cities in Turkey.",
        "d_in": "June, July and August", "d_out": "The rest of the year",
        "d_val": "{n} days · {p}",
        "d_aria": "Bar chart. The number of days that call for protection runs from {min} in Samsun to {max} in "
                  "Van. In every city more than 60 percent of them fall outside June, July and August.",
        "d_head": ["City", "Days", "Outside summer", "Share", "First day", "Last day"],
        # tool
        "t_title": "Your city’s sun calendar",
        "t_sub": "Noon UV index on a clear day, for every day of the year, 2005 to 2024 average. From 3 up, "
                 "protection is recommended.",
        "t_city": "City", "groups": {"tr": "Türkiye", "eu": "Europe", "as": "Asia"},
        "t_days": "Days at 3 or more", "t_span": "Season", "t_out": "Outside summer", "t_aprsep": "April and September",
        "t_peak": "Peak", "t_now": "On today’s date",
        "span": "{a} to {b}", "none": "The index does not reach 3", "aprsep": "{a} and {b}", "peak": "{v} on {d}",
        "now": "{v} · {c}",
        "t_aria": "Ribbon chart. The noon UV index on a clear day in {city}, for every day of the year. {days} days "
                  "call for protection.",
        "today": "Today", "summer": "June, July, August",
        # chart shapes
        "s_title": "Curiosity falls faster than the sun",
        "s_sub": "The sun and curiosity in each language, both drawn against their own peak. The shaded columns are "
                 "April and September. The numbers give September over April.",
        "s_sun": "Sun, UV index", "s_cur": "Curiosity, Wikipedia reads", "s_band": "April and September",
        "s_n_cur": "curiosity {v}", "s_n_sun": "sun {v}",
        "s_aria": "Small multiples. Sun and curiosity curves for 12 languages. September over April is {a} to {b} "
                  "for curiosity and {c} to {d} for the sun.",
        "s_head": ["Language", "City", "Peak month of curiosity", "September over April, curiosity",
                   "September over April, sun"],
        # chart twins
        "w_title": "Less curiosity in autumn for the same sun",
        "w_sub": "Autumn curiosity over spring curiosity on twin days, with a 95% interval. 1 means equal curiosity.",
        "w_ref": "Equal curiosity",
        "w_aria": "Interval chart. For the same sun, autumn curiosity over spring curiosity is {a} in Greek and {b} "
                  "in German. In 11 of the 12 languages the whole interval is below 1.",
        "w_head": ["Language", "Ratio", "95% interval"], "w_range": "{lo} to {hi}",
        # chart holiday
        "h_title": "Where holidays shift to August, curiosity holds up in August",
        "h_sub": "Each dot is a country. Further right, more of the summer holidays start in August. Higher up, "
                 "curiosity falls less in August, relative to the sun.",
        "h_x": "Share of July and August holidays that start in August",
        "h_y": "Curiosity left in August, against the sun",
        "h_rho": "Rank correlation {rho}",
        "h_aria": "Scatter plot. In Norway, where most holidays are in July, curiosity falls most in August. In France "
                  "it falls least. Rank correlation {rho}.",
        "h_head": ["Country", "July", "August", "August share", "Curiosity, August over July",
                   "Sun, August over July", "Curiosity left, against the sun"],
    },
    "tr": {
        "og_locale": "tr_TR", "og_locale_alt": "en_US",
        "title_tag": "Güneşin takvimi bizimkinden farklı: UV indeksi ve güneş kremi",
        "description": "İstanbul’da eylül güneşi nisan kadar güçlü, güneş kremine duyulan merak ise yaklaşık yarıya iniyor. "
                       "20 yıllık uydu verisi ve 12 dilde Vikipedi ile güneşin takvimi.",
        "og_alt": "Güneşin takvimi bizimkinden farklı: UV indeksi ve güneş kremi üzerine veriye dayalı bir yazı, "
                  "Duru Ünalan.",
        "keywords": "UV indeksi, güneş kremi, SPF, güneşten korunma, eylül güneşi, cilt bakımı, tatil takvimi, "
                    "Vikipedi, TEMIS, veri analizi",
        "about": [("Güneş kremi", "https://tr.wikipedia.org/wiki/G%C3%BCne%C5%9F_kremi"),
                  ("UV indeksi", "https://en.wikipedia.org/wiki/Ultraviolet_index")],
        "home": SITE + "/tr", "lang_nav": "Dil",
        "eyebrow": "Deneme · Veri ve gündelik hayat",
        "date": "16 Aralık 2026", "read": "{n} dakikalık okuma",
        "gh": "Kodu GitHub’da gör", "tool_link": "Şehrinin güneş takvimine bak",
        "cards_aria": "İstanbul’da iki tarihin öğle UV indeksi",
        "card_unit": "öğle UV indeksi",
        "cards_note": "İstanbul, açık bir gün, 2005 ile 2024 ortalaması. Dünya Sağlık Örgütü 3 ve üstünde korunmayı "
                      "öneriyor.",
        "table_view": "Tablo görünümü",
        "code": "**Kod.** Bu sayfadaki her sayı yazının [GitHub deposundaki]({repo}) 10_analysis.py dosyasından "
                "geliyor. Verileri indiren 01_fetch.py ve bu sayfayı üreten 20_build_pages.py da aynı depoda.",
        "footer": "Duru Ünalan, Aralık 2026. KNMI TEMIS, Wikimedia, Eurostat ve ERA5’in açık verileriyle yapılmış "
                  "bağımsız bir analiz. Hiçbir markayla bağı yok. Python ile hazırlandı.",
        "pct": lambda v: "%" + v,
        "months": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
                   "Kasım", "Aralık"],
        "mon": ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"],
        "cats": ["Düşük", "Orta", "Yüksek", "Çok yüksek", "Aşırı"],
        "langs": {"el": "Yunanca", "it": "İtalyanca", "he": "İbranice", "fr": "Fransızca", "cs": "Çekçe",
                  "de": "Almanca", "nl": "Felemenkçe", "da": "Danca", "ru": "Rusça", "sv": "İsveççe", "fi": "Fince",
                  "no": "Norveççe"},
        "countries": {"EL": "Yunanistan", "IT": "İtalya", "FR": "Fransa", "CZ": "Çekya", "DE": "Almanya",
                      "NL": "Hollanda", "DK": "Danimarka", "SE": "İsveç", "FI": "Finlandiya", "NO": "Norveç"},
        "i_title": "İstanbul’da güneşin yılı",
        "i_sub": "Açık bir günün öğle UV indeksi, yılın her günü için. Renkli bantlar Dünya Sağlık Örgütü’nün "
                 "ölçeğinden.",
        "i_line": "Öğle UV indeksi", "i_sol": "21 Haziran, güneş en yüksekte", "i_twin": "UV’si eşit iki gün",
        "i_tag": "{d} · {v}", "i_peak": "Zirve {v}", "i_thr": "3 ve üstü korunma",
        "i_aria": "Çizgi grafik. İstanbul’da açık bir günün öğle UV indeksi yıl boyunca yükselip iniyor. 28 Nisan’da "
                  "ve 8 Eylül’de {v}. Zirve {pd} civarında {pk}. Güneş gökyüzünde en yükseğe ise 21 Haziran’da "
                  "çıkıyor.",
        "i_head": ["Ay", "Ortalama UV indeksi"],
        "d_title": "Korunma günlerinin çoğu yazın dışında",
        "d_sub": "Türkiye’nin 12 ilinde açık bir günün öğle UV indeksinin 3 ve üstünde olduğu günler.",
        "d_in": "Haziran, temmuz ve ağustos", "d_out": "Yılın geri kalanı",
        "d_val": "{n} gün · {p}",
        "d_aria": "Çubuk grafik. Korunma gerektiren gün sayısı Samsun’da {min}, Van’da {max}. Her ilde bu günlerin "
                  "yüzde 60’tan fazlası haziran, temmuz ve ağustos dışında.",
        "d_head": ["İl", "Gün", "Yaz dışında", "Pay", "İlk gün", "Son gün"],
        "t_title": "Şehrinin güneş takvimi",
        "t_sub": "Açık bir günün öğle UV indeksi, yılın her günü için, 2005 ile 2024 ortalaması. 3 ve üstünde "
                 "korunma öneriliyor.",
        "t_city": "Şehir", "groups": {"tr": "Türkiye", "eu": "Avrupa", "as": "Asya"},
        "t_days": "3 ve üstü gün", "t_span": "Dönem", "t_out": "Yaz dışında kalan", "t_aprsep": "Nisan ve eylül",
        "t_peak": "Zirve", "t_now": "Bugünün tarihinde",
        "span": "{a} ile {b} arası", "none": "İndeks 3’e çıkmıyor", "aprsep": "{a} ve {b}", "peak": "{v} · {d}",
        "now": "{v} · {c}",
        "t_aria": "Şerit grafik. {city} için yılın her günü açık bir günün öğle UV indeksi. Korunma gerektiren gün "
                  "sayısı {days}.",
        "today": "Bugün", "summer": "Haziran, temmuz, ağustos",
        "s_title": "Merak güneşten hızlı düşüyor",
        "s_sub": "Her dilde güneş ve merak, ikisi de kendi zirvesine göre. Gölgeli sütunlar nisan ve eylül. Sayılar "
                 "eylülün nisana oranı.",
        "s_sun": "Güneş, UV indeksi", "s_cur": "Merak, Vikipedi okumaları", "s_band": "Nisan ve eylül",
        "s_n_cur": "merak {v}", "s_n_sun": "güneş {v}",
        "s_aria": "Küçük grafikler. 12 dilde güneş ve merak eğrileri. Eylülün nisana oranı merakta {a} ile {b} arası, "
                  "güneşte {c} ile {d} arası.",
        "s_head": ["Dil", "Şehir", "Merakın zirve ayı", "Eylül ve nisan oranı, merak", "Eylül ve nisan oranı, güneş"],
        "w_title": "Aynı güneşe sonbaharda daha az merak",
        "w_sub": "İkiz günlerde sonbahardaki merakın bahardakine oranı, yüzde 95 aralığıyla. 1, eşit merak demek.",
        "w_ref": "Eşit merak",
        "w_aria": "Aralık grafiği. Aynı güneşe sonbaharda duyulan merakın bahardakine oranı Yunancada {a}, Almancada "
                  "{b}. 12 dilin 11’inde aralığın tamamı 1’in altında.",
        "w_head": ["Dil", "Oran", "Yüzde 95 aralık"], "w_range": "{lo} ile {hi} arası",
        "h_title": "Tatil ağustosa kaydıkça merak ağustosta daha az düşüyor",
        "h_sub": "Her nokta bir ülke. Sağa gittikçe yaz tatillerinin daha büyük kısmı ağustosta başlıyor. Yukarı "
                 "çıktıkça merak ağustosta güneşe göre daha az düşüyor.",
        "h_x": "Temmuz ve ağustostaki tatillerin ağustosa düşen payı",
        "h_y": "Ağustosta kalan merak, güneşe göre",
        "h_rho": "Sıra korelasyonu {rho}",
        "h_aria": "Nokta grafiği. Tatillerin çoğu temmuzda olan Norveç’te merak ağustosta en çok düşüyor. Fransa’da en "
                  "az düşüyor. Sıra korelasyonu {rho}.",
        "h_head": ["Ülke", "Temmuz", "Ağustos", "Ağustos payı", "Merak, ağustos ve temmuz oranı",
                   "Güneş, ağustos ve temmuz oranı", "Güneşe göre kalan merak"],
    },
}


def esc(s):
    return html.escape(s, quote=True)


def num(x, lang, d=1):
    s = f"{x:,.{d}f}"
    if lang == "tr":
        s = s.replace(",", "\x00").replace(".", ",").replace("\x00", ".")
    return s


def pct(share, lang, d=0):
    return T[lang]["pct"](num(share * 100, lang, d))


def date(i, lang, short=False):
    d = DAY0 + dt.timedelta(days=i)
    return f"{d.day} {T[lang]['mon' if short else 'months'][d.month - 1]}"


def day_of(month, day):
    return (dt.date(2023, month, day) - DAY0).days


def xpos(i):
    """day index to a percentage across the year"""
    return (i + 0.5) / 365 * 100


# ── markdown subset ──────────────────────────────────────────────────────────
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def md_text(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
    return s.replace("'", "’")


def md_inline(s):
    out, pos = [], 0
    for m in LINK.finditer(s):
        out.append(md_text(s[pos:m.start()]))
        out.append(f'<a href="{esc(m.group(2))}">{md_text(m.group(1))}</a>')
        pos = m.end()
    out.append(md_text(s[pos:]))
    h = "".join(out)
    for name in SCRIPTS:
        h = h.replace(name, f'<a href="{REPO}/blob/main/scripts/{name}"><code>{name}</code></a>')
    return h


def parse_md(text):
    doc = {"title": None, "dek": None, "blocks": []}
    for b in re.split(r"\n\s*\n", text.strip()):
        b = b.strip("\n")
        if b.startswith("# "):
            doc["title"] = b[2:].strip()
        elif doc["dek"] is None and b.startswith("*") and b.endswith("*") and not b.startswith("**"):
            doc["dek"] = b[1:-1]
        elif b.startswith("## "):
            doc["blocks"].append(("h2", b[3:].strip()))
        elif b == "::: tool":
            doc["blocks"].append(("tool", None))
        elif b.startswith("::: chart ") and b.endswith("\n:::"):
            lines = b.split("\n")[:-1]
            doc["blocks"].append(("chart", {"id": lines[0][10:].strip(), "note": " ".join(lines[1:])}))
        elif all(line.startswith("- ") for line in b.split("\n")):
            doc["blocks"].append(("ul", [line[2:] for line in b.split("\n")]))
        elif re.fullmatch(r"\*\*[^*]+\*\*", b):
            doc["blocks"].append(("refh", b[2:-2]))
        else:
            doc["blocks"].append(("p", " ".join(b.split("\n"))))
    return doc


# ── chart parts ──────────────────────────────────────────────────────────────
def legend(items):
    return '<div class="lg">' + "".join(
        f'<span><i class="sw k{c}" aria-hidden="true"></i>{esc(l)}</span>' for c, l in items) + "</div>"


def table(head, rows, right):
    th = "".join(f'<th{" class=r" if i in right else ""}>{esc(h)}</th>' for i, h in enumerate(head))
    body = "".join("<tr>" + "".join(f'<td{" class=r" if i in right else ""}>{esc(v)}</td>'
                                    for i, v in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="scroll"><table class="numtab"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def figure(fid, lang, title, sub, legend_html, plot_html, note, table_html):
    return f'''<figure class="fig" id="fig-{fid}">
  <figcaption><span class="ft">{esc(title)}</span><span class="fs">{esc(sub)}</span></figcaption>
  {legend_html}
  {plot_html}
  <p class="src">{md_inline(note)}</p>
  <details class="tv"><summary>{esc(T[lang]["table_view"])}</summary>{table_html}</details>
</figure>'''


def month_axis(lang):
    """month initials at the middle of each month"""
    spans = []
    for m in range(1, 13):
        a = day_of(m, 1)
        b = day_of(m + 1, 1) if m < 12 else 365
        spans.append(f'<span style="--x:{xpos((a + b - 1) / 2):.2f}">{esc(T[lang]["mon"][m - 1])}</span>')
    return f'<div class="mx" aria-hidden="true">{"".join(spans)}</div>'


def path(points):
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in points)


def ribbon_rects(uv):
    level = lambda v: sum(v >= t for t in WHO)
    rects, start = [], 0
    for i in range(1, len(uv) + 1):
        if i == len(uv) or level(uv[i]) != level(uv[start]):
            rects.append(f'<rect x="{start}" y="0" width="{i - start}" height="40" class="c{level(uv[start])}"/>')
            start = i
    return "".join(rects)


# ── charts ───────────────────────────────────────────────────────────────────
def chart_istanbul(lang, R, C, note):
    t = T[lang]
    uv = C["Istanbul_Turkey"]["uv"]
    ist = R["istanbul"]
    ymax = 10.0
    Y = lambda v: v / ymax * 100
    pts = [(i + 0.5, 100 - Y(v)) for i, v in enumerate(uv)]
    bands = "".join(f'<rect class="b{k}" x="0" y="{100 - Y(hi):.2f}" width="365" height="{Y(hi) - Y(lo):.2f}"/>'
                    for k, (lo, hi) in enumerate(((0, 3), (3, 6), (6, 8), (8, 10))))
    svg = (f'<svg viewBox="0 0 365 100" preserveAspectRatio="none" aria-hidden="true">{bands}'
           f'<path class="ln" d="{path(pts)}"/></svg>')
    a, b = ist["sep8_spring_twin"], day_of(9, 8)
    va, vb = ist["sep8_spring_twin_uv"], ist["uv_sep8"]
    assert num(va, lang) == num(vb, lang)
    pk, pd = ist["peak"], ist["peak_day"]
    sol = day_of(6, 21)
    band_names = "".join(f'<span class="bn" style="--y:{Y(hi):.2f}">{esc(t["cats"][k])}</span>'
                         for k, (lo, hi) in enumerate(((0, 3), (3, 6), (6, 8), (8, 10))))
    mid = xpos((ist["season"]["first"] + ist["season"]["last"]) / 2)

    def tagtxt(i, v):
        return (f'<span class="full">{esc(t["i_tag"].format(d=date(i, lang), v=num(v, lang)))}</span>'
                f'<span class="short">{esc(t["i_tag"].format(d=date(i, lang, short=True), v=num(v, lang)))}</span>')

    marks = (
        f'<span class="thr" style="--y:{Y(3):.2f};--m:{mid:.2f}"><span>{esc(t["i_thr"])}</span></span>'
        f'<span class="vln" style="--x:{xpos(sol):.2f}"></span>'
        f'<span class="conn" style="--a:{xpos(a):.2f};--b:{xpos(b):.2f};--y:{Y(va):.2f}"></span>'
        f'<span class="dot s1" style="--x:{xpos(a):.2f};--y:{Y(va):.2f}"></span>'
        f'<span class="dot s1" style="--x:{xpos(b):.2f};--y:{Y(vb):.2f}"></span>'
        f'<span class="tag l" style="--x:{xpos(a):.2f};--y:{Y(va):.2f}">{tagtxt(a, va)}</span>'
        f'<span class="tag r" style="--x:{xpos(b):.2f};--y:{Y(vb):.2f}">{tagtxt(b, vb)}</span>'
        f'<span class="tag t" style="--x:{xpos(pd):.2f};--y:{Y(pk):.2f}">{esc(t["i_peak"].format(v=num(pk, lang)))}</span>'
        f'{band_names}')
    ylab = "".join(f'<span style="--y:{Y(v):.2f}">{v}</span>' for v in (0, 3, 6, 8, 10))
    aria = t["i_aria"].format(v=num(va, lang), pd=date(pd, lang), pk=num(pk, lang))
    plot = (f'<div class="plot lc" role="img" aria-label="{esc(aria)}">'
            f'<div class="yl" aria-hidden="true">{ylab}</div>'
            f'<div class="area">{svg}{marks}</div>{month_axis(lang)}</div>')
    lg = legend([("ln", t["i_line"]), ("vl", t["i_sol"]), ("dt", t["i_twin"])])
    rows = [[t["months"][m], num(v, lang, 2)] for m, v in enumerate(ist["month"])]
    return figure("istanbul", lang, t["i_title"], t["i_sub"], lg, plot, note, table(t["i_head"], rows, right={1}))


def chart_days(lang, R, C, note):
    t = T[lang]
    tk = R["turkey"]
    keys = sorted(TURKEY, key=lambda k: (-tk[k]["season"]["days"], tk[k][lang]))
    lo = min(TURKEY, key=lambda k: tk[k]["season"]["days"])
    hi = max(TURKEY, key=lambda k: tk[k]["season"]["days"])
    assert (lo, hi) == ("Samsun_Turkey", "Van_Turkey"), (lo, hi)
    rows_html, rows = [], []
    for k in keys:
        s = tk[k]["season"]
        out, days = s["outside_summer_days"], s["days"]
        inside = days - out
        rows_html.append(
            f'<div class="db"><span class="dbl">{esc(tk[k][lang])}</span><span class="dbt">'
            f'<span class="dseg in" style="--v:{inside / 365 * 100:.3f}"></span>'
            f'<span class="dseg out" style="--v:{out / 365 * 100:.3f}"></span>'
            f'<span class="dn">{esc(t["d_val"].format(n=days, p=pct(s["outside_summer_share"], lang)))}</span>'
            f'</span></div>')
        rows.append([tk[k][lang], str(days), str(out), pct(s["outside_summer_share"], lang, 1),
                     date(s["first"], lang), date(s["last"], lang)])
    aria = t["d_aria"].format(min=tk[lo]["season"]["days"], max=tk[hi]["season"]["days"])
    plot = f'<div class="plot dbars" role="img" aria-label="{esc(aria)}">{"".join(rows_html)}</div>'
    lg = legend([("sin", t["d_in"]), ("s1", t["d_out"])])
    return figure("days", lang, t["d_title"], t["d_sub"], lg, plot, note, table(t["d_head"], rows, right={1, 2, 3}))


def group_of(key):
    if key in TURKEY:
        return "tr"
    return "as" if key in ASIA else "eu"


def tr_sort(s):
    order = "AaBbCcÇçDdEeFfGgĞğHhIıİiJjKkLlMmNnOoÖöPpRrSsŞşTtUuÜüVvYyZz"
    return [order.index(ch) if ch in order else 1000 + ord(ch) for ch in s.replace("I", "I")]


def city_label(c, lang):
    country = c["country_tr" if lang == "tr" else "country_en"]
    name = c[lang]
    return name if c["country_en"] == "Türkiye" else f"{name} ({country})"


def tool(lang, R, C):
    t = T[lang]
    key = "Istanbul_Turkey"
    c = C[key]
    s = c["season"]
    groups = {"tr": [], "eu": [], "as": []}
    for k in C:
        groups[group_of(k)].append(k)
    opts = []
    for g in ("tr", "eu", "as"):
        names = sorted(groups[g], key=lambda k: tr_sort(city_label(C[k], lang)) if lang == "tr"
                       else city_label(C[k], lang))
        o = "".join(f'<option value="{k}"{" selected" if k == key else ""}>{esc(city_label(C[k], lang))}</option>'
                    for k in names)
        opts.append(f'<optgroup label="{esc(t["groups"][g])}">{o}</optgroup>')
    summer_a, summer_b = day_of(6, 1), day_of(9, 1)
    data = {"lang": lang, "months": "|".join(t["months"]), "cats": "|".join(t["cats"]), "span": t["span"],
            "none": t["none"], "aprsep": t["aprsep"], "peak": t["peak"], "now": t["now"], "aria": t["t_aria"]}
    attrs = " ".join(f'data-{k}="{esc(v)}"' for k, v in data.items())
    aria = t["t_aria"].format(city=c[lang], days=s["days"])
    stats = [("t-days", t["t_days"], str(s["days"]), False),
             ("t-span", t["t_span"], t["span"].format(a=date(s["first"], lang), b=date(s["last"], lang)), False),
             ("t-out", t["t_out"], pct(s["outside_summer_share"], lang), False),
             ("t-aprsep", t["t_aprsep"], t["aprsep"].format(a=num(c["apr"], lang), b=num(c["sep"], lang)), False),
             ("t-peak", t["t_peak"], t["peak"].format(v=num(c["peak"], lang), d=date(c["peak_day"], lang)), False),
             ("t-now", t["t_now"], "", True)]
    st_html = "".join(f'<div class="ts"{" id=t-now-row hidden" if hide else ""}><dt>{esc(lab)}</dt>'
                      f'<dd id="{i}">{esc(v)}</dd></div>' for i, lab, v, hide in stats)
    who = "".join(f'<span><i class="sw kc{k}" aria-hidden="true"></i>{esc(n)}</span>' for k, n in enumerate(t["cats"]))
    return f'''<section class="tool" id="tool" aria-labelledby="tool-title" {attrs}>
  <p class="ft" id="tool-title">{esc(t["t_title"])}</p><p class="fs">{esc(t["t_sub"])}</p>
  <label class="cf" for="t-city"><span class="cl">{esc(t["t_city"])}</span><select id="t-city">{"".join(opts)}</select></label>
  <div class="rib" role="img" aria-label="{esc(aria)}">
    <svg viewBox="0 0 365 40" preserveAspectRatio="none" aria-hidden="true">{ribbon_rects(c["uv"])}</svg>
    <span class="today" id="t-today" hidden><span>{esc(t["today"])}</span></span>
  </div>
  {month_axis(lang)}
  <div class="summer" aria-hidden="true"><span style="--a:{xpos(summer_a) - 0.137:.2f};--b:{xpos(summer_b) - 0.137:.2f}">{esc(t["summer"])}</span></div>
  <div class="lg who">{who}</div>
  <dl class="tstats" aria-live="polite">{st_html}</dl>
</section>'''


def chart_shapes(lang, R, C, note):
    t = T[lang]
    cs = R["countries"]
    lat = {k: v.get("lat") for k, v in C.items()}
    order = sorted(LANGS, key=lambda l: lat[cs[l]["city"]])
    apr = (day_of(4, 1) / 7, day_of(5, 1) / 7)
    sep = (day_of(9, 1) / 7, day_of(10, 1) / 7)
    panels, rows = [], []
    for l in order:
        c = cs[l]
        cur, uv = c["weeks"], c["uv_weeks"]
        mc, mu = max(cur), max(uv)
        Yc = [(k + 0.5, 100 - v / mc * 92) for k, v in enumerate(cur)]
        Yu = [(k + 0.5, 100 - v / mu * 92) for k, v in enumerate(uv)]
        area = path([(0, 100)] + Yu + [(52, 100)]) + " Z"
        city = C[c["city"]][lang]
        panels.append(
            f'<div class="sm"><p class="smt">{esc(t["langs"][l])} <span>{esc(city)}</span></p>'
            f'<div class="smp"><svg viewBox="0 0 52 100" preserveAspectRatio="none" aria-hidden="true">'
            f'<rect class="mb" x="{apr[0]:.2f}" y="0" width="{apr[1] - apr[0]:.2f}" height="100"/>'
            f'<rect class="mb" x="{sep[0]:.2f}" y="0" width="{sep[1] - sep[0]:.2f}" height="100"/>'
            f'<path class="ua" d="{area}"/><path class="ul" d="{path(Yu)}"/><path class="cc" d="{path(Yc)}"/></svg></div>'
            f'<p class="smn"><span class="ncu">{esc(t["s_n_cur"].format(v=num(c["sep_apr_cur"], lang, 2)))}</span>'
            f'<span class="nsu">{esc(t["s_n_sun"].format(v=num(c["sep_apr_uv"], lang, 2)))}</span></p></div>')
        rows.append([t["langs"][l], city, t["months"][c["peak_month"] - 1], num(c["sep_apr_cur"], lang, 2),
                     num(c["sep_apr_uv"], lang, 2)])
    ca = [cs[l]["sep_apr_cur"] for l in LANGS]
    ua = [cs[l]["sep_apr_uv"] for l in LANGS]
    aria = t["s_aria"].format(a=num(min(ca), lang, 2), b=num(max(ca), lang, 2), c=num(min(ua), lang, 2),
                              d=num(max(ua), lang, 2))
    plot = f'<div class="plot sms" role="img" aria-label="{esc(aria)}">{"".join(panels)}</div>'
    lg = legend([("ua", t["s_sun"]), ("cc", t["s_cur"]), ("mb", t["s_band"])])
    return figure("shapes", lang, t["s_title"], t["s_sub"], lg, plot, note, table(t["s_head"], rows, right={3, 4}))


def chart_twins(lang, R, C, note):
    t = T[lang]
    cs = R["countries"]
    lo_x, hi_x = 0.2, 1.2
    X = lambda v: (v - lo_x) / (hi_x - lo_x) * 100
    order = sorted(LANGS, key=lambda l: cs[l]["twin"])
    ticks = "".join(f'<span style="--x:{X(v):.2f}">{num(v, lang, 1)}</span>' for v in (0.2, 0.4, 0.6, 0.8, 1.0, 1.2))
    lines = [f'<div class="irow xt" aria-hidden="true"><span class="lab"></span><span class="ticks">{ticks}</span><span></span></div>']
    rows = []
    for l in order:
        c = cs[l]
        a, b = c["twin_ci"]
        lines.append(
            f'<div class="irow"><span class="lab">{esc(t["langs"][l])}</span><span class="trk">'
            f'<span class="one" style="--x:{X(1):.2f}"></span>'
            f'<span class="rng s2" style="--a:{X(a):.2f};--b:{X(b):.2f}"></span>'
            f'<span class="dot s2" style="--x:{X(c["twin"]):.2f}"></span></span>'
            f'<span class="an">{num(c["twin"], lang, 2)}</span></div>')
        rows.append([t["langs"][l], num(c["twin"], lang, 2), t["w_range"].format(lo=num(a, lang, 2), hi=num(b, lang, 2))])
    lines.append(f'<div class="irow zl" aria-hidden="true"><span class="lab"></span><span class="ticks">'
                 f'<span class="zt" style="--x:{X(1):.2f}">{esc(t["w_ref"])}</span></span><span></span></div>')
    aria = t["w_aria"].format(a=num(cs["el"]["twin"], lang, 2), b=num(cs["de"]["twin"], lang, 2))
    plot = f'<div class="plot ints" role="img" aria-label="{esc(aria)}">{"".join(lines)}</div>'
    return figure("twins", lang, t["w_title"], t["w_sub"], "", plot, note, table(t["w_head"], rows, right={1}))


# where each country's label sits next to its dot in the holiday chart
LABEL_SIDE = {"NO": "r", "FI": "r", "DK": "t", "SE": "b", "NL": "l", "CZ": "r", "FR": "l", "DE": "r", "IT": "l",
              "EL": "lb"}


def chart_holiday(lang, R, C, note):
    t = T[lang]
    ht = R["holiday_test"]
    x0, x1, y0, y1 = 0.25, 0.70, 0.35, 1.0
    X = lambda v: (v - x0) / (x1 - x0) * 100
    Y = lambda v: (v - y0) / (y1 - y0) * 100
    dots, rows = [], []
    for r in sorted(ht["rows"], key=lambda r: r["aug_share"]):
        g = r["geo"]
        name = t["countries"][g]
        dots.append(f'<span class="pt" style="--x:{X(r["aug_share"]):.2f};--y:{Y(r["excess"]):.2f}"></span>'
                    f'<span class="pl {LABEL_SIDE[g]}" style="--x:{X(r["aug_share"]):.2f};--y:{Y(r["excess"]):.2f}">'
                    f'{esc(name)}</span>')
        rows.append([name, pct(r["jul"], lang, 1), pct(r["aug"], lang, 1), pct(r["aug_share"], lang, 0),
                     num(r["aug_jul_cur"], lang, 2), num(r["aug_jul_uv"], lang, 2), num(r["excess"], lang, 2)])
    xt = "".join(f'<span style="--x:{X(v):.2f}">{esc(pct(v, lang))}</span>' for v in (0.3, 0.4, 0.5, 0.6, 0.7))
    yt = "".join(f'<span style="--y:{Y(v):.2f}">{num(v, lang, 1)}</span>' for v in (0.4, 0.6, 0.8, 1.0))
    grid = "".join(f'<span class="gy" style="--y:{Y(v):.2f}"></span>' for v in (0.4, 0.6, 0.8, 1.0))
    rho = num(ht["rho"], lang, 2)
    aria = t["h_aria"].format(rho=rho)
    plot = (f'<div class="plot sc" role="img" aria-label="{esc(aria)}">'
            f'<div class="yl" aria-hidden="true">{yt}</div>'
            f'<div class="area">{grid}{"".join(dots)}<span class="rho">{esc(t["h_rho"].format(rho=rho))}</span></div>'
            f'<div class="xt2" aria-hidden="true">{xt}</div>'
            f'<p class="ax ax-x" aria-hidden="true">{esc(t["h_x"])}</p>'
            f'<p class="ax ax-y" aria-hidden="true">{esc(t["h_y"])}</p></div>')
    return figure("holiday", lang, t["h_title"], t["h_sub"], "", plot, note,
                  table(t["h_head"], rows, right={1, 2, 3, 4, 5, 6}))


# ── page ─────────────────────────────────────────────────────────────────────
CSS = r"""
:root{color-scheme:light;
  --page:#fff5ec;--surface:#fffaf6;--ink:#2a1320;--ink-2:#6b5560;--s1:#e0591c;--s2:#5b45d6;--sin:#f2c9a5;--tan:#9a6a3f;
  --grid:#efdfdc;--axis:#d6c3c8;--line:rgba(42,19,32,.12);--plum:#2a1320;
  --c0:#3d9b35;--c1:#f2cf1d;--c2:#f47a1f;--c3:#d7263d;--c4:#7b52c9;--band:.16;
  --serif:"Fraunces",Georgia,"Times New Roman",serif;
  --sans:"Bricolage Grotesque",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;
  --mono:"Space Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;
  --page:#160d12;--surface:#21141b;--ink:#f6e9ee;--ink-2:#b9a3ad;--s1:#ff8a4c;--s2:#8f8cff;--sin:#6e4a35;--tan:#c99a6b;
  --grid:#33232c;--axis:#4a3742;--line:rgba(255,255,255,.12);--band:.22}}
*{box-sizing:border-box;min-width:0}
[hidden]{display:none!important}
body{margin:0;background:var(--page);color:var(--ink);font:18px/1.65 var(--sans);overflow-x:clip;-webkit-font-smoothing:antialiased;text-size-adjust:100%}
a{color:inherit;text-decoration-color:var(--s1);text-decoration-thickness:1.5px;text-underline-offset:3px}
a:hover{text-decoration-thickness:2.5px}
:focus-visible{outline:2px solid var(--s1);outline-offset:2px;border-radius:4px}
.wrap{max-width:1080px;margin:0 auto;padding:0 max(5vw,18px)}
.col{max-width:700px;margin:0 auto}
code{font:.86em var(--mono);overflow-wrap:anywhere}
.topbar,.hero{--ink:#f6e9ee;--ink-2:#cdb7c1;--s1:#ff8a4c;--line:rgba(255,255,255,.16);background:var(--plum);color:var(--ink)}
.topbar .wrap{display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:56px}
.brand{font-weight:700;text-decoration:none;font-size:16px;padding:10px 0}
.langs{display:flex;gap:4px}
.langs a{display:inline-flex;align-items:center;justify-content:center;font-size:14px;font-weight:650;text-decoration:none;border:1px solid var(--line);border-radius:999px;min-width:48px;min-height:40px;padding:0 12px}
.langs a[aria-current=page]{background:var(--ink);color:var(--plum);border-color:var(--ink)}
.hero{padding:clamp(28px,5vw,64px) 0 clamp(44px,6vw,80px)}
.hero .wrap{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:clamp(32px,6vw,80px);align-items:center}
.eyebrow{font:400 13px/1.4 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--ink-2);margin:0 0 18px}
h1{font:500 clamp(38px,6vw,68px)/1.04 var(--serif);letter-spacing:-.02em;margin:0 0 22px;text-wrap:balance}
.dek{font:italic 400 clamp(18px,2.1vw,22px)/1.5 var(--serif);margin:0 0 18px;max-width:46ch}
.meta{font:13px/1.5 var(--mono);color:var(--ink-2);margin:0 0 28px}
.get{display:flex;flex-wrap:wrap;gap:10px;margin:0}
.btn{display:inline-flex;align-items:center;gap:10px;min-height:44px;padding:8px 18px;line-height:1.3;border:1px solid var(--line);border-radius:999px;background:rgba(255,255,255,.06);font-weight:650;font-size:15px;text-decoration:none}
.btn:hover{border-color:var(--s1)}
.tiles{display:grid;gap:14px;margin:0;align-content:center}
.tile{display:grid;grid-template-columns:auto 1fr;align-items:center;gap:6px 16px;border-radius:18px;padding:18px 20px;color:#2a1320;background:#ffad73;box-shadow:0 16px 32px rgba(0,0,0,.3)}
.tile .k{grid-column:1/-1;font:700 12px/1.2 var(--mono);letter-spacing:.07em;text-transform:uppercase;margin:0}
.tile .n{font:700 clamp(30px,5vw,46px)/1 var(--mono);letter-spacing:-.03em;margin:0}
.tile .u{font-size:15px;margin:0}
.tnote{font:12px/1.5 var(--mono);color:var(--ink-2);margin:0}
@media (max-width:860px){.hero .wrap{grid-template-columns:minmax(0,1fr)}.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}.tnote{grid-column:1/-1}}
@media (max-width:520px){.tile{grid-template-columns:minmax(0,1fr);padding:16px}.tile .u{font-size:14px}}
main{padding-top:clamp(44px,6vw,84px)}
.essay p{margin:0 0 1.15em}
.essay h2{font:500 clamp(28px,3.6vw,38px)/1.14 var(--serif);letter-spacing:-.015em;margin:2.2em 0 .7em;text-wrap:balance}
.notes{background:var(--surface);margin-top:clamp(52px,7vw,96px);padding:clamp(44px,6vw,80px) 0;font-size:16px;line-height:1.6}
.notes h2{font:500 32px/1.15 var(--serif);letter-spacing:-.01em;margin:0 0 .8em}
.notes section+section{margin-top:3em}
.notes p{margin:0 0 1em}
.refh{font:700 12.5px/1.3 var(--mono);letter-spacing:.07em;text-transform:uppercase;color:var(--ink-2);margin:2em 0 .8em}
.refs{list-style:none;padding:0;margin:0}
.refs li{padding-left:1.4em;text-indent:-1.4em;margin:0 0 .6em;color:var(--ink-2)}
.refs a,.refs i{color:var(--ink)}
.items{margin:0 0 1.15em;padding-left:1.3em}
.items li{margin:0 0 .6em;padding-left:.2em}
.items li::marker{color:var(--s1)}
.fig,.tool{--figbg:var(--surface);margin:2.2em 0 2.4em;padding:20px 20px 4px;background:var(--figbg);border-radius:16px}
@media (min-width:900px){.fig,.tool{margin-inline:-30px;padding-inline:30px}}
.ft{display:block;font-size:18px;font-weight:700;line-height:1.3;margin:0 0 4px}
.fs{display:block;font-size:15px;line-height:1.5;color:var(--ink-2);margin:0 0 12px}
.lg{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:14px;color:var(--ink-2);margin:0 0 8px}
.lg span{display:inline-flex;align-items:center;gap:7px}
.sw{display:inline-block;width:12px;height:12px;border-radius:3px;flex:none}
.sw.ks1{background:var(--s1)}.sw.ksin{background:var(--sin)}
.sw.kln{height:0;border-top:2.5px solid var(--ink);border-radius:0;width:16px}
.sw.kvl{width:0;height:14px;border-radius:0;border-left:1.5px dotted var(--ink-2)}
.sw.kdt{border-radius:50%;background:var(--s1)}
.sw.kua{background:color-mix(in srgb,var(--s1) 30%,transparent);border-top:2px solid var(--s1);border-radius:2px}
.sw.kcc,.sw.kw1,.sw.kw2{height:0;border-top:2.5px solid var(--s2);border-radius:0;width:16px}
.sw.kw1{border-color:var(--s1)}.sw.kw2{border-color:var(--tan)}
.sw.kmb{background:var(--grid)}
.sw.kc0{background:var(--c0)}.sw.kc1{background:var(--c1)}.sw.kc2{background:var(--c2)}.sw.kc3{background:var(--c3)}.sw.kc4{background:var(--c4)}
.src{font:12px/1.55 var(--mono);color:var(--ink-2);margin:14px 0 0}
.src a{color:inherit}
.plot{position:relative}
details.tv{border-top:1px solid var(--line);margin-top:12px}
details.tv summary{cursor:pointer;font-size:14px;color:var(--ink-2);min-height:44px;display:flex;align-items:center;gap:8px;list-style:none}
details.tv summary::-webkit-details-marker{display:none}
details.tv summary::before{content:"";width:7px;height:7px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:rotate(-45deg);transition:transform .15s}
details.tv[open] summary::before{transform:rotate(45deg)}
.scroll{overflow-x:auto;padding-bottom:14px}
.numtab{border-collapse:collapse;width:100%;font-size:14px}
.numtab th,.numtab td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
.numtab th{font-weight:650;color:var(--ink-2);font-size:13px}
.numtab .r{text-align:right;font-variant-numeric:tabular-nums}
/* line charts */
.lc{--h:270px;display:grid;grid-template-columns:30px minmax(0,1fr);grid-template-rows:var(--h) auto;margin:22px 0 0}
.lc .yl,.sc .yl{position:relative;grid-area:1/1}
.lc .yl span,.sc .yl span{position:absolute;right:8px;bottom:calc(var(--y) * 1%);transform:translateY(50%);font:12px/1 var(--mono);color:var(--ink-2)}
.lc .area{position:relative;grid-area:1/2;border-bottom:1px solid var(--axis)}
.lc svg,.smp svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.lc rect{opacity:var(--band)}
.lc .b0{fill:var(--c0)}.lc .b1{fill:var(--c1)}.lc .b2{fill:var(--c2)}.lc .b3{fill:var(--c3)}
.ln{fill:none;stroke:var(--ink);stroke-width:2.5;vector-effect:non-scaling-stroke;stroke-linejoin:round}
.mx{position:relative;grid-area:2/2;height:26px}
.mx span{position:absolute;left:calc(var(--x) * 1%);top:7px;transform:translateX(-50%);font:12px/1 var(--mono);color:var(--ink-2)}
.thr{position:absolute;left:0;right:0;bottom:calc(var(--y) * 1%);border-top:1.5px dashed var(--ink-2)}
.thr span{position:absolute;left:calc(var(--m) * 1%);transform:translateX(-50%);top:5px;font:12px/1 var(--mono);color:var(--ink-2);white-space:nowrap}
.vln{position:absolute;top:0;bottom:0;left:calc(var(--x) * 1%);border-left:1.5px dotted var(--ink-2)}
.conn{position:absolute;left:calc(var(--a) * 1%);width:calc((var(--b) - var(--a)) * 1%);bottom:calc(var(--y) * 1%);border-top:2px dashed var(--s1)}
.area .dot{position:absolute;left:calc(var(--x) * 1%);bottom:calc(var(--y) * 1%);width:13px;height:13px;margin:0 0 -6.5px -6.5px;border-radius:50%;background:var(--s1);box-shadow:0 0 0 2.5px var(--figbg)}
.tag,.pl,.thr span,.rho{text-shadow:0 0 3px var(--figbg),0 0 3px var(--figbg),0 0 6px var(--figbg)}
.tag{position:absolute;left:calc(var(--x) * 1%);bottom:calc(var(--y) * 1%);font:12.5px/1.2 var(--mono);white-space:nowrap;font-weight:700}
.tag.l{transform:translate(calc(-100% - 12px),50%)}
.tag.r{transform:translate(12px,50%)}
.tag.t{transform:translate(-50%,-10px)}
.tag.e{transform:translate(6px,50%);font-weight:400}
.tag .short{display:none}
.bn{position:absolute;right:6px;bottom:calc(var(--y) * 1%);transform:translateY(calc(100% + 5px));font:11px/1 var(--mono);color:var(--ink-2)}
@media (max-width:520px){.lc{--h:230px;grid-template-columns:24px minmax(0,1fr)}.mx span{font-size:10.5px}.tag{font-size:11px}.bn{display:none}
  .tag .full{display:none}.tag .short{display:inline}}
/* day bars */
.dbars{display:grid;gap:7px;margin:14px 0 0}
.db{display:grid;grid-template-columns:76px minmax(0,1fr);align-items:center;gap:10px;min-height:26px}
.dbl{font-size:14px;font-weight:650}
.dbt{display:flex;align-items:center;min-height:22px}
.dseg{display:block;height:20px;width:calc(var(--v) * .72%)}
.dseg.in{background:var(--sin);border-radius:5px 0 0 5px}
.dseg.out{background:var(--s1);border-radius:0 5px 5px 0}
.dn{font:12.5px/1 var(--mono);white-space:nowrap;margin-left:8px}
@media (max-width:520px){.db{grid-template-columns:62px minmax(0,1fr)}.dbl{font-size:12.5px}.dseg{width:calc(var(--v) * .6%)}.dn{font-size:11px}}
/* city tool */
.tool{padding-bottom:18px}
.cf{display:grid;gap:4px;max-width:360px;margin:6px 0 16px}
.cl{font-size:14px;font-weight:650}
.cf select{font:16px var(--sans);color:var(--ink);background:var(--page);border:1.5px solid var(--axis);border-radius:10px;min-height:44px;padding:8px 12px;width:100%}
.cf select:focus{border-color:var(--s1);outline:none}
.rib{position:relative;height:64px;border-radius:8px}
.rib svg{display:block;width:100%;height:100%;border-radius:8px}
.rib .c0{fill:var(--c0)}.rib .c1{fill:var(--c1)}.rib .c2{fill:var(--c2)}.rib .c3{fill:var(--c3)}.rib .c4{fill:var(--c4)}
.tool .mx{height:24px}
.today{position:absolute;top:-6px;bottom:-6px;border-left:2.5px solid var(--ink)}
.today span{position:absolute;bottom:100%;left:0;transform:translateX(-50%);font:700 11px/1.4 var(--mono);white-space:nowrap}
.summer{position:relative;height:22px;margin:0 0 10px}
.summer span{position:absolute;left:calc(var(--a) * 1%);width:calc((var(--b) - var(--a)) * 1%);border-top:2px solid var(--ink-2);text-align:center;font:11.5px/1.6 var(--mono);color:var(--ink-2);white-space:nowrap}
.who{margin:4px 0 14px}
.tstats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2px;margin:0;padding:14px 16px;border-radius:12px;background:var(--plum);color:#f6e9ee}
.ts{padding:8px 6px}
.ts dt{font-size:13px;color:#cdb7c1;margin:0 0 2px}
.ts dd{margin:0;font:700 clamp(17px,2.4vw,21px)/1.25 var(--mono);color:#ffad73}
@media (max-width:600px){.tstats{grid-template-columns:repeat(2,minmax(0,1fr))}}
/* small multiples */
.sms{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:18px 16px;margin:14px 0 0}
.smt{font-size:14px;font-weight:700;margin:0 0 4px;line-height:1.25}
.smt span{display:block;font-weight:400;font-size:12.5px;color:var(--ink-2)}
.smp{position:relative;height:92px;border-bottom:1px solid var(--axis)}
.mb{fill:var(--grid)}
.ua{fill:var(--s1);opacity:.22}
.ul{fill:none;stroke:var(--s1);stroke-width:1.5;vector-effect:non-scaling-stroke}
.cc{fill:none;stroke:var(--s2);stroke-width:2.2;vector-effect:non-scaling-stroke;stroke-linejoin:round}
.smn{font:11.5px/1.5 var(--mono);color:var(--ink-2);margin:6px 0 0}
.smn span{display:block}
.smn span::before{content:"";display:inline-block;width:10px;border-top:2.5px solid var(--s2);vertical-align:middle;margin-right:6px}
.smn .nsu::before{border-color:var(--s1)}
@media (max-width:420px){.sms{grid-template-columns:repeat(2,minmax(0,1fr))}}
/* intervals */
.ints{display:grid;gap:0;margin:14px 0 0}
.irow{display:grid;grid-template-columns:96px minmax(0,1fr) 40px;align-items:center;gap:8px;min-height:34px}
.irow .lab{font-size:14px;font-weight:650}
.irow.xt,.irow.zl{min-height:20px}
.ticks{position:relative;height:16px;margin:0 12px}
.ticks span{position:absolute;left:calc(var(--x) * 1%);transform:translateX(-50%);font:11.5px/1 var(--mono);color:var(--ink-2);white-space:nowrap}
.ticks .zt{color:var(--ink)}
.trk{position:relative;height:34px;margin:0 12px}
.one{position:absolute;left:calc(var(--x) * 1%);top:-2px;bottom:-2px;border-left:1.5px dashed var(--ink-2)}
.rng{position:absolute;top:50%;height:4px;margin-top:-2px;left:calc(var(--a) * 1%);width:calc((var(--b) - var(--a)) * 1%);border-radius:2px;opacity:.5}
.rng.s2{background:var(--s2)}
.trk .dot{position:absolute;top:50%;left:calc(var(--x) * 1%);width:13px;height:13px;margin:-6.5px 0 0 -6.5px;border-radius:50%;box-shadow:0 0 0 2px var(--figbg)}
.dot.s2{background:var(--s2)}
.an{font:12.5px/1 var(--mono);text-align:right;white-space:nowrap}
@media (max-width:520px){.irow{grid-template-columns:74px minmax(0,1fr) 34px;gap:4px}.irow .lab{font-size:12.5px}.an{font-size:11.5px}}
/* scatter */
.sc{--h:300px;display:grid;grid-template-columns:30px minmax(0,1fr);grid-template-rows:var(--h) auto auto auto;margin:18px 0 0}
.sc .area{position:relative;grid-area:1/2;border-left:1px solid var(--axis);border-bottom:1px solid var(--axis)}
.gy{position:absolute;left:0;right:0;bottom:calc(var(--y) * 1%);border-top:1px solid var(--grid)}
.pt{position:absolute;left:calc(var(--x) * 1%);bottom:calc(var(--y) * 1%);width:13px;height:13px;margin:0 0 -6.5px -6.5px;border-radius:50%;background:var(--s2);box-shadow:0 0 0 2px var(--figbg)}
.pl{position:absolute;left:calc(var(--x) * 1%);bottom:calc(var(--y) * 1%);font:12.5px/1.2 var(--sans);font-weight:650;white-space:nowrap}
.pl.r{transform:translate(10px,50%)}.pl.l{transform:translate(calc(-100% - 10px),50%)}
.pl.t{transform:translate(-50%,-9px)}.pl.b{transform:translate(-50%,calc(100% + 9px))}
.pl.lb{transform:translate(calc(-100% - 8px),calc(100% + 2px))}
.rho{position:absolute;right:10px;bottom:10px;font:12px/1 var(--mono);color:var(--ink-2)}
.xt2{position:relative;grid-area:2/2;height:22px}
.xt2 span{position:absolute;left:calc(var(--x) * 1%);top:6px;transform:translateX(-50%);font:12px/1 var(--mono);color:var(--ink-2)}
.ax{font-size:13px;color:var(--ink-2);margin:4px 0 0;grid-column:2}
.ax-y{grid-row:4}
.ax-y::before{content:"↑ "}.ax-x::before{content:"→ "}
@media (max-width:520px){.sc{--h:260px;grid-template-columns:26px minmax(0,1fr)}.pl{font-size:11px}}
footer{padding:36px 0 56px;font-size:14px;color:var(--ink-2);border-top:1px solid var(--line)}
footer p{margin:0;max-width:80ch}
@media (max-width:600px){body{font-size:17px}.fig,.tool{padding-inline:14px}.numtab{font-size:13px}}
@media print{.topbar,.get,details.tv,.cf{display:none}.hero{background:none;color:#000}.fig,.tool{break-inside:avoid}}
"""

ICON_GH = ('<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M5.5 4.5 2 8l3.5 3.5M10.5 '
           '4.5 14 8l-3.5 3.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
           'stroke-linejoin="round"/></svg>')
ICON_SUN = ('<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="3" fill="none" '
            'stroke="currentColor" stroke-width="1.6"/><path d="M8 1.5v1.8M8 12.7v1.8M1.5 8h1.8M12.7 8h1.8M3.4 3.4l1.3 '
            '1.3M11.3 11.3l1.3 1.3M3.4 12.6l1.3-1.3M11.3 4.7l1.3-1.3" stroke="currentColor" stroke-width="1.6" '
            'stroke-linecap="round"/></svg>')


def words(blocks):
    return sum(len(LINK.sub(r"\1", p).split()) for k, p in blocks if k == "p")


def build_body(lang, doc, R, C):
    t = T[lang]
    sections, cur, charts = [], None, []
    makers = {"istanbul": chart_istanbul, "days": chart_days, "shapes": chart_shapes, "twins": chart_twins,
              "holiday": chart_holiday}
    for kind, payload in doc["blocks"]:
        if kind == "h2":
            cur = {"id": SECTION_IDS[sum(1 for s in sections if s["id"])], "title": payload, "html": []}
            sections.append(cur)
            continue
        if cur is None:
            cur = {"id": None, "title": None, "html": []}
            sections.append(cur)
        if kind == "p":
            cur["html"].append(f"<p>{md_inline(payload)}</p>")
        elif kind == "refh":
            cur["html"].append(f'<p class="refh">{md_inline(payload)}</p>')
        elif kind == "ul":
            cls = "refs" if cur["id"] == "sources" else "items"
            cur["html"].append(f'<ul class="{cls}">' + "".join(f"<li>{md_inline(i)}</li>" for i in payload) + "</ul>")
        elif kind == "chart":
            charts.append(payload["id"])
            cur["html"].append(makers[payload["id"]](lang, R, C, payload["note"]))
        elif kind == "tool":
            cur["html"].append(tool(lang, R, C))
    titled = [s for s in sections if s["id"]]
    assert len(titled) == len(SECTION_IDS), f"{lang}: expected {len(SECTION_IDS)} sections, got {len(titled)}"
    assert charts == CHARTS, f"{lang}: expected charts {CHARTS}, got {charts}"
    next(s for s in sections if s["id"] == "method")["html"].append("<p>" + md_inline(t["code"].format(repo=REPO)) + "</p>")

    def render(s):
        head = f'<h2>{md_inline(s["title"])}</h2>' if s["title"] else ""
        sid = f' id="{s["id"]}"' if s["id"] else ""
        return f"<section{sid}>{head}\n" + "\n".join(s["html"]) + "\n</section>"

    split = next(i for i, s in enumerate(sections) if s["id"] == NOTES_FROM)
    return "\n".join(render(s) for s in sections[:split]), "\n".join(render(s) for s in sections[split:])


def head(lang, doc, n_words, js_name):
    t = T[lang]
    url = URL[lang]
    title = doc["title"].replace("'", "’")
    og = f"{BASE}og_{lang}.png?v={OG_VERSION}"
    article = {
        "@type": "Article", "@id": url + "#article", "url": url, "mainEntityOfPage": url, "headline": title,
        "description": t["description"], "keywords": t["keywords"], "inLanguage": lang,
        "datePublished": PUBLISHED, "dateModified": MODIFIED[lang], "wordCount": n_words,
        "image": {"@type": "ImageObject", "url": f"{BASE}og_{lang}.png", "width": 1200, "height": 630},
        "author": PERSON, "publisher": PERSON, "isPartOf": {"@type": "WebSite", "name": "Duru Ünalan", "url": SITE + "/"},
        "isBasedOn": DATASETS, "citation": CITATIONS,
        "about": [{"@type": "Thing", "name": n, "sameAs": s} for n, s in t["about"]],
    }
    article["workTranslation" if lang == "en" else "translationOfWork"] = {"@id": URL["tr" if lang == "en" else "en"] + "#article"}
    code = {"@type": "SoftwareSourceCode", "@id": REPO, "name": "sun-calendar", "codeRepository": REPO,
            "programmingLanguage": "Python", "license": "https://opensource.org/licenses/MIT", "author": PERSON}
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Duru Ünalan", "item": t["home"]},
        {"@type": "ListItem", "position": 2, "name": title, "item": url}]}
    ld = json.dumps({"@context": "https://schema.org", "@graph": [article, code, crumbs]},
                    ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t["title_tag"])}</title>
<meta name="description" content="{esc(t["description"])}">
<meta name="author" content="Duru Ünalan">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="theme-color" content="#2a1320">
<meta name="color-scheme" content="light dark">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{URL["en"]}">
<link rel="alternate" hreflang="tr" href="{URL["tr"]}">
<link rel="alternate" hreflang="x-default" href="{URL["en"]}">
<link rel="icon" href="{SITE}/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="{SITE}/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Duru Ünalan">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(t["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(t["og_alt"])}">
<meta property="og:locale" content="{t["og_locale"]}">
<meta property="og:locale:alternate" content="{t["og_locale_alt"]}">
<meta property="article:published_time" content="{PUBLISHED}">
<meta property="article:modified_time" content="{MODIFIED[lang]}">
<meta property="article:author" content="{SITE}/">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(t["description"])}">
<meta name="twitter:image" content="{og}">
<meta name="twitter:image:alt" content="{esc(t["og_alt"])}">
<link rel="stylesheet" href="/fonts/fonts.css?v=1">
<script type="application/ld+json">{ld}</script>
<style>{CSS}</style>
<script src="/sun/{js_name}" defer></script>
</head>'''


def page(lang, doc, R, C, js_name):
    t = T[lang]
    essay, notes = build_body(lang, doc, R, C)
    blocks = doc["blocks"]
    split = [i for i, b in enumerate(blocks) if b[0] == "h2"][SECTION_IDS.index(NOTES_FROM)]
    minutes = max(1, round(words(blocks[:split]) / WPM[lang]))
    ist = R["istanbul"]
    cards = [(date(ist["sep8_spring_twin"], lang), num(ist["sep8_spring_twin_uv"], lang)),
             (date(day_of(9, 8), lang), num(ist["uv_sep8"], lang))]
    tiles = "".join(f'<div class="tile"><p class="k">{esc(k)}</p><p class="n">{esc(n)}</p>'
                    f'<p class="u">{esc(t["card_unit"])}</p></div>' for k, n in cards)
    cur = {l: ' aria-current="page"' if l == lang else "" for l in ("en", "tr")}
    return head(lang, doc, words(blocks), js_name) + f'''
<body>
<header class="topbar">
  <div class="wrap">
    <a class="brand" href="{t["home"]}">duruunalan.com</a>
    <nav class="langs" aria-label="{esc(t["lang_nav"])}">
      <a href="/sun/" hreflang="en" lang="en" title="English"{cur["en"]}>EN</a>
      <a href="/sun/tr/" hreflang="tr" lang="tr" title="Türkçe"{cur["tr"]}>TR</a>
    </nav>
  </div>
</header>

<section class="hero">
  <div class="wrap">
    <div>
      <p class="eyebrow">{esc(t["eyebrow"])}</p>
      <h1>{md_inline(doc["title"])}</h1>
      <p class="dek">{md_inline(doc["dek"])}</p>
      <p class="meta"><time datetime="{PUBLISHED}">{esc(t["date"])}</time> · {esc(t["read"].format(n=minutes))}</p>
      <p class="get"><a class="btn" href="#tool">{ICON_SUN}<span>{esc(t["tool_link"])}</span></a><a class="btn" href="{REPO}">{ICON_GH}<span>{esc(t["gh"])}</span></a></p>
    </div>
    <aside class="tiles" aria-label="{esc(t["cards_aria"])}">{tiles}<p class="tnote">{esc(t["cards_note"])}</p></aside>
  </div>
</section>

<main>
<article class="essay">
<div class="wrap"><div class="col">
{essay}
</div></div>
<div class="notes"><div class="wrap"><div class="col">
{notes}
</div></div></div>
</article>
</main>

<footer><div class="wrap"><div class="col">
  <p>{esc(t["footer"])} <a href="{t["home"]}">duruunalan.com</a></p>
</div></div></footer>
</body>
</html>
'''


# ── checks ───────────────────────────────────────────────────────────────────
class Visible(HTMLParser):
    SHOWN = {"title", "aria-label", "alt", "placeholder", "label"}
    SHOWN_META = {"description", "author", "og:site_name", "og:title", "og:description", "og:image:alt",
                  "twitter:title", "twitter:description", "twitter:image:alt"}

    def __init__(self):
        super().__init__()
        self.skip, self.parts = 0, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("style", "script"):
            self.skip += 1
        if tag == "meta" and (a.get("name") or a.get("property")) in self.SHOWN_META:
            self.parts.append(a.get("content") or "")
        self.parts += [v for k, v in attrs if v and (k in self.SHOWN or (k.startswith("data-") and k != "data-lang"))]

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def expected_numbers(R, C, lang):
    """numbers and dates the essay text must quote, formatted for the language"""
    f = lambda x, d=0: num(x, lang, d)
    p = lambda share, d=0: num(share * 100, lang, d)
    ist, tk, cs, ex, sm = R["istanbul"], R["turkey"], R["countries"], R["examples"], R["summary"]
    ht = R["holiday_test"]
    ho = {r["geo"]: r for r in ht["rows"]}
    s = ist["season"]
    out = [f(ist["uv_sep8"], 1), f(ist["sep8_spring_twin_uv"], 1), date(ist["sep8_spring_twin"], lang),
           f(ist["elev_sep"]), f(ist["elev_apr"]), f(ist["ozone_apr"]), f(ist["ozone_sep"]),
           "20", f(ist["apr"], 2), f(ist["sep"], 2),
           p(1 - ist["cmf_apr"]), p(1 - ist["cmf_sep"]), p(ist["dose_sep_apr"] - 1),
           f(ist["peak"], 1), date(ist["peak_day"], lang), date(ex["istanbul_mirror"]["mirror"], lang),
           date(s["first"], lang), date(s["last"], lang), str(s["days"]), str(s["outside_summer_days"]),
           p(s["outside_summer_share"]),
           str(sum(tk[k]["sep"] > tk[k]["apr"] for k in TURKEY)),
           f(tk["Erzurum_Turkey"]["apr"], 2), f(tk["Erzurum_Turkey"]["sep"], 2), f(tk["Van_Turkey"]["sep"], 2),
           str(tk["Samsun_Turkey"]["season"]["days"]), str(tk["Van_Turkey"]["season"]["days"]),
           p(tk["Samsun_Turkey"]["season"]["outside_summer_share"], 1), p(tk["Van_Turkey"]["season"]["outside_summer_share"]),
           "60",
           str(len(C) - len(TURKEY)), f(ex["total_views"]),
           str(sum(cs[l]["peak_month"] == 6 for l in LANGS)),
           p(cs["no"]["sep_apr_cur"]), p(cs["de"]["sep_apr_cur"]),
           p(min(cs[l]["sep_apr_uv"] for l in LANGS)), p(max(cs[l]["sep_apr_uv"] for l in LANGS)),
           str(sm["country_years_below"]), str(sm["country_years"]),
           date(ex["athens"]["spring"], lang), date(ex["athens"]["autumn"], lang),
           f(ex["athens"]["uv_spring"], 2), f(ex["athens"]["uv_autumn"], 2), p(ex["athens"]["ratio"]),
           str(sm["twin_below_one"]), p(st.median(cs[l]["twin"] for l in LANGS)),
           f(sm["temp_sep_minus_apr_min"]), f(sm["temp_sep_minus_apr_max"]),
           f(R["temperature"]["Athens_Greece"][3], 1), f(R["temperature"]["Athens_Greece"][8], 1),
           f(R["temperature"]["Istanbul_Turkey"][3], 1), f(R["temperature"]["Istanbul_Turkey"][8], 1),
           str(sm["total_up"]), str(sm["total_flat"]),
           p(1 - sm["total_sep_apr_max"]), p(1 - sm["total_sep_apr_min"]), p(sm["twin_share_median"]),
           p(ex["finland"]["aug1_5_vs_july"]), p(ex["finland"]["uv_aug1_5_vs_july"]),
           p(ho["FR"]["aug_jul_cur"]), f(ht["rho"], 2), f(ht["orderings"]), p(ht["p_one_sided"], 2),
           p(1 - ho["DK"]["aug_jul_uv"]), p(1 - ho["NL"]["aug_jul_uv"]),
           date(cs["fr"]["cliff_day"], lang), p(cs["fr"]["cliff_drop"]), p(cs["fr"]["cliff_uv_drop"]),
           "70", str(int(ex["turkish_article"]["first"][:4])),
           f(R["bootstrap"])]
    # quoted dates of the French cliff interval
    a, b = cs["fr"]["cliff_ci"]
    out += [str((DAY0 + dt.timedelta(days=a)).day), date(b, lang)]
    assert ex["athens"]["spring"] == day_of(4, 20) and ex["athens"]["autumn"] == day_of(9, 14)
    assert round(ho["NO"]["aug_jul_cur"] * 3) == 1 and round(ho["DK"]["aug_jul_cur"] * 2) == 1
    assert round(ho["NL"]["aug_jul_cur"] * 4) == 3
    assert sum(tk[k]["dose_sep_apr"] < 1 for k in TURKEY) == 1 and tk["Rize_Turkey"]["dose_sep_apr"] < 1
    assert 1.5 < R["examples"]["turkish_article"]["per_day"] < 2       # "fewer than twice a day"
    assert R["examples"]["turkish_article"]["first"][:6] == "202408"     # "opened in August 2024"
    assert ist["ozone_apr"] / ist["ozone_sep"] - 1 > 0.2                 # "more than 20 percent thicker"
    assert min(tk[k]["season"]["outside_summer_share"] for k in TURKEY) > 0.6     # "more than 60 percent"
    assert min(LANGS, key=lambda l: cs[l]["sep_apr_cur"]) == "no" and max(LANGS, key=lambda l: cs[l]["sep_apr_cur"]) == "de"
    assert sm["total_down"] == 0 and sm["total_up"] + sm["total_flat"] == len(LANGS)
    assert sm["share_below_uv"] == len(LANGS) and sm["cur_below_dose"] == len(LANGS) and sm["twin_share_below_one"] == len(LANGS)
    assert all(cs[l]["aug_jul_cur"] < 0.5 for l in ("no", "fi", "sv"))           # "falls by more than half"
    assert min(cs[l]["aug_uv_share_of_peak"] for l in ("no", "fi", "sv", "fr")) > 0.7   # "more than 70 percent"
    assert all(tk[k]["dose_sep_apr"] > 0.99 for k in TURKEY)                     # Turkey: September not behind April
    assert all(cs[l]["sep_apr_dose"] < 0.85 for l in ("no", "fi", "sv", "da", "ru"))   # the north: clearly lower
    assert 0.45 < sm["sep_apr_cur_median"] < 0.55                                 # "about half"
    assert all(ho[g]["jul"] / (ho[g]["jul"] + ho[g]["aug"]) > 0.5 for g in ("DK", "NO"))   # "most holidays in July"
    return out


def check(page_html, md, R, C, lang, where):
    v = Visible()
    v.feed(page_html)
    text = " ".join(v.parts)
    for ok in ALLOWED:
        text = text.replace(ok, "")
    problems = []
    for ch in DASHES + "?":
        for m in re.finditer(re.escape(ch), text):
            problems.append(f"{where}: {ch!r} in ...{text[max(0, m.start() - 40):m.end() + 40]}...")
    for bad in ("**", "]("):
        if bad in text:
            problems.append(f"{where}: markdown left over: {bad}")
    if re.search(r"<script(?![^>]*\bsrc=)(?![^>]*application/ld\+json)", page_html):
        problems.append(f"{where}: inline script")
    prose = LINK.sub(r"\1", md).replace("’", "'")
    for n in expected_numbers(R, C, lang):
        if not re.search(r"(?<![\d.,])" + re.escape(n) + r"(?![\d]|[.,]\d)", prose):
            problems.append(f"{where}: the text does not quote {n}")
    return problems


def js_data(C):
    out = {}
    for k, c in C.items():
        s = c["season"]
        out[k] = {"n": None, "u": [round(v * 10) for v in c["uv"]], "s": [s["first"], s["last"], s["days"],
                  s["outside_summer_share"]], "a": c["apr"], "p": c["sep"], "k": c["peak"], "kd": c["peak_day"]}
    return out


def main():
    R = json.loads((ROOT / "results" / "sun.json").read_text())
    C = json.loads((ROOT / "results" / "cities.json").read_text())
    out = ROOT / "site" / "sun"
    (out / "tr").mkdir(parents=True, exist_ok=True)
    src = (ROOT / "web" / "sun.js").read_text(encoding="utf-8")
    assert "/*DATA*/null" in src
    problems = []
    for lang in ("en", "tr"):
        data = js_data(C)
        for k in data:
            data[k]["n"] = C[k][lang]
        js = src.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
        js_file = f"sun.{lang}.js"
        js_name = f"{js_file}?v={hashlib.sha256(js.encode()).hexdigest()[:10]}"
        (out / js_file).write_text(js, encoding="utf-8")
        md = (ROOT / "essay" / f"essay_{lang}.md").read_text(encoding="utf-8")
        doc = parse_md(md)
        h = page(lang, doc, R, C, js_name)
        dest = out / ("index.html" if lang == "en" else "tr/index.html")
        dest.write_text(h, encoding="utf-8")
        problems += check(h, md, R, C, lang, dest.relative_to(ROOT).as_posix())
        print(f"wrote {dest.relative_to(ROOT)} ({len(h.encode()):,} bytes, {words(doc['blocks'])} words) "
              f"and {js_file} ({len(js.encode()):,} bytes)")
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print("checks: no dashes or question marks, no markdown left, no inline scripts, every number quoted")


if __name__ == "__main__":
    main()
