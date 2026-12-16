#!/usr/bin/env python3
"""
40 · Build the one page campaign brief duruunalan.com/sun/brief/ (English) and /sun/tr/brief/ (Turkish).

Reads  results/sun.json and the helpers and styles of scripts/20_build_pages.py
Writes site/sun/brief/index.html, site/sun/tr/brief/index.html

The brief turns the findings of the essay into a September campaign plan for a sun care brand in
Türkiye, with a timing table for 12 cities and a test to measure it. Every number comes from
results/sun.json. The visible text is checked for dashes and question marks. Standard library only.
  python3 scripts/40_brief_pages.py
"""
import importlib.util
import json
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build", ROOT / "scripts" / "20_build_pages.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

SITE, REPO = B.SITE, B.REPO
URL = {"en": SITE + "/sun/brief/", "tr": SITE + "/sun/tr/brief/"}
ESSAY = {"en": "/sun/", "tr": "/sun/tr/"}
ABTEST = {"en": "/abtest/", "tr": "/abtest/tr/"}
PUBLISHED = "2026-12-17"
esc, num, date = B.esc, B.num, B.date


def facts(R, lang):
    ist, tk, sm, cs = R["istanbul"], R["turkey_summary"], R["summary"], R["countries"]
    p = lambda share: num(share * 100, lang, 0)
    twins = st.median(c["twin"] for c in cs.values())
    rows = sorted(R["turkey"].values(), key=lambda c: (-c["season"]["last"], c["season"]["first"]))
    return {
        "apr": num(ist["apr"], lang, 2), "sep": num(ist["sep"], lang, 2),
        "uv8": num(ist["uv_sep8"], lang, 1),
        "first": date(ist["season"]["first"], lang), "last": date(ist["season"]["last"], lang),
        "days": str(ist["season"]["days"]), "out": p(ist["season"]["outside_summer_share"]),
        "out_min": p(tk["outside_min"]), "cur": p(sm["sep_apr_cur_median"]), "twin": p(twins),
        "n_lang": str(sm["n"]), "dose": p(ist["dose_sep_apr"] - 1),
        "end_min": date(min(c["season"]["last"] for c in rows), lang),
        "end_max": date(max(c["season"]["last"] for c in rows), lang),
        "rows": rows,
    }


def text(lang, F):
    if lang == "en":
        return {
            "title_tag": "The September sun gap: a campaign brief for sun care in Türkiye",
            "description": "A one page campaign brief from 20 years of UV data: why September is a second sun season "
                           "in Türkiye, when to run it city by city and how to test it.",
            "eyebrow": "Campaign brief · Sun care in Türkiye",
            "h1": "Sell sun protection by the sun’s calendar",
            "dek": "A one page brief built on my essay The sun keeps its own calendar. It turns its findings into a "
                   "September campaign for a sun care or daily skincare brand, with a test that shows whether it works.",
            "meta": "17 December 2026 · Independent work, not made for any brand",
            "tiles": [("Istanbul, noon UV in September", F["sep"], f"April: {F['apr']}"),
                      ("Protection days outside summer", F["out"] + "%", f"Istanbul, {F['days']} days a year"),
                      ("September curiosity vs April", F["cur"] + "%", f"median of {F['n_lang']} languages")],
            "lang_nav": "Language", "home": SITE + "/",
            "btn_essay": "Read the essay", "btn_code": "See the code on GitHub",
            "sections": [
                ("The insight", [
                    ("ul", [
                        f"**The sun does not end with summer.** In Istanbul the noon UV index on a clear day averages "
                        f"{F['sep']} in September and {F['apr']} in April. With clouds counted, September’s daily dose is "
                        f"{F['dose']}% higher.",
                        f"**Most protection days fall outside summer.** In Istanbul the UV index is 3 or more from "
                        f"{F['first']} to {F['last']}, {F['days']} days a year. {F['out']}% of them fall outside June, July "
                        f"and August, and in all 12 cities in Türkiye the share is above {F['out_min']}%.",
                        f"**Interest leaves with the holidays.** In {F['n_lang']} languages, September curiosity about "
                        f"sunscreen is a median {F['cur']}% of April’s. On days with the same UV, autumn curiosity is "
                        f"{F['twin']}% of spring’s. The fall follows the holiday calendar, not the weather."]),
                    ("p", "So the category talks loudest when people pack for the beach and goes quiet while the sun "
                          "is still strong. September is an open space."),
                ]),
                ("The idea: a second sun season", [
                    ("p", "September is the month people go back to their routines: work, school, the morning "
                          "skincare steps. A daily moisturiser with SPF fits that routine better than a beach bottle."),
                    ("quote", "Same sun as April. Same protection."),
                    ("p", "The message does not need fear. It needs one fact people do not expect, and the UV index "
                          "that is already in every weather app."),
                ]),
                ("Three moves", [
                    ("ol", [
                        f"**Start with the sun, not the holidays.** Begin spring communication in each city on the day "
                        f"its UV index passes 3. In Istanbul that is {F['first']}.",
                        "**Run a September flight.** From the first week of September, show the back to routine "
                        "creative in pharmacies, online stores and social media, and serve digital ads only on days when "
                        "the city’s forecast UV index is 3 or more.",
                        f"**Stop by the sun.** End spend in each city when its UV season ends, between {F['end_min']} "
                        f"and {F['end_max']} in the 12 cities below, instead of when the holidays end."]),
                ]),
                ("When to run it, city by city", [("table", None),
                    ("note", "KNMI TEMIS satellite data, 2005 to 2024 average. Season: days when the noon UV index on "
                             "a clear day is 3 or more.")]),
                ("How we would know it worked", [
                    ("p", "Run it as a geo test, the same logic as an A/B test with cities or stores in place of users."),
                    ("ul", [
                        "**Design.** Pair similar cities or store groups by size and past September sales. In each pair "
                        "one gets the September flight at random, the other is the control.",
                        "**Main metric.** SPF units sold from September to October, compared with the same weeks last "
                        "year, test against control (difference in differences).",
                        f"**Health metric.** The brand’s own twin day ratio: autumn interest divided by spring interest "
                        f"on days with the same UV, from search, sales or social data. In the open data it is {F['twin']}%. "
                        f"The goal is to raise it year on year.",
                        "**Guardrails.** Total category sales, so the flight does not only pull summer sales into autumn, "
                        "and the cost per extra unit.",
                        "**Decision rule.** Write down the minimum lift worth the cost before launch, and size the test "
                        "for it. Twelve cities are few, so store level data gives the test more power."]),
                    ("p_link", "I used the same approach when I reanalysed a 90,189 player A/B test: "),
                ]),
                ("What this brief cannot tell", [
                    ("ul", [
                        "Curiosity in Türkiye could not be measured with open data. The Turkish Wikipedia article on "
                        "sunscreen is read fewer than twice a day. A brand’s own data is the first thing to check.",
                        "Reading about sunscreen is not buying it. The test above is there to measure sales directly.",
                        "The UV values are for noon on a clear day. Clouds lower UV, but in Türkiye they do not make "
                        "September weaker than April."]),
                ]),
            ],
            "abtest_link": "the A/B test essay",
            "th": ["City", "Season starts", "Season ends", "Days", "Outside summer", "Sept. UV"],
            "footer": "By Duru Ünalan, December 2026. An independent brief built on open data. It is not affiliated "
                      "with any brand.",
        }
    return {
        "title_tag": "Eylül güneşi açığı: Türkiye’de güneş koruma için kampanya önerisi",
        "description": "20 yıllık UV verisinden tek sayfalık bir kampanya önerisi: eylül neden ikinci bir güneş "
                       "mevsimi, şehir şehir ne zaman yapılmalı ve nasıl test edilir.",
        "eyebrow": "Kampanya önerisi · Türkiye’de güneş koruma",
        "h1": "Güneş korumayı güneşin takvimiyle sat",
        "dek": "Güneşin takvimi bizimkinden farklı yazıma dayanan tek sayfalık bir öneri. Yazının bulgularını bir "
               "güneş koruma ya da günlük cilt bakımı markası için eylül kampanyasına ve işe yarayıp yaramadığını "
               "gösterecek bir teste dönüştürüyor.",
        "meta": "17 Aralık 2026 · Bağımsız bir çalışma, bir marka için yapılmadı",
        "tiles": [("İstanbul, eylülde öğle UV’si", F["sep"], f"Nisan: {F['apr']}"),
                  ("Yaz dışındaki koruma günleri", "%" + F["out"], f"İstanbul, yılda {F['days']} gün"),
                  ("Eylül merakı, nisana göre", "%" + F["cur"], f"{F['n_lang']} dilin medyanı")],
        "lang_nav": "Dil", "home": SITE + "/tr",
        "btn_essay": "Yazıyı oku", "btn_code": "Kodu GitHub’da gör",
        "sections": [
            ("Bulgu", [
                ("ul", [
                    f"**Güneş yazla bitmiyor.** İstanbul’da açık bir günde öğle UV indeksi eylülde ortalama {F['sep']}, "
                    f"nisanda {F['apr']}. Bulutlar da hesaba katılınca eylülün günlük dozu yüzde {F['dose']} daha yüksek.",
                    f"**Koruma günlerinin çoğu yaz dışında.** İstanbul’da UV indeksi {F['first']} ile {F['last']} "
                    f"arasında 3 ya da üzerinde, yılda {F['days']} gün. Bunların yüzde {F['out']}’i haziran, temmuz ve "
                    f"ağustos dışında. Türkiye’deki 12 şehrin hepsinde bu pay yüzde {F['out_min']}’in üzerinde.",
                    f"**İlgi tatille birlikte gidiyor.** {F['n_lang']} dilde güneş kremine eylülde duyulan merak, "
                    f"medyanda nisandakinin yüzde {F['cur']}’i. UV’nin aynı olduğu günlerde sonbahar merakı ilkbaharın "
                    f"yüzde {F['twin']}’i. Düşüş havayı değil, tatil takvimini izliyor."]),
                ("p", "Yani kategori insanlar plaj çantasını hazırlarken en yüksek sesle konuşuyor, güneş hâlâ "
                      "güçlüyken susuyor. Eylül boş bir alan."),
            ]),
            ("Fikir: ikinci güneş mevsimi", [
                ("p", "Eylül, insanların rutinlerine döndüğü ay: iş, okul, sabahki cilt bakımı adımları. SPF’li günlük "
                      "bir nemlendirici bu rutine bir plaj şişesinden daha iyi oturuyor."),
                ("quote", "Nisandakiyle aynı güneş. Aynı koruma."),
                ("p", "Mesajın korkuya ihtiyacı yok. İnsanların beklemediği tek bir bilgiye ve zaten her hava durumu "
                      "uygulamasında duran UV indeksine ihtiyacı var."),
            ]),
            ("Üç hamle", [
                ("ol", [
                    f"**Tatille değil, güneşle başla.** İlkbahar iletişimini her şehirde UV indeksinin 3’ü geçtiği gün "
                    f"başlat. İstanbul’da bu gün {F['first']}.",
                    "**Eylülde bir dalga yap.** Eylülün ilk haftasından itibaren rutine dönüş kreatifini eczanelerde, online "
                    "mağazalarda ve sosyal medyada göster. Dijital reklamları yalnızca şehrin UV tahmininin 3 ya da "
                    "üzerinde olduğu günlerde yayınla.",
                    f"**Güneşle bitir.** Harcamayı tatil bittiğinde değil, şehrin UV mevsimi bittiğinde kes. Aşağıdaki "
                    f"12 şehirde bu tarih {F['end_min']} ile {F['end_max']} arasında."]),
            ]),
            ("Şehir şehir ne zaman", [("table", None),
                ("note", "KNMI TEMIS uydu verisi, 2005 ile 2024 ortalaması. Mevsim: açık bir günde öğle UV indeksinin "
                         "3 ya da üzerinde olduğu günler.")]),
            ("İşe yaradığını nasıl anlarız", [
                ("p", "Bunu bir coğrafi test olarak yürüt. Mantığı bir A/B testiyle aynı, yalnızca kullanıcıların "
                      "yerinde şehirler ya da mağazalar var."),
                ("ul", [
                    "**Tasarım.** Benzer şehirleri ya da mağaza gruplarını büyüklüğe ve geçmiş eylül satışlarına göre "
                    "eşleştir. Her çiftte biri rastgele eylül dalgasını alsın, diğeri kontrol olsun.",
                    "**Ana metrik.** Eylül ve ekimde satılan SPF’li ürün adedi, geçen yılın aynı haftalarıyla "
                    "karşılaştırılarak, test ve kontrol arasında (farkların farkı).",
                    f"**Sağlık metriği.** Markanın kendi ikiz gün oranı: aynı UV’deki günlerde sonbahar ilgisinin "
                    f"ilkbahar ilgisine oranı, arama, satış ya da sosyal medya verisinden. Açık veride bu oran yüzde "
                    f"{F['twin']}. Hedef, onu her yıl yükseltmek.",
                    "**Koruma metrikleri.** Toplam kategori satışı, dalga yalnızca yaz satışlarını sonbahara "
                    "kaydırmasın diye, ve fazladan satılan her ürünün maliyeti.",
                    "**Karar kuralı.** Maliyete değecek en küçük artışı yayından önce yaz ve testi ona göre boyutlandır. "
                    "On iki şehir az, mağaza düzeyinde veri teste daha çok güç verir."]),
                ("p_link", "Aynı yaklaşımı 90.189 oyunculu bir A/B testini yeniden analiz ederken kullandım: "),
            ]),
            ("Bu önerinin söyleyemedikleri", [
                ("ul", [
                    "Türkiye’deki merak açık veriyle ölçülemedi. Türkçe Vikipedi’deki güneş kremi maddesi günde "
                    "ikiden az okunuyor. İlk bakılacak şey markanın kendi verisi.",
                    "Güneş kremi hakkında okumak onu satın almak değil. Yukarıdaki test satışı doğrudan ölçmek için var.",
                    "UV değerleri açık bir günde öğle saati için. Bulutlar UV’yi düşürüyor ama Türkiye’de eylülü "
                    "nisandan zayıf yapmıyor."]),
            ]),
        ],
        "abtest_link": "A/B testi yazısı",
        "th": ["Şehir", "Mevsim başı", "Mevsim sonu", "Gün", "Yaz dışı", "Eylül UV"],
        "footer": "Duru Ünalan, Aralık 2026. Açık verilere dayanan bağımsız bir öneri. Hiçbir markayla bağlantısı yok.",
    }


def table(lang, F, t):
    rows = []
    for c in F["rows"]:
        s = c["season"]
        share = num(s["outside_summer_share"] * 100, lang, 0)
        rows.append([c[lang], date(s["first"], lang), date(s["last"], lang), str(s["days"]),
                     (f"{share}%" if lang == "en" else f"%{share}"), num(c["sep"], lang, 1)])
    return B.table(t["th"], rows, [3, 4, 5])


def section(lang, F, t, title, blocks):
    out = [f"<h2>{esc(title)}</h2>"]
    for kind, val in blocks:
        if kind == "p":
            out.append(f"<p>{B.md_inline(val)}</p>")
        elif kind == "p_link":
            out.append(f'<p>{esc(val)}<a href="{ABTEST[lang]}">{esc(t["abtest_link"])}</a>.</p>')
        elif kind in ("ul", "ol"):
            out.append(f'<{kind} class="items">' + "".join(f"<li>{B.md_inline(x)}</li>" for x in val) + f"</{kind}>")
        elif kind == "quote":
            out.append(f'<p class="pull">{esc(val)}</p>')
        elif kind == "table":
            out.append(f'<div class="fig">{table(lang, F, t)}')
        elif kind == "note":
            out.append(f'<p class="src">{esc(val)}</p></div>')
    return "\n".join(out)


EXTRA_CSS = """
.pull{font:italic 500 clamp(24px,3vw,32px)/1.3 var(--serif);border-left:3px solid var(--s1);padding:4px 0 4px 20px;margin:1.4em 0}
ol.items li::marker{font-weight:700}
.tile .u{font-size:14px}
.essay .fig{padding-bottom:16px}
"""


def page(lang, R):
    F = facts(R, lang)
    t = text(lang, F)
    url = URL[lang]
    other = "tr" if lang == "en" else "en"
    og = f"{SITE}/sun/og_{lang}.png?v={B.OG_VERSION}"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "@id": url + "#brief", "url": url, "headline": t["h1"], "description": t["description"],
         "inLanguage": lang, "datePublished": PUBLISHED, "dateModified": PUBLISHED,
         "author": B.PERSON, "publisher": B.PERSON, "isBasedOn": SITE + ESSAY[lang],
         "image": f"{SITE}/sun/og_{lang}.png",
         ("workTranslation" if lang == "en" else "translationOfWork"): {"@id": URL[other] + "#brief"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Duru Ünalan", "item": t["home"]},
            {"@type": "ListItem", "position": 2, "name": B.T[lang]["title_tag"].split(":")[0], "item": SITE + ESSAY[lang]},
            {"@type": "ListItem", "position": 3, "name": t["h1"], "item": url}]}]}
    ld = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    tiles = "".join(f'<div class="tile"><p class="k">{esc(k)}</p><p class="n">{esc(n)}</p><p class="u">{esc(u)}</p></div>'
                    for k, n, u in t["tiles"])
    body = "\n".join(section(lang, F, t, title, blocks) for title, blocks in t["sections"])
    cur = {l: ' aria-current="page"' if l == lang else "" for l in ("en", "tr")}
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
<meta property="og:title" content="{esc(t["h1"])}">
<meta property="og:description" content="{esc(t["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(B.T[lang]["og_alt"])}">
<meta property="og:locale" content="{B.T[lang]["og_locale"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(t["h1"])}">
<meta name="twitter:description" content="{esc(t["description"])}">
<meta name="twitter:image" content="{og}">
<link rel="stylesheet" href="/fonts/fonts.css?v=1">
<script type="application/ld+json">{ld}</script>
<style>{B.CSS}{EXTRA_CSS}</style>
</head>
<body>
<header class="topbar">
  <div class="wrap">
    <a class="brand" href="{t["home"]}">duruunalan.com</a>
    <nav class="langs" aria-label="{esc(t["lang_nav"])}">
      <a href="/sun/brief/" hreflang="en" lang="en" title="English"{cur["en"]}>EN</a>
      <a href="/sun/tr/brief/" hreflang="tr" lang="tr" title="Türkçe"{cur["tr"]}>TR</a>
    </nav>
  </div>
</header>

<section class="hero">
  <div class="wrap">
    <div>
      <p class="eyebrow">{esc(t["eyebrow"])}</p>
      <h1>{esc(t["h1"])}</h1>
      <p class="dek">{esc(t["dek"])}</p>
      <p class="meta">{esc(t["meta"])}</p>
      <p class="get"><a class="btn" href="{ESSAY[lang]}">{B.ICON_SUN}<span>{esc(t["btn_essay"])}</span></a><a class="btn" href="{REPO}">{B.ICON_GH}<span>{esc(t["btn_code"])}</span></a></p>
    </div>
    <aside class="tiles">{tiles}</aside>
  </div>
</section>

<main>
<article class="essay">
<div class="wrap"><div class="col">
{body}
</div></div>
</article>
</main>

<footer><div class="wrap"><div class="col">
  <p>{esc(t["footer"])} <a href="{t["home"]}">duruunalan.com</a></p>
</div></div></footer>
</body>
</html>
'''


def check(h, lang):
    v = B.Visible()
    v.feed(h)
    shown = " ".join(v.parts)
    bad = [ch for ch in B.DASHES + "?" if ch in shown]
    if bad:
        i = min(shown.find(ch) for ch in bad if ch in shown)
        sys.exit(f"{lang}: dash or question mark in visible text: …{shown[max(0, i - 60):i + 20]}…")


def main():
    R = json.loads((ROOT / "results" / "sun.json").read_text(encoding="utf-8"))
    for lang, rel in (("en", "site/sun/brief/index.html"), ("tr", "site/sun/tr/brief/index.html")):
        h = page(lang, R)
        check(h, lang)
        dest = ROOT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(h, encoding="utf-8")
        print("wrote", dest.relative_to(ROOT), len(h), "bytes")


if __name__ == "__main__":
    main()
