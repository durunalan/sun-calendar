# The sun keeps its own calendar

**In Istanbul the September sun is as strong as the April sun. Curiosity about sunscreen falls by about half.**

This repository holds the data work behind the essay *The sun keeps its own calendar* (Turkish: *Güneşin
takvimi bizimkinden farklı*). It sets the sun's calendar, from 20 years of satellite UV data for 53 cities,
next to our own calendar, from the daily reading of the sunscreen article on Wikipedia in 12 languages.
Then it tests why the two calendars part.

The essay is online at <https://duruunalan.com/sun/> (Turkish: <https://duruunalan.com/sun/tr/>). Its city
tool draws the sun's calendar for any of the 53 cities.

## Findings

- **28 April and 8 September share the same sun in Istanbul.** On a clear day the noon UV index is 6.6 on
  both dates, a level the World Health Organization calls high. At noon the sun stands lower in September
  (52° against 59°), but the ozone layer is more than 20% thicker in April (364 against 300 Dobson units).
  So the September mean (5.99) ends up slightly above April's (5.88).
- **Most sun protection days fall outside summer.** In Istanbul the noon UV index on a clear day is 3 or
  more from 27 February to 25 October, 241 days a year, and 62% of them fall outside June, July and August.
  In all 12 cities in Turkey the share is more than 60% (239 days in Samsun, 279 in Van).
- **Curiosity falls faster than the sun.** In 12 languages (983,406 article views in the years analysed),
  September curiosity is 27% (Norwegian) to 74% (German) of April's, while the sun in their cities is 87% to
  102% of April's. Curiosity falls more than the sun in 102 of 105 language years. On twin days with the
  same UV, the median language shows 65% as much curiosity in autumn as in spring, and the 95% interval
  lies below 1 in 11 of the 12 languages.
- **The holiday calendar explains it best.** September is 5 to 8 °C warmer than April in all 12 cities.
  Wikipedia as a whole is read 3% to 15% less in September than in April, but with curiosity taken as a
  share of all reads, autumn curiosity on twin days is still below spring's in all 12 languages (median
  74%). In Finnish, curiosity starts to fall in the last days of July and is down to 48% of July in the
  first five days of August, before schools open. Across 10 countries, the order of how far curiosity
  falls in August matches the order of the share of summer holidays that start in August: Spearman's
  rho 0.75, exact one sided p = 0.0087 over all 3,628,800 orderings.

## Data

| Source | What | Coverage |
|---|---|---|
| KNMI TEMIS v2.0 UV overpass files, [doi:10.21944/temis-uv-oper-v2](https://doi.org/10.21944/temis-uv-oper-v2) | daily clear sky noon UV index, cloud modified UV dose, cloud factor, ozone | 53 cities, 2005 to 2024 |
| Wikimedia pageviews API | daily views of the sunscreen article (Wikidata Q827658) and of every redirect to it, users only; daily views of each language edition | 12 languages plus Korean, Japanese and Turkish, 1 July 2015 to 30 November 2026 |
| Eurostat [tour_dem_ttmd](https://doi.org/10.2908/TOUR_DEM_TTMD) | trips by month of departure, personal reasons, four nights or more | 10 countries, 2016 to 2019 and 2022 to 2024 |
| ERA5 through the Open-Meteo archive API | daily mean temperature | 16 cities, 2005 to 2024 |

The inputs were downloaded on 12 and 13 December 2026; the Eurostat table is the version updated on
8 October 2026. `data/` is not in the repository. `scripts/01_fetch.py` downloads it again (about 76 MB)
and keeps every file it already has.

## Pipeline

| Step | Language | File | What it does | Writes |
|---|---|---|---|---|
| 01 | Python (standard library) | `scripts/01_fetch.py` | downloads every input | `data/` |
| 10 | Python (standard library) | `scripts/10_analysis.py` | every number in the essay: UV seasons, curiosity shapes, twin days with bootstrap intervals over years, a check against total Wikipedia traffic, the steepest weekly drop, the holiday test with an exact permutation test, temperature | `results/sun.json`, `results/cities.json`, `results/run.log` |
| 20 | Python (standard library) | `scripts/20_build_pages.py` | the essay from `essay/*.md`, one page per language, with HTML charts, a table view for every chart and the city tool (`web/sun.js`); stops if a number from `results/sun.json` is missing from the text | `site/sun/` |
| 30 | Python (Pillow) | `scripts/30_og_images.py` | link preview images (1200 x 630) in the site's fonts | `site/sun/og_*.png` |
| 40 | Python (standard library) | `scripts/40_brief_pages.py` | a one page campaign brief from the findings, with a timing table for the 12 cities in Turkey and a geo test to measure it | `site/sun/brief/` |

## Run it

```bash
python3 scripts/01_fetch.py
python3 scripts/10_analysis.py
python3 scripts/20_build_pages.py
python3 -m pip install pillow
python3 scripts/30_og_images.py
python3 scripts/40_brief_pages.py
```

Python 3.9 or later. Only the last step needs a package.

## Licenses and credits

- Code: MIT, see `LICENSE`.
- Fonts in `fonts/`: Bricolage Grotesque, Fraunces and Space Mono, each under the SIL Open Font License 1.1
  (`fonts/OFL-*.txt`).
- Data keeps the terms of its source. UV: TEMIS, a service of KNMI and ESA. Pageviews: Wikimedia
  Foundation, CC0. Holidays: Eurostat, reused with acknowledgement. Temperature: ERA5 through Open-Meteo
  (CC BY 4.0); contains modified Copernicus Climate Change Service information (2026).

The essay is an independent analysis. It is not affiliated with any brand.
