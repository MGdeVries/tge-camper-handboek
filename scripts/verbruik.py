#!/usr/bin/env python3
"""Bouwt de pagina docs/voertuig/verbruik.md uit de tankbeurten van Spritmonitor.

Bron van de tankbeurten:
  1. De Spritmonitor-API, als SPRITMONITOR_TOKEN en SPRITMONITOR_APP_ID zijn gezet
     (in GitHub Actions als repository secrets). Het resultaat wordt ook naar
     docs/data/spritmonitor-tankbeurten.csv geschreven.
  2. Anders: het CSV-bestand docs/data/spritmonitor-tankbeurten.csv in de repo.

Er gaan alleen datum, km-stand, liters, verbruik, kosten en brandstofsoort naar de
pagina. Notities, locaties en andere velden uit de API worden niet gebruikt.
Alleen standaardbibliotheek, zodat de workflow geen extra pakketten nodig heeft.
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
CSV_PATH = ROOT / "docs/data/spritmonitor-tankbeurten.csv"
PAGE_PATH = ROOT / "docs/voertuig/verbruik.md"
SVG_PATH = ROOT / "docs/voertuig/img/verbruik-per-maand.svg"
API = "https://api.spritmonitor.de/v1"
PUBLIC_URL = "https://www.spritmonitor.de/de/detailansicht/1648815.html"
MAANDEN = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]


# ---------------------------------------------------------------- API
def api_get(path, token, app_id):
    req = urllib.request.Request(
        f"{API}{path}",
        headers={
            "Authorization": f"Bearer {token}",
            "Application-ID": app_id,
            "User-Agent": "tge-camper-handboek verbruiksstatistiek",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if isinstance(data, dict) and data.get("errors"):
        raise RuntimeError(f"API weigerde {path}: {data.get('errormessages')}")
    return data


def first(d, *keys, default=None):
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return default


def fetch_from_api(token, app_id, vehicle_id):
    vehicles = api_get("/vehicles.json", token, app_id)
    ids = [str(v.get("id")) for v in vehicles]
    if vehicle_id not in ids:
        print(f"Voertuig {vehicle_id} niet gevonden, beschikbaar: {ids}; eerste wordt gebruikt")
        vehicle_id = ids[0]

    sorts = {}
    try:
        for s in api_get("/fuelsorts.json", token, app_id):
            sorts[str(first(s, "id"))] = first(s, "name", default="?")
    except Exception as e:  # brandstofnamen zijn handig, niet noodzakelijk
        print(f"fuelsorts.json niet gelezen: {e}")

    entries, offset = [], 0
    while True:
        page = api_get(f"/vehicle/{vehicle_id}/fuelings.json?limit=100&offset={offset}", token, app_id)
        if not page:
            break
        entries += page
        offset += len(page)
        if len(page) < 100:
            break
    if entries:
        # alleen veldnamen loggen, geen waarden
        print("Velden in fuelings.json:", sorted(entries[0].keys()))

    rows = []
    for e in entries:
        datum = str(first(e, "date", default=""))
        sort_id = str(first(e, "fuelsortid", "fuelsort", default=""))
        rows.append({
            "datum": datum,
            "km": first(e, "odometer", default=""),
            "liters": first(e, "quantity", default=""),
            "verbruik": first(e, "consumption", default=""),
            "kosten": first(e, "cost", "price", default=""),
            "brandstof": sorts.get(sort_id, sort_id),
        })
    return rows


# ---------------------------------------------------------------- data
def num(x):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return None


def load_rows():
    token = os.environ.get("SPRITMONITOR_TOKEN")
    app_id = os.environ.get("SPRITMONITOR_APP_ID")
    vehicle = os.environ.get("SPRITMONITOR_VEHICLE_ID", "1648815")
    bron = "CSV in de repo (handmatig overgenomen van de openbare Spritmonitor-pagina)"
    if token and app_id:
        try:
            rows = fetch_from_api(token, app_id, vehicle)
            if rows:
                with CSV_PATH.open("w", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=["datum", "km", "liters", "verbruik", "kosten", "brandstof"])
                    w.writeheader()
                    w.writerows(rows)
                bron = "Spritmonitor-API (automatisch bijgewerkt)"
        except Exception as e:
            print(f"API niet gelukt, val terug op CSV: {e}", file=sys.stderr)
    with CSV_PATH.open() as f:
        raw = list(csv.DictReader(f))
    rows = []
    for r in raw:
        try:
            d = dt.datetime.strptime(r["datum"][:10], "%d.%m.%Y").date()
        except ValueError:
            d = dt.date.fromisoformat(r["datum"][:10])
        rows.append({
            "datum": d, "km": num(r["km"]), "liters": num(r["liters"]) or 0.0,
            "verbruik": num(r["verbruik"]), "kosten": num(r["kosten"]) or 0.0,
            "brandstof": (r["brandstof"] or "").strip(),
        })
    rows.sort(key=lambda r: (r["datum"], r["km"] or 0))
    return rows, bron


def is_adblue(r):
    return r["brandstof"].lower().replace(" ", "") in ("adblue", "ab")


def soort(r):
    b = r["brandstof"].lower()
    if "hvo" in b:
        return "HVO100"
    if "gtl" in b:
        return "GTL"
    if is_adblue(r):
        return "AdBlue"
    return "Diesel (EN 590)"


# ---------------------------------------------------------------- formatting
def nl(x, d=0):
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def bar_svg(labels, values, unit, title):
    """Eén reeks staafjes, voor licht en donker thema; hover via <title>."""
    w, h, ml, mr, mt, mb = 720, 260, 44, 12, 28, 34
    pw, ph = w - ml - mr, h - mt - mb
    vmax = max(values) if values else 1
    top = max(2.0, (int(vmax / 2) + 1) * 2)
    n = len(values)
    slot = pw / max(n, 1)
    bw = max(4.0, min(28.0, slot - 4))
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">',
        "<style>"
        ".t{font:12px system-ui,sans-serif;fill:#666}.g{stroke:#e5e5e5;stroke-width:1}"
        ".b{fill:#257de0}.b:hover{fill:#1b64be}"
        "@media (prefers-color-scheme:dark){.t{fill:#9c9c9c}.g{stroke:#383838}.b{fill:#338ced}.b:hover{fill:#84b9f3}}"
        "</style>",
        f'<text class="t" x="{ml}" y="16">{unit}</text>',
    ]
    for i in range(0, int(top) + 1, 2 if top <= 16 else 4):
        y = mt + ph - ph * i / top
        out.append(f'<line class="g" x1="{ml}" x2="{w - mr}" y1="{y:.1f}" y2="{y:.1f}"/>')
        out.append(f'<text class="t" x="{ml - 6}" y="{y + 4:.1f}" text-anchor="end">{i}</text>')
    for i, (lab, v) in enumerate(zip(labels, values)):
        x = ml + i * slot + (slot - bw) / 2
        bh = ph * v / top
        y = mt + ph - bh
        r = min(4, bw / 2, bh)
        # afgeronde bovenkant, platte basis op de as
        out.append(
            f'<path class="b" d="M{x:.1f},{mt + ph:.1f} V{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} '
            f'H{x + bw - r:.1f} Q{x + bw:.1f},{y:.1f} {x + bw:.1f},{y + r:.1f} V{mt + ph:.1f} Z">'
            f"<title>{lab}: {nl(v, 1)} {unit}</title></path>"
        )
        if n <= 14 or i % 2 == 0:
            out.append(f'<text class="t" x="{x + bw / 2:.1f}" y="{h - 14}" text-anchor="middle">{lab}</text>')
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- page
def build():
    rows, bron = load_rows()
    fuel = [r for r in rows if not is_adblue(r)]
    adblue = [r for r in rows if is_adblue(r)]

    # Totaal: vanaf de eerste volle tank; de eerste tankbeurt telt niet mee.
    km0, km1 = fuel[0]["km"], fuel[-1]["km"]
    afstand = km1 - km0
    liters = sum(r["liters"] for r in fuel[1:])
    gem = 100 * liters / afstand
    kosten = sum(r["kosten"] for r in fuel)
    betaald = [r for r in fuel if r["kosten"] > 0]
    prijs_l = sum(r["kosten"] for r in betaald) / sum(r["liters"] for r in betaald)
    per_100 = 100 * sum(r["kosten"] for r in fuel[1:]) / afstand
    vb = [r["verbruik"] for r in fuel if r["verbruik"] and r["verbruik"] > 1]

    # Per brandstofsoort
    per_soort = OrderedDict()
    for r in fuel:
        s = per_soort.setdefault(soort(r), {"n": 0, "l": 0.0, "eur": 0.0, "vb": []})
        s["n"] += 1
        s["l"] += r["liters"]
        s["eur"] += r["kosten"]
        if r["verbruik"] and r["verbruik"] > 1:
            s["vb"].append(r["verbruik"])

    # Per maand: liters getankt en gereden km (verschil km-stand)
    maand = OrderedDict()
    prev_km = km0
    for r in fuel[1:]:
        key = (r["datum"].year, r["datum"].month)
        m = maand.setdefault(key, {"l": 0.0, "km": 0.0, "eur": 0.0})
        m["l"] += r["liters"]
        m["eur"] += r["kosten"]
        m["km"] += r["km"] - prev_km
        prev_km = r["km"]

    # Per jaar
    jaar = defaultdict(lambda: {"l": 0.0, "km": 0.0, "eur": 0.0})
    for (y, _), m in maand.items():
        for k in m:
            jaar[y][k] += m[k]

    # AdBlue
    ab_l = sum(r["liters"] for r in adblue[1:]) if len(adblue) > 1 else 0.0
    ab_km = (adblue[-1]["km"] - adblue[0]["km"]) if len(adblue) > 1 else 0
    ab_per_1000 = 1000 * ab_l / ab_km if ab_km else None

    labels = [f"{MAANDEN[mo - 1]} {str(y)[2:]}" for (y, mo) in maand]
    values = [100 * m["l"] / m["km"] if m["km"] else 0 for m in maand.values()]
    SVG_PATH.parent.mkdir(parents=True, exist_ok=True)
    SVG_PATH.write_text(bar_svg(labels, values, "l/100 km", "Verbruik per maand"))

    L = []
    a = L.append
    a("# Verbruik, brandstof en AdBlue\n")
    a(f"Tankbeurten van deze bus, bijgehouden op [Spritmonitor]({PUBLIC_URL}). "
      f"Bijgewerkt t/m **{fuel[-1]['datum']:%d-%m-%Y}** bij **{nl(km1)} km**.\n")
    a(f"*Bron: {bron}.*\n")
    a("## Samenvatting\n")
    a("| | |\n|---|---|")
    a(f"| Gemiddeld verbruik | **{nl(gem, 2)} l/100 km** (1 op {nl(100 / gem, 1)}) |")
    a(f"| Gereden sinds eerste tankbeurt | {nl(afstand)} km |")
    a(f"| Getankt (excl. eerste tank) | {nl(liters)} l in {len(fuel)} tankbeurten |")
    a(f"| Laagste / hoogste verbruik per tankbeurt | {nl(min(vb), 2)} / {nl(max(vb), 2)} l/100 km |")
    a(f"| Brandstofkosten | € {nl(kosten)} · **€ {nl(per_100, 2)} per 100 km** · gemiddeld € {nl(prijs_l, 2)}/l |")
    if ab_per_1000:
        a(f"| AdBlue | **±{nl(ab_per_1000, 1)} l per 1.000 km** ({nl(ab_l, 1)} l bijgevuld over {nl(ab_km)} km, zie [AdBlue](#adblue)) |")
    a("")
    a("!!! note \"Rekenwijze\"\n"
      "    Verbruik = getankte liters na de eerste tankbeurt gedeeld door de gereden km. "
      "Spritmonitor rekent per volle tank en kan daardoor iets afwijken. "
      "Het verbruik per maand is een benadering: een tankbeurt telt mee in de maand waarin je tankt.\n")

    a("## Per brandstofsoort\n")
    a("| Brandstof | Tankbeurten | Liters | Gem. verbruik per tankbeurt | Gem. prijs per liter |")
    a("|---|---|---|---|---|")
    for naam, s in per_soort.items():
        g = nl(sum(s["vb"]) / len(s["vb"]), 2) + " l/100 km" if s["vb"] else "–"
        p = f"€ {nl(s['eur'] / s['l'], 2)}" if s["eur"] else "–"
        a(f"| {naam} | {s['n']} | {nl(s['l'])} | {g} | {p} |")
    a("\nDe bus rijdt vrijwel alleen op HVO100. Het verschil in verbruik met gewone diesel is "
      "met zo weinig dieseltankbeurten niet betrouwbaar te bepalen; HVO heeft een iets lagere "
      "dichtheid, dus 2–4 % meer liters is te verwachten (zie [Onderhoudsplan op HVO100]"
      "(../onderhoud/hvo100-onderhoudsplan.md)).\n")

    a("## Verbruik per maand\n")
    a("![Verbruik per maand in l/100 km](img/verbruik-per-maand.svg)\n")
    a("??? info \"Tabel per maand\"\n")
    a("    | Maand | Gereden km | Liters | l/100 km | Kosten |")
    a("    |---|---|---|---|---|")
    for ((y, mo), m), v in zip(maand.items(), values):
        a(f"    | {MAANDEN[mo - 1]} {y} | {nl(m['km'])} | {nl(m['l'])} | {nl(v, 1) if m['km'] else '–'} | € {nl(m['eur'])} |")
    a("")

    a("## Per jaar\n")
    a("| Jaar | Gereden km | Liters | l/100 km | Brandstofkosten | € per 100 km |")
    a("|---|---|---|---|---|---|")
    for y in sorted(jaar):
        j = jaar[y]
        a(f"| {y} | {nl(j['km'])} | {nl(j['l'])} | {nl(100 * j['l'] / j['km'], 2)} | € {nl(j['eur'])} | € {nl(100 * j['eur'] / j['km'], 2)} |")
    a("")

    a("## AdBlue\n")
    a("| Datum | Km-stand | Liters | Kosten |\n|---|---|---|---|")
    for r in adblue:
        a(f"| {r['datum']:%d-%m-%Y} | {nl(r['km'])} | {nl(r['liters'], 2)} | € {nl(r['kosten'], 2)} |")
    a("\nHet gemiddelde telt de eerste vulling niet mee en gaat ervan uit dat de tank bij de eerste en de laatste "
      "vulling allebei vol was. Met zo weinig bijvullingen is het nog een ruwe schatting. Spritmonitor telt de "
      "eerste vulling wel mee en komt daardoor op ruim het dubbele (0,11 l/100 km). Noteer bij het bijvullen "
      "steeds tot vol, dan wordt dit vanzelf nauwkeuriger.\n")

    a("## Laatste 10 tankbeurten\n")
    a("| Datum | Km-stand | Liters | l/100 km | Kosten | €/l | Brandstof |")
    a("|---|---|---|---|---|---|---|")
    for r in reversed(fuel[-10:]):
        v = nl(r["verbruik"], 2) if r["verbruik"] else "–"
        pl = nl(r["kosten"] / r["liters"], 2) if r["liters"] and r["kosten"] else "–"
        a(f"| {r['datum']:%d-%m-%Y} | {nl(r['km'])} | {nl(r['liters'], 2)} | {v} | € {nl(r['kosten'], 2)} | {pl} | {soort(r)} |")
    a("\nAlle tankbeurten: [spritmonitor-tankbeurten.csv](../data/spritmonitor-tankbeurten.csv).\n")

    PAGE_PATH.write_text("\n".join(L))
    print(f"{PAGE_PATH.relative_to(ROOT)} geschreven ({len(fuel)} tankbeurten, {len(adblue)} x AdBlue, bron: {bron})")


if __name__ == "__main__":
    build()
