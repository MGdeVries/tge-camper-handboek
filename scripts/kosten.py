#!/usr/bin/env python3
"""Bouwt de kostenpagina's (docs/kosten/*.md) uit de Spritmonitor-gegevens.

Bron:
  1. Spritmonitor-API, als SPRITMONITOR_TOKEN en SPRITMONITOR_APP_ID zijn gezet
     (GitHub Actions secrets). Tankbeurten en kosten worden dan opnieuw opgehaald
     en naar docs/data/*.csv geschreven.
  2. Anders de CSV-bestanden in docs/data/.

Begroting: docs/data/budget.csv.
Alleen datum, soort, bedrag, km-stand, liters en brandstof worden gebruikt;
notities en locaties uit Spritmonitor komen niet op de site.
Alleen standaardbibliotheek.
"""
import csv
import datetime as dt
import json
import os
import sys
import urllib.request
from collections import OrderedDict, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "docs/data"
OUT = ROOT / "docs/kosten"
SNIP = ROOT / "snippets"
FUEL_CSV = DATA / "spritmonitor-tankbeurten.csv"
COST_CSV = DATA / "spritmonitor-kosten.csv"
API = "https://api.spritmonitor.de/v1"
PUBLIC_URL = "https://www.spritmonitor.de/de/detailansicht/1648815.html"
MND = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]
TODAY = dt.date.today()

# categorie-sleutel, titel, pagina, kleurslot
CATS = [
    ("brandstof", "Brandstof + AdBlue", "brandstof.md", 1),
    ("onderhoud", "Onderhoud", "onderhoud.md", 2),
    ("reparatie", "Reparatie", "reparatie.md", 3),
    ("verzekering", "Verzekering", "verzekering.md", 4),
    ("mrb", "MRB", "mrb.md", 5),
    ("overig", "Overig", "overig.md", 6),
]
TITEL = {k: t for k, t, _, _ in CATS}
SLOT = {k: s for k, _, _, s in CATS}

# Spritmonitor-kostensoort -> categorie en Nederlandse naam
SOORT = {
    "versicherung": ("verzekering", "Verzekering"),
    "steuer": ("mrb", "Motorrijtuigenbelasting"),
    "wartung": ("onderhoud", "Onderhoudsbeurt"),
    "inspektion": ("onderhoud", "Inspectie"),
    "ölwechsel": ("onderhoud", "Olie verversen"),
    "reifenwechsel": ("onderhoud", "Banden"),
    "reifen": ("onderhoud", "Banden"),
    "tüv": ("onderhoud", "Keuring / APK"),
    "hu/au": ("onderhoud", "Keuring / APK"),
    "reparatur": ("reparatie", "Reparatie"),
    "zubehör": ("overig", "Accessoires"),
    "pflege": ("overig", "Verzorging / wassen"),
    "parkgebühr": ("overig", "Parkeren"),
    "maut": ("overig", "Tol / vignet"),
    "finanzierung": ("overig", "Financiering"),
    "sonstiges": ("overig", "Overig"),
}


# ------------------------------------------------------------------ API
def api_get(path, token, app_id):
    req = urllib.request.Request(f"{API}{path}", headers={
        "Authorization": f"Bearer {token}", "Application-ID": app_id,
        "User-Agent": "tge-camper-handboek kosten"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if isinstance(data, dict) and data.get("errors"):
        raise RuntimeError(f"API weigerde {path}: {data.get('errormessages')}")
    return data


def first(d, *keys, default=""):
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return default


def api_paged(path, token, app_id):
    out, offset = [], 0
    while True:
        sep = "&" if "?" in path else "?"
        page = api_get(f"{path}{sep}limit=100&offset={offset}", token, app_id)
        if not page:
            break
        out += page
        offset += len(page)
        if len(page) < 100:
            break
    return out


def refresh_from_api():
    token, app_id = os.environ.get("SPRITMONITOR_TOKEN"), os.environ.get("SPRITMONITOR_APP_ID")
    if not (token and app_id):
        return "CSV in de repo (overgenomen van de openbare Spritmonitor-pagina)"
    try:
        vid = os.environ.get("SPRITMONITOR_VEHICLE_ID", "1648815")
        ids = [str(v.get("id")) for v in api_get("/vehicles.json", token, app_id)]
        if vid not in ids:
            print(f"Voertuig {vid} niet gevonden ({ids}); eerste wordt gebruikt")
            vid = ids[0]
        sorts = {}
        try:
            sorts = {str(first(s, "id")): first(s, "name", default="?") for s in api_get("/fuelsorts.json", token, app_id)}
        except Exception as e:
            print(f"fuelsorts.json niet gelezen: {e}")
        fuel = api_paged(f"/vehicle/{vid}/fuelings.json", token, app_id)
        costs = api_paged(f"/vehicle/{vid}/costsnotes.json", token, app_id)
        if fuel:
            print("Velden fuelings:", sorted(fuel[0].keys()))
        if costs:
            print("Velden costsnotes:", sorted(costs[0].keys()))
        ctypes = {}
        try:
            ctypes = {str(first(c, "id")): first(c, "name", default="?") for c in api_get("/costtypes.json", token, app_id)}
        except Exception as e:
            print(f"costtypes.json niet gelezen: {e}")
        with FUEL_CSV.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["datum", "km", "trip", "liters", "verbruik", "kosten", "brandstof", "land", "kenmerken", "wegtype"])
            for e in fuel:
                # bewust GEEN locatie, tankstation, straat of notitie: daaruit is af te leiden waar de eigenaar woont
                w.writerow([first(e, "date"), first(e, "odometer"), first(e, "trip"), first(e, "quantity"),
                            first(e, "consumption"), first(e, "cost"),
                            sorts.get(str(first(e, "fuelsortid")), first(e, "fuelsortid")),
                            first(e, "country"), first(e, "attributes"), first(e, "streets")])
        with COST_CSV.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["datum", "soort", "bedrag", "km", "notitie"])
            for c in costs:
                tid = str(first(c, "costtypeid", "costtype"))
                w.writerow([first(c, "date"), ctypes.get(tid, tid), first(c, "cost"), first(c, "odometer"),
                            schoon(first(c, "note"))])
        return "Spritmonitor-API (automatisch bijgewerkt)"
    except Exception as e:
        print(f"API niet gelukt, CSV wordt gebruikt: {e}", file=sys.stderr)
        return "CSV in de repo (API-ophalen mislukt)"


# ------------------------------------------------------------------ data
def schoon(t):
    """Haalt persoonsgegevens uit notities voordat ze in de openbare repo komen."""
    import re
    t = str(t or "").replace("\r", "")
    pats = [
        r"[\w.+-]+@[\w-]+\.[\w.]+",                                  # e-mail
        r"\bNL\d{2}\s?[A-Z]{4}(?:\s?\d{4}){2}\s?\d{2}\b",            # IBAN
        r"\bNL\d{9}B\d{2}\b",                                       # btw-nummer
        r"\b[A-HJ-NPR-Z0-9]{17}\b",                                   # VIN
        r"\b(?=[A-Z0-9-]*\d)(?=[A-Z0-9-]*[A-Z])[A-Z0-9]{1,3}-[A-Z0-9]{2,3}-[A-Z0-9]{1,3}\b",  # kenteken
        r"(?:\+31|\b0)[\s-]?\d(?:[\s-]?\d){8}\b",                    # telefoon
        r"(?i)\b(?:kvk|klant|order|offerte|factuur)(?:nummer|nr\.?)?[:\s]*\d{4,}",
    ]
    for p in pats:
        t = re.sub(p, "[verwijderd]", t)
    return t.strip()


def num(x):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return None


def pdate(s):
    s = s.strip()[:10]
    try:
        return dt.datetime.strptime(s, "%d.%m.%Y").date()
    except ValueError:
        return dt.date.fromisoformat(s)


def is_adblue(b):
    return b.lower().replace(" ", "") in ("adblue", "ab")


def brandstofnaam(b):
    l = b.lower()
    if "hvo" in l:
        return "HVO100"
    if "gtl" in l:
        return "GTL"
    if is_adblue(b):
        return "AdBlue"
    return "Diesel"


def load():
    fuel = []
    with FUEL_CSV.open() as f:
        for r in csv.DictReader(f):
            fuel.append({"datum": pdate(r["datum"]), "km": num(r["km"]), "liters": num(r["liters"]) or 0.0,
                         "verbruik": num(r["verbruik"]), "bedrag": num(r["kosten"]) or 0.0,
                         "brandstof": brandstofnaam(r["brandstof"] or ""), "trip": num(r.get("trip")),
                         "land": (r.get("land") or "").strip(), "kenmerken": (r.get("kenmerken") or "").strip(),
                         "wegtype": (r.get("wegtype") or "").strip()})
    fuel.sort(key=lambda r: (r["datum"], r["km"] or 0))
    costs = []
    with COST_CSV.open() as f:
        for r in csv.DictReader(f):
            cat, naam = SOORT.get(r["soort"].strip().lower(), ("overig", r["soort"].strip()))
            costs.append({"datum": pdate(r["datum"]), "categorie": cat, "soort": naam,
                          "bedrag": num(r["bedrag"]), "km": num(r["km"]),
                          "notitie": schoon(r.get("notitie", "")), "spsoort": r["soort"].strip().lower()})
    costs.sort(key=lambda r: r["datum"])
    budget = {}
    with (DATA / "budget.csv").open() as f:
        for r in csv.DictReader(f):
            budget[int(r["jaar"])] = {k: float(v) for k, v in r.items() if k != "jaar"}
    return fuel, costs, budget


# ------------------------------------------------------------------ opmaak
def nl(x, d=0):
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def eur(x, d=0):
    return "–" if x is None else f"€ {nl(x, d)}"


def nice_top(v):
    """Ronde as: kleinste nette stap waarbij de as in hoogstens 6 stappen boven v uitkomt."""
    import math
    if v <= 0:
        return 1, 1
    exp = 10 ** math.floor(math.log10(v / 6))
    for m in (1, 2, 2.5, 5, 10, 20):
        step = m * exp
        n = math.ceil(v / step - 1e-9)
        if n <= 6:
            return n * step, step
    return v, v / 4


def legend(items):
    return '<div class="kleg">' + "".join(
        f'<span style="--sw:var(--{c})">{n}</span>' for n, c in items) + "</div>"


def _frame(labels, top, step, unit, h=240):
    w, ml, mr, mt, mb = 720, 58, 8, 10, 26
    pw, ph = w - ml - mr, h - mt - mb
    parts = [f'<svg viewBox="0 0 {w} {h}" role="img">']
    v = 0.0
    while v <= top + 1e-9:
        y = mt + ph - ph * v / top
        d = 0 if float(step).is_integer() else (1 if float(step * 10).is_integer() else 2)
        lab = f"€ {nl(v, d)}" if unit in ("€", "€/l") else nl(v, d)
        parts.append(f'<line class="g" x1="{ml}" x2="{w - mr}" y1="{y:.1f}" y2="{y:.1f}"/>')
        parts.append(f'<text class="t" x="{ml - 6}" y="{y + 4:.1f}" text-anchor="end">{lab}</text>')
        v += step
    slot = pw / max(len(labels), 1)
    every = 1 if len(labels) <= 16 else (2 if len(labels) <= 32 else 3)
    for i, lab in enumerate(labels):
        if i % every == 0:
            parts.append(f'<text class="t" x="{ml + (i + 0.5) * slot:.1f}" y="{h - 8}" text-anchor="middle">{lab}</text>')
    return parts, (ml, mt, pw, ph, slot)


def _bar(x, y, bw, bh, cls, tip, rounded=True):
    if bh <= 0:
        return ""
    r = min(4.0, bw / 2, bh) if rounded else 0
    return (f'<path class="seg {cls}" d="M{x:.1f},{y + bh:.1f} V{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} '
            f'H{x + bw - r:.1f} Q{x + bw:.1f},{y:.1f} {x + bw:.1f},{y + r:.1f} V{y + bh:.1f} Z"><title>{tip}</title></path>')


def chart_stacked(title, labels, series, unit="€"):
    """series: list of (naam, kleur, [waarden])"""
    totals = [sum(s[2][i] for s in series) for i in range(len(labels))]
    top, step = nice_top(max(totals) if totals else 0)
    parts, (ml, mt, pw, ph, slot) = _frame(labels, top, step, unit)
    bw = min(44.0, slot * 0.62)
    for i, lab in enumerate(labels):
        x = ml + i * slot + (slot - bw) / 2
        base = mt + ph
        nz = [k for k, s in enumerate(series) if s[2][i] > 0]
        for k, (naam, kleur, vals) in enumerate(series):
            v = vals[i]
            if v <= 0:
                continue
            bh = ph * v / top
            base -= bh
            parts.append(_bar(x, base, bw, bh, kleur, f"{lab} · {naam}: {eur(v)}", rounded=(k == nz[-1])))
    parts.append("</svg>")
    leg = legend([(n, c) for n, c, v in series if any(v)])
    return f'\n<div class="kchart" markdown="0"><h4>{title}</h4>{leg}{"".join(parts)}</div>\n'


def chart_grouped(title, labels, series, unit="€"):
    """series: list of (naam, kleur, [waarden of None])"""
    vmax = max((v for s in series for v in s[2] if v), default=0)
    top, step = nice_top(vmax)
    parts, (ml, mt, pw, ph, slot) = _frame(labels, top, step, unit)
    n = len(series)
    bw = min(20.0, slot * 0.78 / n)
    for i, lab in enumerate(labels):
        x0 = ml + i * slot + (slot - bw * n - 2 * (n - 1)) / 2
        for k, (naam, kleur, vals) in enumerate(series):
            v = vals[i]
            if not v:
                continue
            bh = ph * v / top
            tip = f"{lab} · {naam}: {eur(v) if unit == '€' else nl(v, 2) + ' ' + unit}"
            parts.append(_bar(x0 + k * (bw + 2), mt + ph - bh, bw, bh, kleur, tip))
    parts.append("</svg>")
    leg = legend([(nm, c) for nm, c, _ in series]) if n > 1 else ""
    return f'\n<div class="kchart" markdown="0"><h4>{title}</h4>{leg}{"".join(parts)}</div>\n'


def tiles(items):
    return '\n<div class="ktiles" markdown="0">' + "".join(
        f"<div><small>{k}</small><b>{v}</b><small>{s}</small></div>" for k, v, s in items) + "</div>\n"



def kort(t, n=70):
    t = next((l.strip() for l in str(t or "").splitlines() if l.strip()), "")
    t = t.replace("|", "\\|")
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


def lang(t):
    return len(str(t or "").strip()) > 70 or len([l for l in str(t or "").splitlines() if l.strip()]) > 1


def toelichting(rows, titel_fn):
    """Uitklapblokken met de volledige notitie (factuurregels)."""
    L = []
    for r in rows:
        if r.get("notitie") and lang(r["notitie"]):
            L.append(f'??? note "{titel_fn(r)}"\n')
            L.append("    ```text")
            for l in r["notitie"].splitlines():
                L.append("    " + l.rstrip())
            L.append("    ```\n")
    return L


# ------------------------------------------------------------------ berekeningen
def km_per_jaar(fuel):
    """Gereden km per jaar uit de km-standen bij het tanken."""
    pts = [(r["datum"], r["km"]) for r in fuel if r["km"] is not None]
    out = defaultdict(float)
    for (d0, k0), (d1, k1) in zip(pts, pts[1:]):
        out[d1.year] += k1 - k0
    return out


def per_jaar_cat(fuel, costs):
    t = defaultdict(lambda: defaultdict(float))
    for r in fuel:
        t[r["datum"].year]["brandstof"] += r["bedrag"]
    for r in costs:
        if r["bedrag"]:
            t[r["datum"].year][r["categorie"]] += r["bedrag"]
    return t


def maanden(fuel, costs):
    d0 = min([r["datum"] for r in fuel] + [r["datum"] for r in costs])
    y, m = d0.year, d0.month
    out = []
    while (y, m) <= (TODAY.year, TODAY.month):
        out.append((y, m))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def mlabel(y, m):
    return f"{MND[m - 1]} {str(y)[2:]}"


# ------------------------------------------------------------------ pagina's
def page_index(fuel, costs, budget, bron, pj, kmj):
    jaren = sorted(pj)
    L = ["# Kosten\n",
         "Alle operationele kosten van de bus, zoals bijgehouden in "
         f"[Spritmonitor]({PUBLIC_URL}): brandstof en AdBlue, onderhoud, reparaties, verzekering, MRB en overige kosten. "
         "De ombouw tot camper staat hier niet in.\n",
         f"*Bron: {bron}. Bijgewerkt t/m {max(r['datum'] for r in fuel + costs):%d-%m-%Y}.*\n"]
    totaal = sum(sum(v.values()) for v in pj.values())
    kmtot = sum(kmj.values())
    dit = sum(pj[TODAY.year].values())
    bud = sum(budget.get(TODAY.year, {}).values()) or None
    L.append(tiles([
        ("Totaal sinds aflevering", eur(totaal), f"{nl(kmtot)} km gereden"),
        ("Kosten per km", f"€ {nl(totaal / kmtot, 2)}", "alle soorten samen"),
        (f"Kosten {TODAY.year}", eur(dit), f"begroot {eur(bud)}" if bud else "niet vooraf begroot"),
        ("Aandeel brandstof", f"{nl(100 * sum(v['brandstof'] for v in pj.values()) / totaal)} %", "van alle kosten"),
    ]))
    L.append(chart_stacked("Kosten per jaar per soort", [str(j) for j in jaren],
                           [(TITEL[k], f"c{SLOT[k]}", [pj[j][k] for j in jaren]) for k, *_ in CATS]))
    bj = sorted(set(jaren) | set(budget))
    L.append(chart_grouped("Begroot en gerealiseerd per jaar", [str(j) for j in bj], [
        ("Begroot", "cb", [sum(budget[j].values()) if j in budget else None for j in bj]),
        ("Gerealiseerd", "c1", [sum(pj[j].values()) if j in pj else None for j in bj])]))
    L.append("\n## Per jaar per soort\n")
    L.append("| Soort | " + " | ".join(str(j) for j in jaren) + " | Totaal |")
    L.append("|---|" + "---:|" * (len(jaren) + 1))
    for k, t, p, _ in CATS:
        L.append(f"| [{t}]({p}) | " + " | ".join(eur(pj[j][k]) for j in jaren) + f" | {eur(sum(pj[j][k] for j in jaren))} |")
    L.append("| **Totaal** | " + " | ".join(f"**{eur(sum(pj[j].values()))}**" for j in jaren) + f" | **{eur(totaal)}** |")
    L.append("| Gereden km | " + " | ".join(nl(kmj[j]) for j in jaren) + f" | {nl(kmtot)} |")
    L.append("| € per 100 km | " + " | ".join(nl(100 * sum(pj[j].values()) / kmj[j], 2) if kmj[j] else "–" for j in jaren) +
             f" | {nl(100 * totaal / kmtot, 2)} |")
    L.append("\n*2025 begint bij aflevering in maart. Het lopende jaar is nog niet compleet.*\n")

    L.append("## Begroting\n")
    L.append("Uitgangspunten (prijspeil 2026, incl. btw, geen inflatie):\n")
    L.append("- **Brandstof + AdBlue:** 22.000 km × 9,4 l/100 km × € 2,50 per liter HVO100, plus ±€ 30 AdBlue.")
    L.append("- **Onderhoud:** het begrote bedrag uit het [jaarplan](../onderhoud/jaarplan.md).")
    L.append("- **Reparatie:** buffer voor onvoorziene reparaties: € 300 per jaar t/m 2029, € 600 in 2030–2034, € 900 vanaf 2035.")
    L.append("- **Verzekering:** huidige premie € 106,23 per maand. **MRB:** € 211 per kwartaal (bestelauto); bij inschrijving als kampeerauto verandert dit.")
    L.append("- **Overig** wordt niet begroot.\n")
    L.append("| Jaar | " + " | ".join(t for k, t, *_ in CATS if k != "overig") + " | Totaal |")
    L.append("|---|" + "---:|" * 6)
    for j in sorted(budget):
        b = budget[j]
        L.append(f"| {j} | " + " | ".join(eur(b.get(k)) for k, *_ in CATS if k != "overig") + f" | **{eur(sum(b.values()))}** |")
    L.append("\nDe begroting staat in `docs/data/budget.csv`.\n")

    L.append("## Alle kostenregels\n")
    L.append("| Datum | Soort | Omschrijving | Notitie | Km-stand | Liters | Bedrag |")
    L.append("|---|---|---|---|---:|---:|---:|")
    rows = [(r["datum"], "brandstof", r["brandstof"], "", r["km"], r["liters"], r["bedrag"]) for r in fuel] + \
           [(r["datum"], r["categorie"], r["soort"], r["notitie"], r["km"], None, r["bedrag"]) for r in costs]
    for d, k, oms, nt, km, l, b in sorted(rows, key=lambda x: (x[0], x[4] or 0), reverse=True):
        p = dict((c[0], c[2]) for c in CATS)[k]
        L.append(f"| {d:%d-%m-%Y} | [{TITEL[k]}]({p}) | {oms} | {kort(nt, 50)} | {nl(km) if km else '–'} | "
                 f"{nl(l, 2) if l else ''} | {eur(b, 2) if b is not None else '*geen bedrag*'} |")
    L.append(f"\n{len(rows)} regels. Data: [tankbeurten](../data/spritmonitor-tankbeurten.csv) · "
             "[overige kosten](../data/spritmonitor-kosten.csv).\n")
    return "\n".join(L)


def page_cat(key, fuel, costs, budget, pj, kmj, intro):
    titel = TITEL[key]
    rows = [r for r in costs if r["categorie"] == key]
    jaren = sorted(pj)
    bj = sorted(set(jaren) | set(budget)) if key != "overig" else jaren
    met = [r for r in rows if r["bedrag"]]
    totaal = sum(r["bedrag"] for r in met)
    kmtot = sum(kmj.values())
    L = [f"# {titel}\n", intro + "\n"]
    jaren_actief = [j for j in jaren if pj[j][key]]
    gem = totaal / len(jaren_actief) if jaren_actief else 0
    L.append(tiles([
        ("Totaal", eur(totaal), f"{len(met)} posten met bedrag"),
        (f"In {TODAY.year}", eur(pj[TODAY.year][key]),
         f"begroot {eur(budget[TODAY.year][key])}" if TODAY.year in budget and key in budget[TODAY.year] else "niet vooraf begroot"),
        ("Per 1.000 km", f"€ {nl(1000 * totaal / kmtot, 2)}" if kmtot else "–", "sinds aflevering"),
        ("Volgend jaar begroot", eur(budget.get(TODAY.year + 1, {}).get(key)), str(TODAY.year + 1)),
    ]))
    if key != "overig":
        L.append(chart_grouped(f"{titel}: begroot en gerealiseerd per jaar", [str(j) for j in bj], [
            ("Begroot", "cb", [budget[j].get(key) if j in budget else None for j in bj]),
            ("Gerealiseerd", f"c{SLOT[key]}", [pj[j][key] if j in pj else None for j in bj])]))
    soorten = list(OrderedDict.fromkeys(r["soort"] for r in met))
    if len(soorten) > 1:
        slots = [f"c{i + 1}" for i in range(len(soorten))]
        L.append(chart_stacked(f"{titel} per jaar, uitgesplitst", [str(j) for j in jaren],
                               [(s, slots[i], [sum(r["bedrag"] for r in met if r["soort"] == s and r["datum"].year == j)
                                               for j in jaren]) for i, s in enumerate(soorten[:6])]))
    ms = [m for m in maanden(fuel, costs)]
    L.append(chart_grouped(f"{titel} per maand", [mlabel(*m) for m in ms], [
        (titel, f"c{SLOT[key]}", [sum(r["bedrag"] for r in met if (r["datum"].year, r["datum"].month) == m) or None for m in ms])]))
    L.append("## Per jaar\n")
    L.append("| Jaar | Begroot | Gerealiseerd | Verschil | Posten |")
    L.append("|---|---:|---:|---:|---:|")
    for j in bj:
        b = budget.get(j, {}).get(key)
        r = pj[j][key] if j in pj else None
        v = "–" if b is None or r is None else ("+" if r - b > 0 else "−" if r - b < 0 else "") + eur(abs(r - b))
        n = sum(1 for x in met if x["datum"].year == j)
        L.append(f"| {j}{' *(lopend)*' if j == TODAY.year else ''} | {eur(b)} | {eur(r)} | {v} | {n if j in pj else ''} |")
    L.append("\n## Alle regels\n")
    if rows:
        L.append("| Datum | Omschrijving | Notitie | Km-stand | Bedrag |\n|---|---|---|---:|---:|")
        for r in reversed(rows):
            L.append(f"| {r['datum']:%d-%m-%Y} | {r['soort']} | {kort(r['notitie'])} | {nl(r['km']) if r['km'] else '–'} | "
                     f"{eur(r['bedrag'], 2) if r['bedrag'] is not None else '*geen bedrag*'} |")
        tl = toelichting(list(reversed(rows)), lambda r: f"{r['datum']:%d-%m-%Y} · {r['soort']} · "
                         f"{eur(r['bedrag'], 2) if r['bedrag'] is not None else 'geen bedrag'}")
        if tl:
            L.append("\n### Toelichting per post\n")
            L += tl
        leeg = len(rows) - len(met)
        if leeg:
            L.append(f"\n*{leeg} regel(s) zonder bedrag in Spritmonitor. Vul het bedrag van de rekening daar aan, dan telt het mee.*")
    else:
        L.append("*Nog geen regels.*")
    L.append("\n[← Alle kosten](index.md)\n")
    return "\n".join(L)


def page_brandstof(fuel, costs, budget, pj, kmj):
    tank = [r for r in fuel if r["brandstof"] != "AdBlue"]
    ab = [r for r in fuel if r["brandstof"] == "AdBlue"]
    km0, km1 = tank[0]["km"], tank[-1]["km"]
    afstand = km1 - km0
    liters = sum(r["liters"] for r in tank[1:])
    gem = 100 * liters / afstand
    betaald = [r for r in tank if r["bedrag"] > 0]
    prijs = sum(r["bedrag"] for r in betaald) / sum(r["liters"] for r in betaald)
    vb = [r["verbruik"] for r in tank if r["verbruik"] and r["verbruik"] > 1]
    ab_l = sum(r["liters"] for r in ab[1:]) if len(ab) > 1 else 0
    ab_km = ab[-1]["km"] - ab[0]["km"] if len(ab) > 1 else 0

    # per maand
    mm = OrderedDict()
    prev = km0
    for r in tank[1:]:
        m = mm.setdefault((r["datum"].year, r["datum"].month), {"l": 0.0, "km": 0.0, "eur": 0.0, "pl": 0.0, "pe": 0.0})
        m["l"] += r["liters"]
        m["km"] += r["km"] - prev
        prev = r["km"]
    for r in fuel:
        m = mm.setdefault((r["datum"].year, r["datum"].month), {"l": 0.0, "km": 0.0, "eur": 0.0, "pl": 0.0, "pe": 0.0})
        m["eur"] += r["bedrag"]
        if r["brandstof"] != "AdBlue" and r["bedrag"] > 0:
            m["pl"] += r["liters"]
            m["pe"] += r["bedrag"]
    mm = OrderedDict(sorted(mm.items()))
    ms = maanden(fuel, costs)
    jaren = sorted(pj)
    bj = sorted(set(jaren) | set(budget))

    L = ["# Brandstof + AdBlue\n",
         f"Alle tankbeurten en AdBlue-bijvullingen uit [Spritmonitor]({PUBLIC_URL}). "
         f"Bijgewerkt t/m **{tank[-1]['datum']:%d-%m-%Y}** bij **{nl(km1)} km**.\n"]
    L.append(tiles([
        ("Gemiddeld verbruik", f"{nl(gem, 2)} l/100 km", f"1 op {nl(100 / gem, 1)}"),
        ("Brandstof per 100 km", f"€ {nl(100 * sum(r['bedrag'] for r in tank[1:]) / afstand, 2)}", f"gem. € {nl(prijs, 2)}/l"),
        (f"In {TODAY.year}", eur(pj[TODAY.year]["brandstof"]),
         f"begroot {eur(budget[TODAY.year]['brandstof'])}" if TODAY.year in budget else "niet vooraf begroot"),
        ("AdBlue", f"±{nl(1000 * ab_l / ab_km, 1)} l/1.000 km" if ab_km else "–", "ruwe schatting"),
    ]))
    L.append(chart_grouped("Brandstof + AdBlue: begroot en gerealiseerd per jaar", [str(j) for j in bj], [
        ("Begroot", "cb", [budget[j]["brandstof"] if j in budget else None for j in bj]),
        ("Gerealiseerd", "c1", [pj[j]["brandstof"] if j in pj else None for j in bj])]))
    soorten = ["HVO100", "Diesel", "GTL", "AdBlue"]
    L.append(chart_stacked("Kosten per maand per brandstof", [mlabel(*m) for m in ms],
                           [(s, f"c{i + 1}", [sum(r["bedrag"] for r in fuel if r["brandstof"] == s and
                                                  (r["datum"].year, r["datum"].month) == m) for m in ms])
                            for i, s in enumerate(soorten)]))
    L.append(chart_grouped("Verbruik per maand (l/100 km)", [mlabel(*m) for m in ms], [
        ("Verbruik", "c3", [100 * mm[m]["l"] / mm[m]["km"] if m in mm and mm[m]["km"] else None for m in ms])], unit="l/100 km"))
    L.append(chart_grouped("Gemiddelde literprijs per maand (€/l)", [mlabel(*m) for m in ms], [
        ("Prijs", "c4", [mm[m]["pe"] / mm[m]["pl"] if m in mm and mm[m]["pl"] else None for m in ms])], unit="€/l"))
    ro = rijomstandigheden(fuel)
    for dim, kleur in (("Rijstijl", "c2"), ("Wegtype", "c5"), ("Land", "c6")):
        g = ro[dim]
        if g:
            L.append(chart_grouped(f"Verbruik per {dim.lower()} (l/100 km)", list(g.keys()), [
                ("Verbruik", kleur, [100 * x["l"] / x["km"] for x in g.values()])], unit="l/100 km"))
    L.append('!!! note "Rekenwijze"\n'
             "    Verbruik = getankte liters na de eerste tankbeurt gedeeld door de gereden km. Spritmonitor rekent per volle "
             "tank en kan iets afwijken. Per maand is het een benadering: een tankbeurt telt mee in de maand waarin je tankt.\n")

    L.append("## Per jaar\n")
    L.append("| Jaar | Gereden km | Liters | l/100 km | Begroot | Gerealiseerd | € per 100 km |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    jl = defaultdict(float)
    for (y, _), m in mm.items():
        jl[y] += m["l"]
    for j in bj:
        b = budget.get(j, {}).get("brandstof")
        r = pj[j]["brandstof"] if j in pj else None
        k = kmj.get(j)
        L.append(f"| {j}{' *(lopend)*' if j == TODAY.year else ''} | {nl(k) if k else '–'} | {nl(jl[j]) if j in jl else '–'} | "
                 f"{nl(100 * jl[j] / k, 2) if k else '–'} | {eur(b)} | {eur(r)} | {nl(100 * r / k, 2) if r and k else '–'} |")

    L.append("\n## Per brandstofsoort\n")
    L.append("| Brandstof | Tankbeurten | Liters | Gem. verbruik per tankbeurt | Gem. prijs per liter |")
    L.append("|---|---:|---:|---:|---:|")
    for s in soorten:
        rs = [r for r in fuel if r["brandstof"] == s]
        if not rs:
            continue
        v = [r["verbruik"] for r in rs if r["verbruik"] and r["verbruik"] > 1]
        pb = [r for r in rs if r["bedrag"] > 0]
        L.append(f"| {s} | {len(rs)} | {nl(sum(r['liters'] for r in rs))} | "
                 f"{nl(sum(v) / len(v), 2) + ' l/100 km' if v and s != 'AdBlue' else '–'} | "
                 f"{'€ ' + nl(sum(r['bedrag'] for r in pb) / sum(r['liters'] for r in pb), 2) if pb else '–'} |")
    L.append(f"\nLaagste / hoogste verbruik per tankbeurt: {nl(min(vb), 2)} / {nl(max(vb), 2)} l/100 km. "
             "De bus rijdt vrijwel alleen op HVO100; met zo weinig dieseltankbeurten is het verschil in verbruik niet betrouwbaar "
             "te bepalen. Zie ook [HVO100](../onderhoud/hvo100.md).\n")

    L.append("## Rijomstandigheden\n")
    L.append("Gewogen verbruik van de volle tankbeurten (liters gedeeld door de gereden km sinds de vorige tankbeurt), "
             "gegroepeerd op wat je in Spritmonitor bij de tankbeurt hebt aangevinkt.\n")
    for dim, g in ro.items():
        if not g:
            continue
        L.append(f"| {dim} | Tankbeurten | Km | l/100 km |\n|---|---:|---:|---:|")
        for k, x in sorted(g.items(), key=lambda kv: -kv[1]["km"]):
            L.append(f"| {k} | {x['n']} | {nl(x['km'])} | {nl(100 * x['l'] / x['km'], 2)} |")
        L.append("")
    L.append("*De tankbeurten in het Verenigd Koninkrijk (augustus 2025) staan in Spritmonitor deels als België. "
             "Pas het land daar aan, dan klopt deze tabel vanzelf.*\n")
    L.append("## AdBlue\n")
    L.append("Het gemiddelde telt de eerste vulling niet mee en gaat ervan uit dat de tank bij de eerste en de laatste vulling "
             "allebei vol was. Met zo weinig bijvullingen is het een ruwe schatting; Spritmonitor telt de eerste vulling wel mee "
             "en komt daardoor op ruim het dubbele. Vul steeds tot vol, dan wordt het vanzelf nauwkeuriger.\n")

    L.append("## Per maand\n")
    L.append("| Maand | Gereden km | Liters | l/100 km | €/l | Kosten |\n|---|---:|---:|---:|---:|---:|")
    for (y, mo), m in reversed(mm.items()):
        L.append(f"| {MND[mo - 1]} {y} | {nl(m['km'])} | {nl(m['l'])} | {nl(100 * m['l'] / m['km'], 1) if m['km'] else '–'} | "
                 f"{nl(m['pe'] / m['pl'], 2) if m['pl'] else '–'} | {eur(m['eur'])} |")

    L.append("\n## Alle tankbeurten\n")
    L.append("| Datum | Km-stand | Brandstof | Liters | l/100 km | €/l | Bedrag |\n|---|---:|---|---:|---:|---:|---:|")
    for r in reversed(fuel):
        L.append(f"| {r['datum']:%d-%m-%Y} | {nl(r['km'])} | {r['brandstof']} | {nl(r['liters'], 2)} | "
                 f"{nl(r['verbruik'], 2) if r['verbruik'] and r['brandstof'] != 'AdBlue' else '–'} | "
                 f"{nl(r['bedrag'] / r['liters'], 2) if r['liters'] and r['bedrag'] else '–'} | {eur(r['bedrag'], 2)} |")
    L.append("\n[← Alle kosten](index.md)\n")
    return "\n".join(L)



STIJL = {"slow": "Rustig", "normal": "Normaal", "fast": "Snel"}
WEG = {"autobahn": "snelweg", "land": "buitenweg", "city": "stad"}
LAND = {"NL": "Nederland", "D": "Duitsland", "B": "België", "S": "Zweden", "GB": "Verenigd Koninkrijk",
        "F": "Frankrijk", "A": "Oostenrijk", "CH": "Zwitserland", "I": "Italië", "DK": "Denemarken", "MA": "Marokko"}


def rijomstandigheden(fuel):
    tank = [r for r in fuel if r["brandstof"] != "AdBlue"]
    rows, prev = [], None
    for r in tank:
        trip = r["trip"] if r["trip"] else (r["km"] - prev if prev is not None and r["km"] else None)
        prev = r["km"] if r["km"] else prev
        if r["verbruik"] and r["verbruik"] > 1 and trip:
            rows.append((r, trip))

    def groep(keyfn):
        g = OrderedDict()
        for r, trip in rows:
            k = keyfn(r)
            if not k:
                continue
            x = g.setdefault(k, {"n": 0, "km": 0.0, "l": 0.0})
            x["n"] += 1
            x["km"] += trip
            x["l"] += r["liters"]
        return g

    def stijl(r):
        for t in r["kenmerken"].split(","):
            if t in STIJL:
                return STIJL[t]
        return None

    def weg(r):
        ts = [WEG[t] for t in ("autobahn", "land", "city") if t in r["wegtype"].split(",")]
        return " + ".join(ts) if ts else None

    return {
        "Rijstijl": groep(stijl),
        "Aanhanger": groep(lambda r: ("Met aanhanger" if "trailer" in r["kenmerken"] else "Zonder aanhanger") if r["kenmerken"] else None),
        "Wegtype": groep(weg),
        "Land": groep(lambda r: LAND.get(r["land"], r["land"]) if r["land"] else None),
    }


def snippet_olie(fuel, costs):
    import re
    pts = [(r["datum"], r["km"]) for r in fuel if r["km"]]

    def km_op(d):
        voor = [p for p in pts if p[0] <= d]
        na = [p for p in pts if p[0] >= d]
        if voor and na:
            (d0, k0), (d1, k1) = voor[-1], na[0]
            return k0 if d1 == d0 else k0 + (k1 - k0) * (d - d0).days / (d1 - d0).days
        return (voor or na)[-1][1]

    events = []
    for r in costs:
        n = r["notitie"]
        m = re.search(r"(?i)added\s+(\d+)\s*cc", n)
        wissel = r["spsoort"] in ("ölwechsel",) or re.search(r"(?i)olie ?service|oil change", n)
        if not (m or wissel):
            continue
        km, geschat = (r["km"], False) if r["km"] else (km_op(r["datum"]), True)
        pc = re.findall(r"(?<![\d,.])(\d{1,3})\s*%", n) if m else []
        events.append({"datum": r["datum"], "km": km, "geschat": geschat, "cc": int(m.group(1)) if m else 0,
                       "wissel": bool(wissel) and not m, "peil": " → ".join(pc[:2]) + " %" if pc else ""})
    events.sort(key=lambda e: e["datum"])
    if not events:
        return "*Nog geen bijvulnotities.*"

    L = ["| Datum | Km-stand | Gebeurtenis | Bijgevuld | Peilstok |", "|---|---:|---|---:|---|"]
    for e in reversed(events):
        kms = ("±" if e["geschat"] else "") + nl(e["km"])
        L.append(f"| {e['datum']:%d-%m-%Y} | {kms} | {'Olie ververst' if e['wissel'] else 'Olie bijgevuld'} | "
                 f"{str(e['cc']) + ' cc' if e['cc'] else '–'} | {e['peil'] or '–'} |")

    # per interval tussen olieverversingen
    grenzen = [(fuel[0]["datum"], fuel[0]["km"], "aflevering")] + \
              [(e["datum"], e["km"], "olieverversing") for e in events if e["wissel"]]
    eind = (max(p[0] for p in pts), max(p[1] for p in pts))
    L += ["", "| Periode | Van km | Tot km | Gereden | Bijgevuld | Per 1.000 km |", "|---|---:|---:|---:|---:|---:|"]
    for i, (d0, k0, naam) in enumerate(grenzen):
        d1, k1 = (grenzen[i + 1][0], grenzen[i + 1][1]) if i + 1 < len(grenzen) else eind
        cc = sum(e["cc"] for e in events if d0 <= e["datum"] < d1 or (i + 1 == len(grenzen) and e["datum"] >= d0 and not e["wissel"]))
        lopend = " *(lopend)*" if i + 1 == len(grenzen) else ""
        L.append(f"| {d0:%m-%Y} – {d1:%m-%Y}{lopend} | {nl(k0)} | {nl(k1)} | {nl(k1 - k0)} | {cc} cc | "
                 f"{nl(1000 * cc / (k1 - k0)) if k1 > k0 else '–'} cc |")
    totaal = sum(e["cc"] for e in events)
    L.append(f"\nIn totaal **{nl(totaal)} cc** bijgevuld over {nl(eind[1] - fuel[0]['km'])} km, gemiddeld "
             f"**{nl(1000 * totaal / (eind[1] - fuel[0]['km']))} cc per 1.000 km**. "
             "Dat is erg laag; fabrikanten noemen meestal pas 0,5 liter per 1.000 km als grens voor normaal olieverbruik. Het werkelijke verbruik is iets hoger, "
             "omdat het peil bij een olieverversing niet altijd op 100 % stond. Km-standen met ± zijn geschat uit de tankbeurten.")
    return "\n".join(L)


def snippet_onderhoud(fuel, costs, budget, pj):
    km = max(r["km"] for r in fuel if r["km"])
    j = TODAY.year
    b = budget.get(j, {}).get("onderhoud")
    L = [tiles([
        ("Km-stand (laatste tankbeurt)", f"{nl(km)} km", f"{max(r['datum'] for r in fuel):%d-%m-%Y}"),
        (f"Onderhoud {j}", eur(pj[j]["onderhoud"]), f"begroot {eur(b)}" if b else "niet vooraf begroot"),
        (f"Begroot {j + 1}", eur(budget.get(j + 1, {}).get("onderhoud")), "onderhoud, zie jaarplan"),
    ])]
    return "\n".join(L)


INTRO = {
    "onderhoud": "Onderhoudsbeurten, olie verversen, banden en APK. Wat er gepland staat, staat in het "
                 "[jaarplan](../onderhoud/jaarplan.md).",
    "reparatie": "Reparaties buiten het gewone onderhoud. De begroting is een buffer die oploopt met de leeftijd van de bus.",
    "verzekering": "Maandelijkse premie van de autoverzekering.",
    "mrb": "Motorrijtuigenbelasting, per kwartaal (tarief bestelauto). Bij inschrijving als kampeerauto verandert het tarief.",
    "overig": "Kosten die niet onder de andere soorten vallen, zoals accessoires, parkeren en tol. Deze worden niet begroot.",
}


def build():
    bron = refresh_from_api()
    fuel, costs, budget = load()
    pj = per_jaar_cat(fuel, costs)
    kmj = km_per_jaar(fuel)
    OUT.mkdir(parents=True, exist_ok=True)
    SNIP.mkdir(exist_ok=True)
    (OUT / "index.md").write_text(page_index(fuel, costs, budget, bron, pj, kmj))
    (OUT / "brandstof.md").write_text(page_brandstof(fuel, costs, budget, pj, kmj))
    for k, _, p, _ in CATS[1:]:
        (OUT / p).write_text(page_cat(k, fuel, costs, budget, pj, kmj, INTRO[k]))
    (SNIP / "olieverbruik.md").write_text(snippet_olie(fuel, costs))
    (SNIP / "onderhoud-stand.md").write_text(snippet_onderhoud(fuel, costs, budget, pj))
    print(f"Kostenpagina's geschreven ({len(fuel)} tankbeurten, {len(costs)} kostenregels; bron: {bron})")


if __name__ == "__main__":
    build()
