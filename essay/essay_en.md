# The sun keeps its own calendar

*In Istanbul the September sun is as strong as the April sun. Curiosity about sunscreen in 12 languages, meanwhile, falls in September to about half of what it is in April. In this essay I compare the sun’s calendar with ours, using 20 years of satellite data and Wikipedia reading. It is for anyone curious about sun protection, and for people who work at skincare and beauty brands too.*

Schools in Istanbul opened on 8 September 2025 ([MEB, 2025](https://meb.gov.tr/bakan-tekinin-imzasiyla-illere-giden-2025-2026-egitim-ve-ogretim-yilina-iliskin-is-ve-islemler-konulu-genelge-yayimlandi/haber/38072/tr)). Going by 20 years of satellite data, the noon sun on a clear day reaches a UV index of 6.6 on that date. On 28 April it reaches exactly the same value. The UV index is a number that tells how quickly the sun can burn the skin. The World Health Organization recommends sun protection when the index is 3 or above ([WHO, 2022](https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation)). On its scale, 6 to 7 counts as “high” ([WHO, 2002](https://www.who.int/publications/i/item/9241590076)).

The two dates share the same sun, but they mean very different things to us. April is the month when summer is getting close. September is the month the holidays end and the beach bag goes back into the cupboard. In this essay I put these two calendars side by side. One is the sun’s calendar. I built it from 20 years of satellite data for 12 cities in Turkey and 41 other cities. The other is our calendar. I built that one from the days on which people read the sunscreen article on Wikipedia, in 12 languages. Then I tested with data why the two calendars drift apart. Let’s look at the sun’s calendar first.

## The sun’s calendar

Three things set the strength of UV in a city more than anything else. How high the sun is in the sky, how thick the ozone layer is, and clouds. Ozone is a layer of gas that stops part of the sun’s burning rays before they reach the ground. The thicker it is, the less UV gets through.

In Istanbul the sun is lower in September than in April. At noon it rises on average 52 degrees above the horizon, against 59 degrees in April. On its own, this would make the September sun weaker. But the ozone layer is quite thick in spring. Over Istanbul it averages 364 Dobson units in April and 300 in September. The Dobson unit is a measure of how thick the ozone layer is. April’s ozone is more than 20 percent thicker than September’s, and that more than cancels out the lower sun. So on a clear day the noon UV index averages 5.88 in April and 5.99 in September.

Clouds are on September’s side too. According to the satellite data, clouds over Istanbul cut 15 percent of UV in April and 9 percent in September. In the daily UV dose that includes clouds, September beats April by 4 percent.

The chart below shows the noon UV index on a clear day in Istanbul for every day of the year. The curve peaks around 12 July, at 9.2. The sun stands highest in the sky on 21 June, though. It is back at its 28 April height on 14 August, but UV only comes back down to its 28 April value on 8 September. So the UV calendar runs about three weeks behind the sun’s calendar in the sky.

::: chart istanbul
KNMI TEMIS satellite data, Istanbul, 2005 to 2024 average · computed with 10_analysis.py
:::

This is why the sun’s year does not fit into the summer holidays. In Istanbul the noon UV index on a clear day passes 3 on 27 February and stays at or above that line until 25 October. That makes 241 days a year. Of these, 149 days, or 62 percent, fall outside June, July and August.

## Turkey’s 12 cities

Istanbul is not alone in this. I did the same calculation for 12 cities in Turkey. September is a little stronger than April in 11 of them. In Erzurum the two are almost equal, 7.19 in April and 7.15 in September. In the daily dose that includes clouds, September is ahead of April in every city except Rize. In Rize the two are equal.

The strongest sun is in Van. There the noon UV index on a clear day averages 7.72 in September. Van and Erzurum lie more than 1,700 metres above sea level. The higher you go, the thinner the air, and the less UV it filters out ([WHO, 2022](https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation)).

The number of days that call for protection also differs from city to city. Samsun has 239 a year, Van has 279. The share of these days outside the summer months is similar everywhere, though. It is 61.5 percent in Samsun and 67 percent in Van. So in every city more than 60 percent of the sun protection days fall outside June, July and August.

::: chart days
KNMI TEMIS satellite data, noon UV index of 3 or more on a clear day, 2005 to 2024 average · computed with 10_analysis.py
:::

You can look up your own city’s sun calendar below. Next to the 12 cities in Turkey there are 41 more cities from Europe and Asia. The colours come from the World Health Organization’s UV scale.

::: tool

## Our calendar

That is the sun’s calendar. Now let’s look at ours. It is hard to measure directly when people think about sunscreen. I used Wikipedia for this. Wikipedia publishes how many times every article is read each day. I downloaded the daily reads of the sunscreen article in 12 languages. In the years I analysed there are 983,406 reads in total. Reading an article is not the same as using sunscreen. That is why I call this data curiosity. Curiosity is a good sign of when a subject is on people’s minds.

I would have liked to add Turkish too. But the Turkish Wikipedia article on sunscreen was only opened in August 2024 and has been read fewer than twice a day on average since. That is too few reads for a calendar. So on the curiosity side I used 12 languages and paired each one with the sun of a city where it is spoken. Greek with Athens, French with Paris and Finnish with Helsinki, for example.

I scaled every year by its own average and then took, for each day, the median across years. The median is the value right in the middle when the values are lined up, and a single unusual year does not move it much. This way Wikipedia growing or shrinking from year to year does not change the result, and each language gets a typical year.

That interest in sunscreen is seasonal has been shown before. A research team from Germany looked at 12 years of Google searches in 11 countries and found that searches for sunscreen rose and fell in the same seasonal pattern every year ([Kirchberger et al., 2017](https://doi.org/10.1111/phpp.12289)). I also compared curiosity with the sun’s own calendar.

The chart below has two curves for each language. One is the sun in that language’s city, the other is the curiosity in that language. Each is drawn against its own peak. In 10 of the 12 languages the article is read most in June, in French and Norwegian in July. After that, curiosity falls much faster than the sun.

::: chart shapes
Wikipedia pageviews and KNMI TEMIS satellite data, weekly averages · computed with 10_analysis.py
:::

Comparing September with April makes the gap clear. In all 12 languages, curiosity is lower in September than in April. In Norwegian, September curiosity is 27 percent of April’s, in German 74 percent. The sun in these cities is between 87 and 102 percent as strong in September as in April. Looking at the years one by one does not change the result. In 102 of 105 language years, curiosity falls more from April to September than the sun does.

But in the north the September sun really is a little weaker than in April. For a fairer comparison I paired days when the sun is equally strong. In Athens, for example, the noon sun on 20 April and on 14 September is almost the same. The UV index is 6.83 on 20 April and 6.85 on 14 September. I call these two days twin days. On the Greek page, curiosity on 14 September is only 30 percent of curiosity on 20 April.

I did the same for every language with all the spring days whose UV index is 3 or above, and compared each day with its autumn twin. Autumn curiosity is clearly below spring’s in 11 of the 12 languages, and borderline in German. In the median language, curiosity about the same sun in autumn is 65 percent of what it is in spring, about two thirds.

::: chart twins
Wikipedia pageviews and KNMI TEMIS satellite data · intervals from 1,000 bootstrap draws over years · computed with 10_analysis.py
:::

Outside Europe things look the same. In Tokyo and Seoul the September sun is a little stronger than in April. On the Japanese and Korean pages, September curiosity is still below April’s.

## What makes curiosity fall

There are a few possible reasons why curiosity drops so much in September. I tested them one by one with data.

The first is cooler weather. But September is warmer than April in all 12 cities. The average daily temperature in September is 5 to 8 degrees higher than in April. In Athens April averages 16.6 degrees and September 24.4. In Istanbul the gap is even larger. April averages 12.6 degrees and September 22.0. So September is the better month for spending time outdoors.

The second is people going online less in September. Wikipedia is indeed read 3 to 15 percent less in September than in April. But this gap is not enough to explain the fall in curiosity. When I divided curiosity by all reads of Wikipedia, autumn curiosity on twin days was still below spring’s in all 12 languages. In the median language the ratio is 74 percent. From August to September, total reads rise in 8 of the 12 languages and stay flat in 4.

The third is schools opening. It is one of the first explanations that comes to mind. The Nordic countries are a good place to test it, because schools there open in August. According to the European Commission’s Eurydice report, schools in Finland opened from 9 August onwards in 2023 ([Eurydice, 2023](https://doi.org/10.2797/41353)). But on the Finnish page curiosity starts to fall before schools open, in the last days of July. In the first five days of August it is already down to 48 percent of the July average. The sun in those days is still 89 percent as strong as in July. So school opening alone does not explain the drop.

The fourth is the end of the holidays. To test this I used holiday data from Eurostat, the statistical office of the European Union. For every country it publishes the month in which people set off on holidays of four nights or more ([Eurostat, 2026](https://doi.org/10.2908/TOUR_DEM_TTMD)). Countries differ quite a lot here. In Norway, Finland, Sweden and Denmark holidays cluster in July. In Greece and Italy they cluster in August. If the holidays carry curiosity, then in countries where holidays shift to August, curiosity should fall less in August.

That is what happens. In August, curiosity on the Norwegian page drops to a third of July’s. On the French page it stays at 80 percent of July’s. After allowing for the sun weakening from July to August, I ranked the 10 countries by how much curiosity falls. This ranking largely matches the ranking by the share of holidays that start in August. I measured how alike the two rankings are with Spearman’s rank correlation. It is 1 when the two rankings are identical and 0 when they have nothing to do with each other. Here it is 0.75. Out of the 3,628,800 ways the 10 countries could be ordered, only 0.87 percent give a match at least this strong by chance.

::: chart holiday
Eurostat tour_dem_ttmd, holidays of four nights or more for personal reasons, 2016 to 2024 without 2020 and 2021 · Wikipedia and KNMI TEMIS · computed with 10_analysis.py
:::

Denmark and the Netherlands make the clearest example. In both countries the sun weakens by a similar amount from July to August, 18 percent in Denmark and 16 percent in the Netherlands. But in Denmark most summer holidays are in July, while in the Netherlands they spread into August as well. On the Danish page curiosity in August drops to half of July’s. On the Dutch page it stays at three quarters.

In France the sharpest fall comes at the end of August. On the French page the week starting on 28 August is read 32 percent less than the week before. In the same week the sun weakens by only 7 percent. The French call this time la rentrée, the return from holidays to work and school.

All of this points the same way. Curiosity about sunscreen follows the holiday calendar. It rises as the holidays approach and falls when they end. The sun stays strong for weeks longer.

## Living by the sun’s calendar

The conclusion from this data is quite simple. The UV index tells us when to protect ourselves from the sun. That number is now in almost every weather app.

The easiest step is to check the UV index when you check the weather. If it is 3 or above, it is time for protection, whatever the month.

For brands, the gap between the two calendars is an opportunity too. Curiosity today rises and falls with the holiday calendar. The sun stays high in spring and autumn as well. There are a few ways to close this gap.

- **See September as a second sun season.** September is already the month of getting back to routines. The SPF in a daily moisturiser fits easily into that routine.
- **Tie communication to the UV index.** A reminder that starts on the day a city’s UV index passes 3 could help increase sales.
- **Time the end of a campaign by the sun.** On the Norwegian, Finnish and Swedish pages curiosity falls by more than half from July to August. On the French page the sharpest fall comes at the end of August. Yet in August the sun in Oslo, Helsinki, Stockholm and Paris is still, on average, more than 70 percent as strong as at its peak.
- **Measure the gap.** The twin day calculation in this essay works with a brand’s own search, sales or social media data as well. The ratio of autumn interest to spring interest for the same sun is a simple measure to follow every year.

I turned these ideas into a [one page campaign brief](/sun/brief/), with a timing table for the 12 cities in Turkey and a test to measure the result.

## What the data cannot tell

- Wikipedia reads measure curiosity. They do not show how many people use or buy sunscreen.
- Part of the September fall may come from people having already read up on sunscreen during the summer. But that does not explain why the fall shifts with the holiday calendar from country to country.
- Curiosity in Turkey could not be measured. The Turkish article is read very rarely, and I could not download Google Trends data for this study.
- A language does not map onto one country. The French page is also read from Belgium, Switzerland and Canada, the German page from Austria and Switzerland. Pairing each language with the sun of one city therefore carries a risk.
- The UV values are for noon on a clear day. On cloudy days UV is lower, but clouds do not block it completely. In the daily dose that includes clouds, September does not fall behind April in Istanbul and the other cities in Turkey. In the north, shorter days and more clouds make the daily dose in September clearly lower than in April. But in all 12 languages curiosity falls more than this dose too.
- The date of the sharpest fall is quite uncertain for the smaller languages. That is why the only date I give is the French one. Its range runs from 17 to 31 August.
- The holiday test uses 10 countries. The match is strong and hard to explain by chance, but 10 countries are a small sample and the countries differ in more than holidays.
- The Greek, Hebrew and Russian articles were opened in 2020. For these three languages I used the years from 2021, their first full year, to 2025.

## Method

**Sun.** The UV data comes from the TEMIS service of KNMI, the Royal Netherlands Meteorological Institute. For 53 cities I used the files of its version 2.0. These files give four values for each day. They are the noon UV index on a clear day, the daily UV dose including clouds, the cloud factor and total ozone. The cloud factor is a number that shows how much clouds reduce UV. For each calendar day I took the average over the 20 years from 2005 to 2024 and smoothed it with a moving average over 7 days. A moving average smooths the curve by averaging each day with the three days before and the three days after it. The sun protection season is made up of the days when this curve is at 3 or above. The noon height of the sun comes from the city’s latitude and the sun’s declination that day, its angle to the equator. For this I used the solar position formulas of NOAA, the US ocean and atmosphere agency. Cloud data covers only the area seen by the European satellite, so Seoul and Tokyo have none.

**Curiosity.** The reads come from Wikimedia’s public pageview data. I downloaded the daily reads from 1 July 2015 to 30 November 2026. Reads by bots were left out and only reads by users were counted. Some articles were renamed over the years, so reads of their old titles were added. Spikes on single days were capped at 4 times the moving median over 29 days, plus 3. Each year was divided by its own average, and the typical year is the median across years for each calendar day. The years used run from 2016 to 2025. As a robustness check, curiosity was also computed with each day’s reads divided by all reads of Wikipedia in that language.

**Comparisons.** The September to April ratio is the ratio of the two monthly averages. For the twin day ratio, each spring day at least 21 days before the peak with a UV index of 3 or more was paired with the day of closest UV at least 21 days after the peak. For each pair I took autumn curiosity over spring curiosity and used the median of these ratios. Confidence intervals come from 1,000 bootstrap draws that resample years with replacement ([Efron, 1979](https://doi.org/10.1214/aos/1176344552)). The sharpest fall is the week, between 1 July and 30 September, that drops most against the week before.

**Holiday test.** The holiday data comes from Eurostat’s table tour_dem_ttmd. It counts the holidays people take for personal reasons that last four nights or more, by month of departure. Holidays at home and abroad are both included. The pandemic years were left out, so the years used are 2016 to 2019 and 2022 to 2024. Data is missing for Norway in 2019, Sweden in 2023 and Italy in 2016. The August share is holidays starting in August over those starting in July and August. The curiosity drop is the August to July ratio of curiosity divided by the same ratio for UV. For the link between the two I used Spearman’s rank correlation ([Spearman, 1904](https://doi.org/10.2307/1412159)) with a one sided exact permutation test. The exact permutation test tries every one of the 3,628,800 possible orderings of the 10 countries.

**Temperature.** Daily mean temperature for 2005 to 2024 comes from the ERA5 reanalysis ([Hersbach et al., 2020](https://doi.org/10.1002/qj.3803)). A reanalysis combines past weather observations with a weather model to give a consistent record for every day and place. The data came through an open weather archive ([Zippenfenig, 2023](https://doi.org/10.5281/zenodo.7970649)).

**School dates.** The start dates of the school year come from Eurydice’s 2023/2024 report and the 2025/2026 circular of the Turkish Ministry of National Education.

## Sources

**Data**

- Van Geffen, J., Van Weele, M., Allaart, M. and Van der A, R. (2017). TEMIS UV index and UV dose operational data products, version 2. KNMI. [KNMI TEMIS](https://doi.org/10.21944/temis-uv-oper-v2)
- Wikimedia Foundation. Pageviews, Wikimedia Analytics API. [doc.wikimedia.org](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/reference/page-views.html)
- Eurostat (2026). Trips by month of departure (tour_dem_ttmd). [doi.org/10.2908/TOUR_DEM_TTMD](https://doi.org/10.2908/TOUR_DEM_TTMD)
- Hersbach, H. et al. (2020). The ERA5 global reanalysis. *Quarterly Journal of the Royal Meteorological Society.* [doi.org/10.1002/qj.3803](https://doi.org/10.1002/qj.3803)
- Zippenfenig, P. (2023). Open-Meteo.com Weather API. Zenodo. [doi.org/10.5281/zenodo.7970649](https://doi.org/10.5281/zenodo.7970649)

**School and health**

- European Commission, EACEA and Eurydice (2023). The Organisation of School Time in Europe. Primary and General Secondary Education 2023/2024. [doi.org/10.2797/41353](https://doi.org/10.2797/41353)
- Ministry of National Education of Türkiye, MEB (2025). Circular on the 2025/2026 school year. [meb.gov.tr](https://meb.gov.tr/bakan-tekinin-imzasiyla-illere-giden-2025-2026-egitim-ve-ogretim-yilina-iliskin-is-ve-islemler-konulu-genelge-yayimlandi/haber/38072/tr)
- World Health Organization (2022). Ultraviolet radiation. [who.int](https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation)
- World Health Organization (2002). Global Solar UV Index: A Practical Guide. [who.int](https://www.who.int/publications/i/item/9241590076)
- Kirchberger, M. C., Heppt, M. V., Eigentler, T. K., Kirchberger, M. A., Schuler, G. and Heinzerling, L. (2017). The tanning habits and interest in sunscreen of Google users: what happened in 12 years? *Photodermatology, Photoimmunology & Photomedicine.* [doi.org/10.1111/phpp.12289](https://doi.org/10.1111/phpp.12289)

**Method**

- Spearman, C. (1904). The Proof and Measurement of Association between Two Things. *The American Journal of Psychology.* [doi.org/10.2307/1412159](https://doi.org/10.2307/1412159)
- Efron, B. (1979). Bootstrap Methods: Another Look at the Jackknife. *The Annals of Statistics.* [doi.org/10.1214/aos/1176344552](https://doi.org/10.1214/aos/1176344552)

**Software**

- Python 3, standard library only. Code: 01_fetch.py, 10_analysis.py and 20_build_pages.py.
