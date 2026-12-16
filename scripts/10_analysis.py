#!/usr/bin/env python3
"""
10 · Every number in the essay "The sun keeps its own calendar" / "Güneşin takvimi bizimkinden farklı".

Reads   data/temis/*.dat          TEMIS v2.0 UV overpass files, one per city (KNMI/ESA)
        data/pv, data/redir       daily Wikipedia pageviews of the sunscreen article and its redirects
        data/agg                  daily pageviews of each language edition as a whole
        data/temp                 daily mean temperature, ERA5 through Open-Meteo
        data/eurostat             Eurostat tour_dem_ttmd, trips by month of departure
Writes  results/sun.json          all numbers the pages quote
        results/cities.json       the 365 day UV calendar of each city, for the city tool

Standard library only. The bootstrap uses a fixed seed, so every run gives the same numbers.
  python scripts/10_analysis.py
"""
import datetime as dt
import itertools
import json
import math
import random
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "results"
UV_YEARS = (2005, 2024)          # 20 full years of clear sky noon UV
CUR_YEARS = (2016, 2025)         # full years of pageviews
LATE_START = {"el": 2021, "he": 2021, "ru": 2021}   # article created or turned into an article in late 2020
BOOT = 1000
SEED = 20261213
BASE = dt.date(2023, 1, 1)       # any non leap year, used to turn a day index into a date

# language edition -> city whose sun stands for its readers
LANGS = {"el": "Athens_Greece", "it": "Rome_Italy", "he": "Tel_Aviv_Israel", "fr": "Paris_France",
         "cs": "Prague_CzechRepublic", "de": "Berlin_Germany", "nl": "Amsterdam_Netherlands",
         "da": "Copenhagen_Denmark", "ru": "Moscow_Russia", "sv": "Stockholm_Sweden", "fi": "Helsinki_Finland",
         "no": "Oslo_Norway"}
ASIA = {"ko": "Seoul_South_Korea", "ja": "Tokyo_Japan"}
EUROSTAT_GEO = {"el": "EL", "it": "IT", "fr": "FR", "cs": "CZ", "de": "DE", "nl": "NL", "da": "DK", "sv": "SE",
                "fi": "FI", "no": "NO"}
TURKEY = ["Istanbul_Turkey", "Ankara_Turkey", "Izmir_Turkey", "Antalya_Turkey", "Adana_Turkey", "Mugla_Turkey",
          "Kayseri_Turkey", "Mardin_Turkey", "Van_Turkey", "Erzurum_Turkey", "Samsun_Turkey", "Rize_Turkey"]
NAMES = {  # city file -> (Turkish name, English name, Turkish country, English country)
    "Adana_Turkey": ("Adana", "Adana", "Türkiye", "Türkiye"), "Ankara_Turkey": ("Ankara", "Ankara", "Türkiye", "Türkiye"),
    "Antalya_Turkey": ("Antalya", "Antalya", "Türkiye", "Türkiye"), "Erzurum_Turkey": ("Erzurum", "Erzurum", "Türkiye", "Türkiye"),
    "Istanbul_Turkey": ("İstanbul", "Istanbul", "Türkiye", "Türkiye"), "Izmir_Turkey": ("İzmir", "Izmir", "Türkiye", "Türkiye"),
    "Kayseri_Turkey": ("Kayseri", "Kayseri", "Türkiye", "Türkiye"), "Mardin_Turkey": ("Mardin", "Mardin", "Türkiye", "Türkiye"),
    "Mugla_Turkey": ("Muğla", "Mugla", "Türkiye", "Türkiye"), "Rize_Turkey": ("Rize", "Rize", "Türkiye", "Türkiye"),
    "Samsun_Turkey": ("Samsun", "Samsun", "Türkiye", "Türkiye"), "Van_Turkey": ("Van", "Van", "Türkiye", "Türkiye"),
    "Amsterdam_Netherlands": ("Amsterdam", "Amsterdam", "Hollanda", "Netherlands"),
    "Athens_Greece": ("Atina", "Athens", "Yunanistan", "Greece"),
    "Barcelona_Spain": ("Barselona", "Barcelona", "İspanya", "Spain"),
    "Belgrade_Serbia": ("Belgrad", "Belgrade", "Sırbistan", "Serbia"),
    "Berlin_Germany": ("Berlin", "Berlin", "Almanya", "Germany"),
    "Bern_Switzerland": ("Bern", "Bern", "İsviçre", "Switzerland"),
    "Bratislava_Slovakia": ("Bratislava", "Bratislava", "Slovakya", "Slovakia"),
    "Uccle_Belgium": ("Brüksel", "Brussels", "Belçika", "Belgium"),
    "Bucharest_Romania": ("Bükreş", "Bucharest", "Romanya", "Romania"),
    "Budapest_Hungary": ("Budapeşte", "Budapest", "Macaristan", "Hungary"),
    "Copenhagen_Denmark": ("Kopenhag", "Copenhagen", "Danimarka", "Denmark"),
    "Dublin_Ireland": ("Dublin", "Dublin", "İrlanda", "Ireland"),
    "Edinburgh_GreatBritain": ("Edinburgh", "Edinburgh", "Birleşik Krallık", "United Kingdom"),
    "Helsinki_Finland": ("Helsinki", "Helsinki", "Finlandiya", "Finland"),
    "Kiev_Ukraine": ("Kiev", "Kyiv", "Ukrayna", "Ukraine"),
    "Lisbon_Portugal": ("Lizbon", "Lisbon", "Portekiz", "Portugal"),
    "Ljubljana_Slovenia": ("Ljubljana", "Ljubljana", "Slovenya", "Slovenia"),
    "London_GreatBritain": ("Londra", "London", "Birleşik Krallık", "United Kingdom"),
    "Lyon_France": ("Lyon", "Lyon", "Fransa", "France"),
    "Madrid_Spain": ("Madrid", "Madrid", "İspanya", "Spain"),
    "Malaga_Spain": ("Malaga", "Malaga", "İspanya", "Spain"),
    "Moscow_Russia": ("Moskova", "Moscow", "Rusya", "Russia"),
    "Nicosia_Cyprus": ("Lefkoşa", "Nicosia", "Kıbrıs", "Cyprus"),
    "Oslo_Norway": ("Oslo", "Oslo", "Norveç", "Norway"),
    "Paris_France": ("Paris", "Paris", "Fransa", "France"),
    "Prague_CzechRepublic": ("Prag", "Prague", "Çekya", "Czechia"),
    "Riga_Latvia": ("Riga", "Riga", "Letonya", "Latvia"),
    "Rome_Italy": ("Roma", "Rome", "İtalya", "Italy"),
    "Seoul_South_Korea": ("Seul", "Seoul", "Güney Kore", "South Korea"),
    "Sofia_Bulgaria": ("Sofya", "Sofia", "Bulgaristan", "Bulgaria"),
    "Stockholm_Sweden": ("Stockholm", "Stockholm", "İsveç", "Sweden"),
    "Tallinn_Estonia": ("Tallinn", "Tallinn", "Estonya", "Estonia"),
    "Tel_Aviv_Israel": ("Tel Aviv", "Tel Aviv", "İsrail", "Israel"),
    "Thessaloniki_Greece": ("Selanik", "Thessaloniki", "Yunanistan", "Greece"),
    "Tokyo_Japan": ("Tokyo", "Tokyo", "Japonya", "Japan"),
    "Valencia_Spain": ("Valensiya", "Valencia", "İspanya", "Spain"),
    "Venice_Italy": ("Venedik", "Venice", "İtalya", "Italy"),
    "Vienna_Austria": ("Viyana", "Vienna", "Avusturya", "Austria"),
    "Vilnius_Lithuania": ("Vilnius", "Vilnius", "Litvanya", "Lithuania"),
    "Warsaw_Poland": ("Varşova", "Warsaw", "Polonya", "Poland"),
    "Zagreb_Croatia": ("Zagreb", "Zagreb", "Hırvatistan", "Croatia"),
}
MONTH_START = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365]   # 0 based day index
SUMMER = range(151, 243)          # 1 June to 31 August


# ── helpers ──────────────────────────────────────────────────────────────────
def day_index(t):
    """0..364 for a date, 29 February folded into 28 February"""
    n = t.timetuple().tm_yday - 1
    if t.year % 4 == 0 and t.month > 2:
        n -= 1
    return min(n, 58) if (t.month == 2 and t.day == 29) else n


def as_date(i):
    return BASE + dt.timedelta(days=i)


def circ_mean(v, i, w):
    h = w // 2
    return sum(v[(i + k) % 365] for k in range(-h, h + 1)) / (2 * h + 1)


def smooth(v, w):
    return [circ_mean(v, i, w) for i in range(365)]


def month_mean(v, m):
    return st.mean(v[MONTH_START[m - 1]:MONTH_START[m]])


def window_mean(v, i, n=7):
    return st.mean(v[(i + k) % 365] for k in range(n))


def rnd(x, d=3):
    return None if x is None else round(x, d)


# ── sun ──────────────────────────────────────────────────────────────────────
def read_temis(city):
    rows = []
    for line in open(DATA / "temis" / f"{city}.dat"):
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        t = dt.date(int(p[0][:4]), int(p[0][4:6]), int(p[0][6:8]))
        if UV_YEARS[0] <= t.year <= UV_YEARS[1]:
            rows.append((t, float(p[1]), float(p[3]), float(p[5]), float(p[16])))
    return rows        # date, clear sky noon UV index, clear sky dose, cloud modified dose, ozone


def lat_lon(city):
    for line in open(DATA / "temis" / f"{city}.dat"):
        if line.startswith("# Station lon, lat"):
            lon, lat = (float(x) for x in line.split("=")[1].split(","))
            return lat, lon


def sun_climate(city):
    rows = read_temis(city)
    uvi, oz = [[] for _ in range(365)], [[] for _ in range(365)]
    clear_m, cloud_m = [[] for _ in range(12)], [[] for _ in range(12)]
    for t, u, dcf, dcc, o in rows:
        i = day_index(t)
        if u >= 0:
            uvi[i].append(u)
        if o > 0:
            oz[i].append(o)
        if dcf >= 0 and dcc >= 0:
            clear_m[t.month - 1].append(dcf)
            cloud_m[t.month - 1].append(dcc)
    raw = [st.mean(a) for a in uvi]
    ozone = [st.mean(a) for a in oz]
    has_cloud = all(len(a) > 100 for a in cloud_m)
    cloud = {"cmf": [rnd(sum(c) / sum(f), 3) for c, f in zip(cloud_m, clear_m)],
             "dose": [rnd(st.mean(c), 3) for c in cloud_m]} if has_cloud else None
    return raw, ozone, cloud


def grid_elevation(city):
    for line in open(DATA / "temis" / f"{city}.dat"):
        if line.startswith("# Grid cell average elevation"):
            return int(line.split("=")[1].split("(")[0])


def season(uv7):
    days = [i for i in range(365) if uv7[i] >= 3]
    if not days:
        return None
    outside = [i for i in days if i not in SUMMER]
    return {"days": len(days), "first": days[0], "last": days[-1],
            "outside_summer_days": len(outside), "outside_summer_share": rnd(len(outside) / len(days), 4)}


def twin(uv7, i, start, stop):
    """the day in start..stop whose UV is closest to day i"""
    return min(range(start, stop), key=lambda j: abs(uv7[j] - uv7[i]))


def solar_declination(t):
    """the sun's declination in degrees at a UTC time, NOAA formulas after Meeus (error well below 0.01 degree)"""
    jd = (t - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400 + 2451545.0
    T = (jd - 2451545.0) / 36525
    L0 = (280.46646 + T * (36000.76983 + 0.0003032 * T)) % 360
    M = math.radians(357.52911 + T * (35999.05029 - 0.0001537 * T))
    C = (math.sin(M) * (1.914602 - T * (0.004817 + 0.000014 * T)) + math.sin(2 * M) * (0.019993 - 0.000101 * T)
         + math.sin(3 * M) * 0.000289)
    om = math.radians(125.04 - 1934.136 * T)
    lam = math.radians(L0 + C - 0.00569 - 0.00478 * math.sin(om))
    eps = math.radians(23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60
                       + 0.00256 * math.cos(om))
    return math.degrees(math.asin(math.sin(eps) * math.sin(lam)))


def noon_elevation(lat, lon, i):
    """height of the noon sun above the horizon on day index i, in degrees, averaged over the UV years"""
    d = as_date(i)
    out = []
    for y in range(UV_YEARS[0], UV_YEARS[1] + 1):
        t = dt.datetime(y, d.month, d.day, 12) - dt.timedelta(hours=lon / 15)
        out.append(90 - abs(lat - solar_declination(t)))
    return st.mean(out)


# ── curiosity ────────────────────────────────────────────────────────────────
def pageviews(lang):
    s = dict(json.load(open(DATA / "pv" / f"sunscreen_{lang}.json"))["daily"])
    p = DATA / "redir" / f"sunscreen_{lang}.json"
    if p.exists():
        for series in json.load(open(p))["redirects"].values():
            for k, v in series.items():
                s[k] = s.get(k, 0) + v
    return s


def year_shape(s, y, clip=True):
    """one year of daily views, as a share of that year's mean; single day spikes clipped"""
    vals, cnt = [0.0] * 365, [0] * 365
    t = dt.date(y, 1, 1)
    while t.year == y:
        i = day_index(t)
        vals[i] += s.get(t.strftime("%Y%m%d"), 0)
        cnt[i] += 1
        t += dt.timedelta(days=1)
    vals = [v / c for v, c in zip(vals, cnt)]
    if clip:
        out = []
        for i in range(365):
            win = sorted(vals[max(0, i - 14):i + 15])
            out.append(min(vals[i], 4 * win[len(win) // 2] + 3))
        vals = out
    m = st.mean(vals)
    return [v / m for v in vals]


def year_shape_share(s, agg, y):
    """like year_shape, but each day is first divided by the reads of the whole language edition that day"""
    r = [a / b for a, b in zip(year_shape(s, y), year_shape(agg, y, clip=False))]
    m = st.mean(r)
    return [v / m for v in r]


def typical_year(shapes):
    return [st.median(col) for col in zip(*shapes)]


def cliff(cur, uv, lo=181, hi=273):
    """the week with the steepest fall against the week before, between 1 July and 30 September"""
    best = min(range(lo, hi + 1), key=lambda i: window_mean(cur, i) / window_mean(cur, i - 7))
    return best, window_mean(cur, best) / window_mean(cur, best - 7), window_mean(uv, best) / window_mean(uv, best - 7)


def twin_ratio(cur7, uv7):
    peak = max(range(365), key=lambda i: uv7[i])
    spring = [i for i in range(0, peak - 20) if uv7[i] >= 3]          # at least 21 days before the peak
    ratios = [cur7[twin(uv7, s, peak + 21, 365)] / cur7[s] for s in spring]
    return st.median(ratios), spring[0], spring[-1]


# ── main ─────────────────────────────────────────────────────────────────────
def main():
    rng = random.Random(SEED)
    R = {"uv_years": list(UV_YEARS), "cur_years": list(CUR_YEARS), "bootstrap": BOOT}

    # 1. the sun's calendar of every city
    cities, uv_of = {}, {}
    for city, (tr, en, ctr, cen) in NAMES.items():
        raw, ozone, cloud = sun_climate(city)
        uv7 = smooth(raw, 7)
        uv_of[city] = uv7
        lat, lon = lat_lon(city)
        se = season(uv7)
        apr, sep = month_mean(raw, 4), month_mean(raw, 9)
        c = {"tr": tr, "en": en, "country_tr": ctr, "country_en": cen, "lat": lat, "lon": lon,
             "uv": [round(x, 1) for x in uv7], "month": [rnd(month_mean(raw, m), 4) for m in range(1, 13)],
             "apr": rnd(apr, 4), "sep": rnd(sep, 4), "may": rnd(month_mean(raw, 5), 4), "aug": rnd(month_mean(raw, 8), 4),
             "peak": rnd(max(uv7), 4), "elevation": grid_elevation(city), "peak_day": max(range(365), key=lambda i: uv7[i]), "season": se,
             "ozone_apr": rnd(month_mean(ozone, 4), 1), "ozone_sep": rnd(month_mean(ozone, 9), 1),
             "elev_apr": rnd(st.mean(noon_elevation(lat, lon, i) for i in range(90, 120)), 2),
             "elev_sep": rnd(st.mean(noon_elevation(lat, lon, i) for i in range(243, 273)), 2)}
        if cloud:
            c["cmf_apr"], c["cmf_sep"] = cloud["cmf"][3], cloud["cmf"][8]
            c["dose_sep_apr"] = rnd(cloud["dose"][8] / cloud["dose"][3], 3)
        cities[city] = c
    R["turkey"] = {k: {x: cities[k][x] for x in ("tr", "en", "apr", "sep", "may", "aug", "peak", "season",
                                                  "cmf_apr", "cmf_sep", "dose_sep_apr", "peak_day", "elevation",
                                                  "month")} for k in TURKEY}
    ist = cities["Istanbul_Turkey"]
    R["istanbul"] = {x: ist[x] for x in ("apr", "sep", "may", "aug", "peak", "season", "ozone_apr", "ozone_sep",
                                         "elev_apr", "elev_sep", "cmf_apr", "cmf_sep", "dose_sep_apr", "month",
                                         "peak_day", "lat")}
    # the week Turkish schools opened in 2025 (8 September) and the day the UV of spring equals it
    i8 = day_index(dt.date(2025, 9, 8))
    R["istanbul"]["uv_sep8"] = rnd(uv_of["Istanbul_Turkey"][i8], 4)
    R["istanbul"]["sep8_spring_twin"] = twin(uv_of["Istanbul_Turkey"], i8, 0, ist["peak_day"])
    R["istanbul"]["sep8_spring_twin_uv"] = rnd(uv_of["Istanbul_Turkey"][R["istanbul"]["sep8_spring_twin"]], 4)
    ts = [c for k, c in cities.items() if k in TURKEY]
    R["turkey_summary"] = {
        "sep_ge_apr": sum(1 for c in ts if c["sep"] >= c["apr"] - 0.05),
        "sep_minus_apr_min": rnd(min(c["sep"] - c["apr"] for c in ts), 2),
        "sep_minus_apr_max": rnd(max(c["sep"] - c["apr"] for c in ts), 2),
        "dose_sep_apr_min": rnd(min(c["dose_sep_apr"] for c in ts), 3),
        "dose_sep_apr_max": rnd(max(c["dose_sep_apr"] for c in ts), 3),
        "season_days_min": min(c["season"]["days"] for c in ts), "season_days_max": max(c["season"]["days"] for c in ts),
        "outside_min": min(c["season"]["outside_summer_share"] for c in ts),
        "outside_max": max(c["season"]["outside_summer_share"] for c in ts),
    }

    # 2. temperature, ERA5 through Open-Meteo
    temps = {}
    for f in sorted((DATA / "temp").glob("*.json")):
        d = json.load(open(f))
        acc = [[] for _ in range(12)]
        for t, v in zip(d["time"], d["tmean"]):
            if v is not None and UV_YEARS[0] <= int(t[:4]) <= UV_YEARS[1]:
                acc[int(t[5:7]) - 1].append(v)
        temps[f.stem] = [rnd(st.mean(a), 2) for a in acc]
    R["temperature"] = temps

    # 3. curiosity: Wikipedia readers of the sunscreen article
    eurostat = holiday_months()
    countries = {}
    for lang, city in {**LANGS, **ASIA}.items():
        s = pageviews(lang)
        y0 = LATE_START.get(lang, CUR_YEARS[0])
        years = list(range(y0, CUR_YEARS[1] + 1))
        shapes = {y: year_shape(s, y) for y in years}
        cur = typical_year(shapes.values())
        cur7 = smooth(cur, 7)
        raw, _, cloud = sun_climate(city)
        uv7 = uv_of[city]
        sep_apr_cur = month_mean(cur, 9) / month_mean(cur, 4)
        sep_apr_uv = month_mean(raw, 9) / month_mean(raw, 4)
        per_year = {y: month_mean(shapes[y], 9) / month_mean(shapes[y], 4) for y in years}
        tw, sp0, sp1 = twin_ratio(cur7, uv7)
        cl, cl_r, cl_uv = cliff(cur, uv7)
        # bootstrap over years
        b_tw, b_cl, b_sa = [], [], []
        for _ in range(BOOT):
            pick = [shapes[rng.choice(years)] for _ in years]
            c_b = typical_year(pick)
            c7 = smooth(c_b, 7)
            b_tw.append(twin_ratio(c7, uv7)[0])
            b_cl.append(cliff(c_b, uv7)[0])
            b_sa.append(month_mean(c_b, 9) / month_mean(c_b, 4))
        b_tw.sort(); b_cl.sort(); b_sa.sort()
        lo, hi = int(0.025 * BOOT), int(0.975 * BOOT) - 1
        views = sum(v for k, v in s.items() if y0 <= int(k[:4]) <= CUR_YEARS[1])
        agg = json.load(open(DATA / "agg" / f"{lang}.json"))
        tot = typical_year([year_shape(agg, y, clip=False) for y in years])
        # robustness: curiosity as a share of all reads of the language edition
        share = typical_year([year_shape_share(s, agg, y) for y in years])
        weeks = [rnd(window_mean(cur, i), 4) for i in range(0, 364, 7)]
        uv_weeks = [rnd(window_mean(raw, i), 3) for i in range(0, 364, 7)]
        countries[lang] = {
            "city": city, "years": years, "views": views, "title": json.load(open(DATA / "pv" / f"sunscreen_{lang}.json"))["title"],
            "peak_month": max(range(1, 13), key=lambda m: month_mean(cur, m)),
            "sep_apr_cur": rnd(sep_apr_cur), "sep_apr_cur_ci": [rnd(b_sa[lo]), rnd(b_sa[hi])],
            "sep_apr_uv": rnd(sep_apr_uv),
            "sep_apr_dose": rnd(cloud["dose"][8] / cloud["dose"][3]) if cloud else None,
            "per_year": {str(y): rnd(v) for y, v in per_year.items()},
            "years_below_uv": sum(1 for v in per_year.values() if v < sep_apr_uv), "n_years": len(years),
            "twin": rnd(tw), "twin_ci": [rnd(b_tw[lo]), rnd(b_tw[hi])], "twin_spring": [sp0, sp1],
            "cliff_day": cl, "cliff_drop": rnd(1 - cl_r), "cliff_uv_drop": rnd(1 - cl_uv),
            "cliff_ci": [b_cl[lo], b_cl[hi]], "cliff_uv_share_of_peak": rnd(window_mean(uv7, cl) / max(uv7)),
            "total_sep_aug": rnd(month_mean(tot, 9) / month_mean(tot, 8)),
            "total_sep_apr": rnd(month_mean(tot, 9) / month_mean(tot, 4)),
            "share_sep_apr": rnd(month_mean(share, 9) / month_mean(share, 4)),
            "twin_share": rnd(twin_ratio(smooth(share, 7), uv7)[0]),
            "aug_jul_cur": rnd(month_mean(cur, 8) / month_mean(cur, 7)),
            "aug_uv_share_of_peak": rnd(month_mean(uv7, 8) / max(uv7)),
            "cmf_apr": cloud["cmf"][3] if cloud else None, "cmf_sep": cloud["cmf"][8] if cloud else None,
            "weeks": weeks, "uv_weeks": uv_weeks,
            "temp_apr": temps.get(city, [None] * 12)[3], "temp_jun": temps.get(city, [None] * 12)[5],
            "temp_sep": temps.get(city, [None] * 12)[8],
            "holiday": eurostat.get(EUROSTAT_GEO.get(lang)),
        }
    R["countries"] = countries
    eu = [countries[l] for l in LANGS]
    R["summary"] = {
        "n": len(eu),
        "cur_below_uv": sum(1 for c in eu if c["sep_apr_cur"] < c["sep_apr_uv"]),
        "country_years": sum(c["n_years"] for c in eu),
        "country_years_below": sum(c["years_below_uv"] for c in eu),
        "twin_min": min(c["twin"] for c in eu), "twin_max": max(c["twin"] for c in eu),
        "twin_below_one": sum(1 for c in eu if c["twin_ci"][1] < 1),
        "uv_drop_max": max(c["cliff_uv_drop"] for c in eu), "uv_drop_min": min(c["cliff_uv_drop"] for c in eu),
        "temp_sep_minus_apr_min": rnd(min(c["temp_sep"] - c["temp_apr"] for c in eu), 2),
        "temp_sep_minus_apr_max": rnd(max(c["temp_sep"] - c["temp_apr"] for c in eu), 2),
        # whole Wikipedia traffic from August to September: up by more than 1%, within 1%, down by more than 1%
        "total_up": sum(1 for c in eu if c["total_sep_aug"] > 1.01),
        "total_flat": sum(1 for c in eu if 0.99 <= c["total_sep_aug"] <= 1.01),
        "total_down": sum(1 for c in eu if c["total_sep_aug"] < 0.99),
        "total_sep_apr_min": min(c["total_sep_apr"] for c in eu), "total_sep_apr_max": max(c["total_sep_apr"] for c in eu),
        "share_below_uv": sum(1 for c in eu if c["share_sep_apr"] < c["sep_apr_uv"]),
        "cur_below_dose": sum(1 for c in eu if c["sep_apr_cur"] < c["sep_apr_dose"]),
        "sep_apr_cur_median": rnd(st.median(c["sep_apr_cur"] for c in eu)),
        "twin_share_median": rnd(st.median(c["twin_share"] for c in eu)),
        "twin_share_below_one": sum(1 for c in eu if c["twin_share"] < 1),
    }

    # examples quoted in the text
    ex = {}
    s_el = pageviews("el")
    c7 = smooth(typical_year([year_shape(s_el, y) for y in countries["el"]["years"]]), 7)
    uv_a = uv_of["Athens_Greece"]
    pk = max(range(365), key=lambda i: uv_a[i])
    i = day_index(dt.date(2023, 4, 20))
    t = twin(uv_a, i, pk + 21, 365)
    ex["athens"] = {"spring": i, "autumn": t, "uv_spring": rnd(uv_a[i], 4), "uv_autumn": rnd(uv_a[t], 4),
                    "ratio": rnd(c7[t] / c7[i], 4)}
    uv_o = uv_of["Oslo_Norway"]
    pk = max(range(365), key=lambda i: uv_o[i])
    i = day_index(dt.date(2023, 5, 1))
    ex["oslo"] = {"spring": i, "autumn": twin(uv_o, i, pk + 21, 365)}
    s_fi = pageviews("fi")
    cur_fi = typical_year([year_shape(s_fi, y) for y in countries["fi"]["years"]])
    raw_fi = sun_climate("Helsinki_Finland")[0]
    jul = range(181, 212)
    aug1_5 = range(212, 217)      # 1 to 5 August; Finnish schools open in week 32 or 33, from 6 August at the earliest
    ex["finland"] = {"aug1_5_vs_july": rnd(st.mean(cur_fi[i] for i in aug1_5) / st.mean(cur_fi[i] for i in jul), 4),
                     "uv_aug1_5_vs_july": rnd(st.mean(raw_fi[i] for i in aug1_5) / st.mean(raw_fi[i] for i in jul), 4),
                     "jul29_31_vs_july": rnd(st.mean(cur_fi[i] for i in range(209, 212)) / st.mean(cur_fi[i] for i in jul), 4)}
    tr = json.load(open(DATA / "pv" / "sunscreen_tr.json"))["daily"]
    first = min(k for k, v in tr.items() if v > 0)     # the API also returns days with 0 reads; the article opened on 1 August 2024
    days = (dt.date(2026, 11, 30) - dt.date(int(first[:4]), int(first[4:6]), int(first[6:8]))).days + 1
    ex["turkish_article"] = {"first": first, "views": sum(tr.values()), "per_day": rnd(sum(tr.values()) / days, 3)}
    ex["total_views"] = sum(countries[l]["views"] for l in LANGS)
    # the day after the solstice when the noon sun is as high as on 28 April again (Istanbul)
    lat_i, lon_i = lat_lon("Istanbul_Turkey")
    a28 = day_index(dt.date(2023, 4, 28))
    e28 = noon_elevation(lat_i, lon_i, a28)
    ex["istanbul_mirror"] = {"lat": lat_i, "day": a28, "elevation": rnd(e28, 2),
                             "mirror": min(range(172, 300), key=lambda k: abs(noon_elevation(lat_i, lon_i, k) - e28)),
                             "uv_twin": R["istanbul"]["sep8_spring_twin"]}
    # peak of curiosity against the peak of the sun, per language
    ex["peaks"] = {}
    for l in list(LANGS) + list(ASIA):
        s_l = pageviews(l)
        c7l = smooth(typical_year([year_shape(s_l, y) for y in countries[l]["years"]]), 7)
        u7l = uv_of[countries[l]["city"]]
        ex["peaks"][l] = {"curiosity": max(range(365), key=lambda i: c7l[i]), "uv": max(range(365), key=lambda i: u7l[i])}
    R["examples"] = ex

    # 4. the holiday test: does the August fall follow the month people leave on holiday
    R["holiday_test"] = holiday_test(countries)

    # 5. books

    OUT.mkdir(exist_ok=True)
    (OUT / "sun.json").write_text(json.dumps(R, ensure_ascii=False, indent=1))
    tool = {k: {x: c[x] for x in ("tr", "en", "country_tr", "country_en", "uv", "apr", "sep", "peak", "peak_day",
                                      "season", "lat")}
            for k, c in cities.items()}
    (OUT / "cities.json").write_text(json.dumps(tool, ensure_ascii=False, separators=(",", ":")))
    report(R)


def holiday_months():
    """share of holiday trips (personal reasons, 4 nights or more) leaving in each month, 2016-2019 and 2022-2024"""
    d = json.load(open(DATA / "eurostat" / "tour_dem_ttmd.json"))
    ids, size = d["id"], d["size"]
    idx = {k: d["dimension"][k]["category"]["index"] for k in ids}

    def val(**kw):
        pos = 0
        for k, s in zip(ids, size):
            pos = pos * s + idx[k][kw[k]]
        return d["value"].get(str(pos))
    out = {}
    for geo in EUROSTAT_GEO.values():
        shares = []
        for y in ("2016", "2017", "2018", "2019", "2022", "2023", "2024"):
            vs = [val(freq="A", c_dest="WORLD", purpose="PER", duration="N_GE4", month=f"M{m:02d}", unit="NR",
                      geo=geo, time=y) for m in range(1, 13)]
            if None not in vs:
                shares.append([v / sum(vs) for v in vs])
        mean = [st.mean(s[m] for s in shares) for m in range(12)]
        out[geo] = {"shares": [rnd(x, 4) for x in mean], "top_month": max(range(12), key=lambda m: mean[m]) + 1,
                    "years": len(shares)}
    return out


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0] * len(v)
    for k, i in enumerate(order):
        r[i] = k + 1
    return r


def spearman_d2(rx, ry):
    return sum((a - b) ** 2 for a, b in zip(rx, ry))


def holiday_test(countries):
    """August share of the July and August holiday departures against how much curiosity falls from July to August,
    after the fall of the sun itself is taken out. Spearman rank correlation with an exact permutation p value."""
    rows = []
    for lang, geo in EUROSTAT_GEO.items():
        c = countries[lang]
        s = pageviews(lang)
        cur = typical_year([year_shape(s, y) for y in c["years"]])
        raw, _, _ = sun_climate(c["city"])
        h = c["holiday"]["shares"]
        aug_jul_cur = month_mean(cur, 8) / month_mean(cur, 7)
        aug_jul_uv = month_mean(raw, 8) / month_mean(raw, 7)
        rows.append({"lang": lang, "geo": geo, "aug_share": rnd(h[7] / (h[6] + h[7]), 3),
                     "jul": rnd(h[6], 4), "aug": rnd(h[7], 4),
                     "aug_jul_cur": rnd(aug_jul_cur), "aug_jul_uv": rnd(aug_jul_uv),
                     "excess": rnd(aug_jul_cur / aug_jul_uv),
                     "sep_aug_cur": rnd(month_mean(cur, 9) / month_mean(cur, 8)),
                     "sep_aug_uv": rnd(month_mean(raw, 9) / month_mean(raw, 8))})
    x = ranks([r["aug_share"] for r in rows])
    y = ranks([r["excess"] for r in rows])
    n = len(rows)
    d2 = spearman_d2(x, y)
    rho = 1 - 6 * d2 / (n * (n * n - 1))
    hits = total = 0
    for p in itertools.permutations(y):       # 10! orderings, all of them
        total += 1
        hits += spearman_d2(x, p) <= d2
    return {"rows": rows, "rho": rnd(rho, 4), "p_one_sided": rnd(hits / total, 6), "hits": hits, "orderings": total,
            "n": n}


def report(R):
    print("Istanbul", {k: R["istanbul"][k] for k in ("apr", "sep", "may", "aug", "ozone_apr", "ozone_sep", "elev_apr",
                                                       "elev_sep", "cmf_apr", "cmf_sep", "dose_sep_apr", "uv_sep8")},
          "season", R["istanbul"]["season"], "twin of 8 Sep", as_date(R["istanbul"]["sep8_spring_twin"]),
          R["istanbul"]["sep8_spring_twin_uv"])
    print("examples", {k: v for k, v in R["examples"].items()})
    print("athens twin", as_date(R["examples"]["athens"]["spring"]), as_date(R["examples"]["athens"]["autumn"]),
          "oslo twin", as_date(R["examples"]["oslo"]["spring"]), as_date(R["examples"]["oslo"]["autumn"]))
    print("Turkey", R["turkey_summary"])
    for k, c in R["turkey"].items():
        print(f"  {c['tr']:9s} Apr {c['apr']:.2f} Sep {c['sep']:.2f} dose {c['dose_sep_apr']} days {c['season']['days']} "
              f"{as_date(c['season']['first']):%d %b}..{as_date(c['season']['last']):%d %b} outside {c['season']['outside_summer_share']}")
    print("summary", R["summary"])
    for l, c in R["countries"].items():
        h = c["holiday"]
        print(f"{l} {c['years'][0]}-{c['years'][-1]} views {c['views']:>7,} peak M{c['peak_month']:02d} "
              f"sep/apr cur {c['sep_apr_cur']} {c['sep_apr_cur_ci']} uv {c['sep_apr_uv']} dose {c['sep_apr_dose']} "
              f"years below {c['years_below_uv']}/{c['n_years']} | twin {c['twin']} {c['twin_ci']} | cliff "
              f"{as_date(c['cliff_day']):%d %b} ({as_date(c['cliff_ci'][0]):%d %b}..{as_date(c['cliff_ci'][1]):%d %b}) "
              f"drop {c['cliff_drop']} uv drop {c['cliff_uv_drop']} uv/peak {c['cliff_uv_share_of_peak']} | total sep/aug "
              f"{c['total_sep_aug']} | T apr {c['temp_apr']} jun {c['temp_jun']} sep {c['temp_sep']}"
              + (f" | holiday top M{h['top_month']:02d} Jul {h['shares'][6]} Aug {h['shares'][7]}" if h else ""))
    ht = R["holiday_test"]
    print("holiday test rho", ht["rho"], "p", ht["p_one_sided"])
    for r in sorted(ht["rows"], key=lambda r: r["aug_share"]):
        print(f"  {r['geo']} Aug share {r['aug_share']} | Aug/Jul cur {r['aug_jul_cur']} uv {r['aug_jul_uv']} excess "
              f"{r['excess']} | Sep/Aug cur {r['sep_aug_cur']} uv {r['sep_aug_uv']}")


if __name__ == "__main__":
    main()
