#!/usr/bin/env python3
"""
01 · Download every input of the essay into data/. Standard library only.

  data/temis/<City>.dat              TEMIS v2.0 UV overpass files (KNMI/ESA), one per city, 53 cities
  data/sunscreen_sitelinks.json      the sunscreen article's title in each language (Wikidata Q827658)
  data/pv/sunscreen_<lang>.json      daily pageviews of that article, users only
  data/redir/sunscreen_<lang>.json   daily pageviews of every redirect to it, so renamed articles keep their views
  data/agg/<lang>.json               daily pageviews of the whole language edition
  data/temp/<City>.json              daily mean and maximum temperature, ERA5 through Open-Meteo
  data/eurostat/tour_dem_ttmd.json   Eurostat, trips by month of departure

The city and language lists come from 10_analysis.py, so the two scripts always agree. A file already on
disk is kept, so a broken run can simply be started again. The Wikimedia API answers 429 when requests come
too fast, so requests are spaced, and every request carries a plain User-Agent.
  python3 scripts/01_fetch.py
"""
import importlib.util
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
UA = "sun-calendar-essay/1.0 (python urllib)"
PV_START, PV_END = "20150701", "20261130"
SUNSCREEN = "Q827658"

spec = importlib.util.spec_from_file_location("analysis", Path(__file__).with_name("10_analysis.py"))
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
CITIES = sorted(A.NAMES)
WIKI_LANGS = list(A.LANGS) + list(A.ASIA) + ["tr"]
TEMP_CITIES = list(A.LANGS.values()) + ["Istanbul_Turkey", "Ankara_Turkey", "Izmir_Turkey", "Antalya_Turkey"]


def get(url, raw=False, tries=6):
    for i in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*" if raw else "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                body = r.read()
            return body if raw else json.loads(body)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            wait = 10 * (i + 1)
            print(f"  HTTP {e.code}, waiting {wait} s", file=sys.stderr)
            time.sleep(wait)
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"  {e}, waiting 10 s", file=sys.stderr)
            time.sleep(10)
    raise SystemExit("gave up on " + url)


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


def temis():
    for city in CITIES:
        dest = DATA / "temis" / f"{city}.dat"
        if dest.exists():
            continue
        body = get(f"https://www.temis.nl/uvradiation/v2.0/overpass/uv_{city}.dat", raw=True)
        if body is None:
            raise SystemExit(f"TEMIS has no file for {city}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(body)
        lines = body.count(b"\n")
        print(f"temis {city}: {lines:,} lines")
        time.sleep(0.5)


def daily_views(lang, title):
    art = urllib.parse.quote(title.replace(" ", "_"), safe="")
    d = get(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{lang}.wikipedia/all-access/user/"
            f"{art}/daily/{PV_START}/{PV_END}")
    time.sleep(1.5)
    return {it["timestamp"][:8]: it["views"] for it in (d["items"] if d else [])}


def wikipedia():
    links_file = DATA / "sunscreen_sitelinks.json"
    if not links_file.exists():
        q = {"action": "wbgetentities", "ids": SUNSCREEN, "props": "sitelinks", "format": "json"}
        ent = get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(q))["entities"][SUNSCREEN]
        links = {k[:-4]: v["title"] for k, v in ent["sitelinks"].items() if k.endswith("wiki")}
        save(links_file, {"qid": SUNSCREEN, "sitelinks": links})
    links = json.loads(links_file.read_text())["sitelinks"]
    for lang in WIKI_LANGS:
        title = links[lang]
        dest = DATA / "pv" / f"sunscreen_{lang}.json"
        if not dest.exists():
            daily = daily_views(lang, title)
            save(dest, {"title": title, "daily": daily})
            print(f"pageviews {lang} {title}: {len(daily):,} days, {sum(daily.values()):,} views")
        dest = DATA / "redir" / f"sunscreen_{lang}.json"
        if lang != "tr" and not dest.exists():
            q = {"action": "query", "prop": "redirects", "titles": title, "rdlimit": "max", "rdnamespace": "0",
                 "format": "json", "formatversion": "2"}
            page = get(f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(q))["query"]["pages"][0]
            series = {r["title"]: daily_views(lang, r["title"]) for r in page.get("redirects", [])}
            save(dest, {"target": title, "redirects": series})
            print(f"redirects {lang}: {len(series)} titles, {sum(sum(s.values()) for s in series.values()):,} views")
        dest = DATA / "agg" / f"{lang}.json"
        if not dest.exists():
            d = get(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/{lang}.wikipedia/all-access/user/"
                    f"daily/{PV_START}/{PV_END}")
            save(dest, {it["timestamp"][:8]: it["views"] for it in d["items"]})
            print(f"all of {lang}.wikipedia: {len(d['items']):,} days")
            time.sleep(1.5)


def temperature():
    for city in TEMP_CITIES:
        dest = DATA / "temp" / f"{city}.json"
        if dest.exists():
            continue
        lat, lon = A.lat_lon(city)
        q = {"latitude": lat, "longitude": lon, "start_date": "2005-01-01", "end_date": "2024-12-31",
             "daily": "temperature_2m_mean,temperature_2m_max", "timezone": "auto", "models": "era5"}
        d = get("https://archive-api.open-meteo.com/v1/archive?" + urllib.parse.urlencode(q))
        assert abs(d["latitude"] - lat) < 0.5 and abs(d["longitude"] - lon) < 0.5, (city, d["latitude"], d["longitude"])
        save(dest, {"lat": lat, "lon": lon, "time": d["daily"]["time"], "tmean": d["daily"]["temperature_2m_mean"],
                    "tmax": d["daily"]["temperature_2m_max"]})
        print(f"temperature {city}: {len(d['daily']['time']):,} days")
        time.sleep(3)


def eurostat():
    dest = DATA / "eurostat" / "tour_dem_ttmd.json"
    if not dest.exists():
        save(dest, get("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tour_dem_ttmd"
                       "?format=JSON&lang=EN"))
        print("eurostat tour_dem_ttmd")


if __name__ == "__main__":
    temis()
    wikipedia()
    temperature()
    eurostat()
    print("all inputs are in data/")
