/* The city tool on duruunalan.com/sun/: "Your city's sun calendar".
   The page already shows Istanbul without JavaScript. This file redraws the ribbon and the numbers
   for the city the reader picks, and marks today's date. The builder puts the data of 53 cities
   in place of the DATA marker below: for each city, the clear sky noon UV index of every day
   (times 10, 2005 to 2024 average, smoothed over 7 days), the season and the April and
   September averages. All visible words come from data attributes on the page. */
(function () {
  "use strict";
  const D = /*DATA*/null;
  const tool = document.getElementById("tool");
  if (!tool || !D) return;
  const ds = tool.dataset;
  const lang = ds.lang;
  const months = ds.months.split("|");
  const cats = ds.cats.split("|");
  const limits = [3, 6, 8, 11];
  const NS = "http://www.w3.org/2000/svg";
  const sel = document.getElementById("t-city");
  const svg = tool.querySelector(".rib svg");
  const rib = tool.querySelector(".rib");
  const $ = (id) => document.getElementById(id);

  const num = (x, d) => {
    const s = x.toFixed(d);
    return lang === "tr" ? s.replace(".", ",") : s;
  };
  const pct = (share) => {
    const v = String(Math.round(share * 100));
    return lang === "tr" ? "%" + v : v + "%";
  };
  const date = (i) => {
    const t = new Date(Date.UTC(2023, 0, 1 + i));
    const d = t.getUTCDate();
    const m = months[t.getUTCMonth()];
    return lang === "tr" ? d + " " + m : d + " " + m;
  };
  const level = (v) => {
    let k = 0;
    while (k < limits.length && v >= limits[k]) k += 1;
    return k;
  };
  const fill = (tpl, map) => tpl.replace(/\{(\w+)\}/g, (all, key) => (key in map ? map[key] : all));

  function ribbon(u) {
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    let start = 0;
    for (let i = 1; i <= u.length; i += 1) {
      if (i === u.length || level(u[i]) !== level(u[start])) {
        const r = document.createElementNS(NS, "rect");
        r.setAttribute("x", String(start));
        r.setAttribute("y", "0");
        r.setAttribute("width", String(i - start));
        r.setAttribute("height", "40");
        r.setAttribute("class", "c" + level(u[start]));
        svg.appendChild(r);
        start = i;
      }
    }
  }

  function today() {
    const now = new Date();
    const y = now.getFullYear();
    let i = Math.round((Date.UTC(y, now.getMonth(), now.getDate()) - Date.UTC(y, 0, 1)) / 864e5);
    const leap = (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
    if (leap && i >= 59) i -= 1;
    return Math.min(i, 364);
  }

  const day = today();
  const mark = $("t-today");
  if (mark) {
    mark.style.left = ((day + 0.5) / 365 * 100).toFixed(3) + "%";
    mark.hidden = false;
  }

  function show(key) {
    const c = D[key];
    if (!c) return;
    const u = c.u.map((x) => x / 10);
    ribbon(u);
    const name = c.n;
    $("t-days").textContent = String(c.s[2]);
    $("t-span").textContent = c.s[2] ? fill(ds.span, { a: date(c.s[0]), b: date(c.s[1]) }) : ds.none;
    $("t-out").textContent = pct(c.s[3]);
    $("t-aprsep").textContent = fill(ds.aprsep, { a: num(c.a, 1), b: num(c.p, 1) });
    $("t-peak").textContent = fill(ds.peak, { v: num(c.k, 1), d: date(c.kd) });
    const now = u[day];
    $("t-now").textContent = fill(ds.now, { v: num(now, 1), c: cats[level(now)] });
    $("t-now-row").hidden = false;
    rib.setAttribute("aria-label", fill(ds.aria, { city: name, days: String(c.s[2]) }));
  }

  sel.addEventListener("change", () => show(sel.value));
  show(sel.value);
})();
